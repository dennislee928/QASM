"""Open Quantum 真機 runner：報價先行、fail-closed、evidence-only。

介面已對照 openquantum-sdk==1.2.3 wheel（sha256 acf0f8fd…0eac）原始碼核實：
  SchedulerClient.upload_job_input(file_content: bytes | file_path)  -> upload_endpoint_id(str)
  SchedulerClient.prepare_job(JobPreparationCreate)                  -> JobPreparationResponse(.id = preparation id，不是 job id)
  SchedulerClient.wait_for_preparation(preparation_id)               -> JobPreparationResultResponse(.quote: List[QuotePlan])
  QuotePlan(.price: int credits, .execution_plan_id, .queue_priorities: List[QueuePriority])
  QueuePriority(.price_increase: int credits, .queue_priority_id)
  SchedulerClient.create_job(JobCreate(job_preparation_id, execution_plan_id, queue_priority_id)) -> JobRead（此步才扣 credits）
  SchedulerClient.cancel_job(job_id)  # 只收 *job* id；preparation 不是 job
  APIError(.error_response.status_code / .type)  # 402 => INSUFFICIENT_CREDITS

安全防線（對齊 QA / Security 定版）：
- 絕不用 submit_job()（一路跑完會繞過報價上限）。
- 報價單位是 credits，不是 USD。上限只吃 OQ_SINGLE_RUN_CAP_CREDITS；**不猜 USD→credits 匯率**：
  只給 OQ_SINGLE_RUN_CAP_USD 而沒有 credits 上限 => abort。
  （官方 docs 只說「$50 of free Spark credits」，並未明文給固定匯率；故 credits 上限須由 Dennis
    對照 openquantum.com/pricing 與 portal 後自行填入，來源：https://www.openquantum.com/pricing 、
    https://docs.openquantum.com/concepts/credits/ ）
- 報價閘 quote_ok：math.isfinite + 非 bool + 0<=total<=cap；任何 NaN/None/inf/負值/缺欄位 => abort。
  只選「price + price_increase」最便宜且 <= cap 的 (plan, priority)；OQ_QUOTE_STRICT_ALL=1 時
  只要任何一組合 > cap 就整個 abort。
- 費用只在 create_job 才發生：create_job 之前 abort 不扣款，也沒有 job 可 cancel（preparation 無 cancel API）；
  create_job 之後若逾時／例外，才對真正的 job.id 呼叫 cancel_job。
- 402 / 任何 APIError => fail-closed（exit 1）。
- 電路白名單、backend 白名單（官方 ID 格式 provider:name）；shots 夾 1024；secrets 只從 env 讀（不用 key file）。
- OQ_DRY_RUN=1：只 upload+prepare+印報價（寫 evidence），絕不 create_job；用來校準 credits 上限。
"""
import os
import sys
import json
import math
import pathlib
from datetime import datetime, timezone

from openquantum_sdk import (
    APIError, SchedulerClient, ClientCredentialsAuth, ClientCredentials,
)
from openquantum_sdk.models import JobPreparationCreate, JobCreate

HERE = pathlib.Path(__file__).resolve().parent
LAB = HERE.parent
CIRCUITS = LAB / "circuits"
OUT = LAB / "out"

CIRCUIT_WHITELIST = {
    "bell": CIRCUITS / "bell.qasm",
    "ghz": CIRCUITS / "ghz.qasm",
    "qft": CIRCUITS / "qft.qasm",
    "grover_small": CIRCUITS / "grover_small.qasm",
}

# backend 白名單（官方 ID 格式 provider:name）。IQM/IonQ 確切 ID 需用 ManagementClient 查證後再加，不猜。
BACKEND_WHITELIST = {
    "rigetti:cepheus-1-108q",
}

DEFAULT_SUBCATEGORY = "phys:oth"      # SDK docstring 範例使用的 short code；可用 OQ_JOB_SUBCATEGORY_ID 覆寫
PREP_TIMEOUT_S = 300
JOB_TIMEOUT_S = 3000                  # < workflow timeout-minutes 60


class Abort(SystemExit):
    pass


def abort(msg):
    print(f"ABORT: {msg}", flush=True)
    raise Abort(1)


def read_caps():
    """上限只吃 credits。不猜匯率。"""
    raw = (os.environ.get("OQ_SINGLE_RUN_CAP_CREDITS") or "").strip()
    if not raw:
        if (os.environ.get("OQ_SINGLE_RUN_CAP_USD") or "").strip():
            abort("只有 USD 上限（OQ_SINGLE_RUN_CAP_USD），沒有 OQ_SINGLE_RUN_CAP_CREDITS，且無官方可信的 USD→credits 匯率；拒絕猜測")
        abort("缺 OQ_SINGLE_RUN_CAP_CREDITS（報價單位是 credits）")
    try:
        cap = float(raw)
    except ValueError:
        abort("OQ_SINGLE_RUN_CAP_CREDITS 不是數字")
    if not math.isfinite(cap) or cap <= 0:
        abort("OQ_SINGLE_RUN_CAP_CREDITS 必須是有限正數")
    try:
        shots_cap = int(os.environ["OQ_SHOTS_HARD_CAP"])
    except (KeyError, ValueError):
        abort("缺／錯 OQ_SHOTS_HARD_CAP")
    return cap, shots_cap, os.environ.get("OQ_DEFAULT_BACKEND", "")


def resolve_inputs(shots_cap, default_backend):
    backend = (os.environ.get("INPUT_BACKEND") or "").strip() or default_backend
    if backend not in BACKEND_WHITELIST:
        abort(f"backend '{backend}' 不在白名單 {sorted(BACKEND_WHITELIST)}，拒送")
    try:
        shots = int(os.environ.get("INPUT_SHOTS") or "256")
    except ValueError:
        abort("shots 不是整數")
    shots = max(1, min(shots, shots_cap, 1024))
    circuit = (os.environ.get("INPUT_CIRCUIT") or "bell").strip()
    if circuit not in CIRCUIT_WHITELIST:
        abort(f"circuit '{circuit}' 不在教學白名單 {sorted(CIRCUIT_WHITELIST)}，拒送真機")
    return backend, shots, circuit


def _num_ok(x):
    """有限、非 bool 的實數。"""
    if x is None or isinstance(x, bool):
        return False
    try:
        return math.isfinite(float(x))
    except (TypeError, ValueError, OverflowError):
        return False


def quote_ok(total_credits, cap_credits):
    """報價閘：唯有有限、非負且 <= 上限（credits）才放行。NaN/None/inf/負值/bool 全擋。"""
    if not _num_ok(total_credits):
        return False
    return 0.0 <= float(total_credits) <= float(cap_credits)


def pick_plan(quote, cap_credits, strict_all=False):
    """從 List[QuotePlan] 選最便宜且過閘的 (plan, priority, total)。

    任何欄位不合法（NaN/None/缺 id/空 quote）直接 abort。回傳 (plan, priority, total)。
    """
    if not quote:
        abort("報價為空（quote 無任何 plan）")
    combos = []
    for plan in quote:
        price = getattr(plan, "price", None)
        if not _num_ok(price):
            abort(f"報價 plan.price 不合法: {price!r}")
        if not getattr(plan, "execution_plan_id", None):
            abort("報價 plan 缺 execution_plan_id")
        prios = getattr(plan, "queue_priorities", None) or []
        if not prios:
            abort(f"plan '{getattr(plan, 'name', '?')}' 沒有 queue_priorities")
        for qp in prios:
            inc = getattr(qp, "price_increase", None)
            if not _num_ok(inc):
                abort(f"報價 price_increase 不合法: {inc!r}")
            if not getattr(qp, "queue_priority_id", None):
                abort("報價 queue priority 缺 queue_priority_id")
            combos.append((float(price) + float(inc), plan, qp))
    if strict_all and any(not quote_ok(t, cap_credits) for t, _, _ in combos):
        abort(f"OQ_QUOTE_STRICT_ALL：存在 price+price_increase 超過上限 {cap_credits} credits 的組合")
    combos.sort(key=lambda c: c[0])
    total, plan, qp = combos[0]
    if not quote_ok(total, cap_credits):
        abort(f"最便宜報價 {total} credits 超過上限 {cap_credits} credits")
    return plan, qp, total


def apiish_status(e):
    """APIError 的 HTTP status：SDK 放在 e.error_response.status_code（相容直接 e.status_code）。"""
    s = getattr(e, "status_code", None)
    if s is None:
        s = getattr(getattr(e, "error_response", None), "status_code", None)
    return s


def make_client():
    cid = os.environ["OPENQUANTUM_CLIENT_ID"]
    sec = os.environ["OPENQUANTUM_CLIENT_SECRET"]
    for v in (cid, sec):                       # 保險：runner 內也 mask（workflow 另有一層）
        print(f"::add-mask::{v}", flush=True)
    auth = ClientCredentialsAuth(creds=ClientCredentials(client_id=cid, client_secret=sec))
    return SchedulerClient(auth=auth)


def resolve_org(client):
    org = (os.environ.get("OQ_ORGANIZATION_ID") or "").strip()
    if org:
        return org
    orgs = client.management.list_user_organizations().organizations
    if len(orgs) != 1:
        abort(f"未設 OQ_ORGANIZATION_ID 且帳號有 {len(orgs)} 個 organization，無法確定唯一，拒送")
    return orgs[0].id


def _safe_cancel(client, job_id):
    if not job_id:
        return
    try:
        client.cancel_job(job_id)
        print(f"INFO: 已對 job {job_id} 呼叫 cancel_job", flush=True)
    except Exception as e:   # 取消失敗不可掩蓋原本的 abort
        print(f"WARN: cancel_job 失敗: {type(e).__name__}", flush=True)


def _write_evidence(d):
    OUT.mkdir(parents=True, exist_ok=True)
    d.update({"generated_at_utc": datetime.now(timezone.utc).isoformat(),
              "note": "evidence-only artifact; NOT a CI pass/fail gate", "quote_unit": "credits"})
    (OUT / "evidence.json").write_text(json.dumps(d, indent=2, default=str))


def run(client, cap_credits, shots_cap, default_backend):
    """核心流程；client 可注入（mock）。"""
    OUT.mkdir(parents=True, exist_ok=True)
    backend, shots, circuit = resolve_inputs(shots_cap, default_backend)
    program = CIRCUIT_WHITELIST[circuit].read_text().encode("utf-8")
    subcat = (os.environ.get("OQ_JOB_SUBCATEGORY_ID") or "").strip() or DEFAULT_SUBCATEGORY
    strict_all = os.environ.get("OQ_QUOTE_STRICT_ALL") == "1"
    dry_run = os.environ.get("OQ_DRY_RUN") == "1"
    name = f"pqc-study-{circuit}-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"

    job_id = None
    try:
        org_id = resolve_org(client)
        upload_id = client.upload_job_input(file_content=program)
        prep = client.prepare_job(JobPreparationCreate(
            organization_id=org_id, backend_class_id=backend, name=name,
            upload_endpoint_id=upload_id, job_subcategory_id=subcat,
            shots=shots, configuration_data={"shots": shots},
            submitted_with="sdk", input_format="qasm",
        ))
        result = client.wait_for_preparation(prep.id, timeout=PREP_TIMEOUT_S)

        plan, qp, total = pick_plan(result.quote, cap_credits, strict_all)
        base = {"backend": backend, "shots": shots, "circuit": circuit,
                "preparation_id": prep.id, "quote_credits": total, "cap_credits": cap_credits,
                "plan": getattr(plan, "name", None), "priority": getattr(qp, "name", None)}

        if dry_run:
            _write_evidence({**base, "dry_run": True, "job_id": None})
            print(f"DRY-RUN: 報價 {total} credits <= 上限 {cap_credits}，未建立 job", flush=True)
            return

        job = client.create_job(JobCreate(
            job_preparation_id=prep.id,
            execution_plan_id=plan.execution_plan_id,
            queue_priority_id=qp.queue_priority_id,
        ))
        job_id = job.id
        final = client.wait_for_job(job_id, timeout=JOB_TIMEOUT_S,
                                    raise_on_failure=False, raise_on_timeout=False)
        status = getattr(final, "status", None)
        counts = None
        if status == "Completed" and getattr(final, "output_data_url", None):
            counts = client.download_job_output(final)
        elif status not in ("Completed", "Failed", "Canceled"):
            print(f"WARN: job {job_id} 逾時仍為 {status}，取消以免掛單", flush=True)
            _safe_cancel(client, job_id)
        _write_evidence({**base, "dry_run": False, "job_id": job_id, "status": status, "counts": counts})
        print(f"OK: job={job_id} status={status} backend={backend} shots={shots} circuit={circuit} quote={total} credits", flush=True)
    except Abort:
        raise
    except APIError as e:
        code = apiish_status(e)
        tag = "402 Insufficient credits" if code == 402 else f"APIError {code}"
        print(f"ABORT: {tag}，fail-closed", flush=True)
        _safe_cancel(client, job_id)      # 只有 create_job 已成功才會有 job_id；之前為 None 不呼叫
        raise Abort(1)
    except (RuntimeError, TimeoutError) as e:   # preparation Failed / 逾時
        print(f"ABORT: {type(e).__name__}: {e}", flush=True)
        _safe_cancel(client, job_id)
        raise Abort(1)


if __name__ == "__main__":
    try:
        cap, shots_cap, default_backend = read_caps()
        run(make_client(), cap, shots_cap, default_backend)
    except Abort as a:
        sys.exit(a.code)
