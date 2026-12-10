"""Open Quantum 真機 runner：報價先行、fail-closed、evidence-only。

介面已對照 openquantum-sdk==1.2.3 wheel（sha256 acf0f8fd…0eac）原始碼核實：
  upload_job_input(file_content: bytes | file_path) -> upload_endpoint_id
  prepare_job(JobPreparationCreate) -> JobPreparationResponse(.id = preparation id)
  get_preparation_result(preparation_id) -> JobPreparationResultResponse(.quote: List[QuotePlan])
  QuotePlan.price: int credits; QueuePriority.price_increase: int credits
  create_job(JobCreate(job_preparation_id, execution_plan_id, queue_priority_id)) -> JobRead
  cancel_job(job_id)  # SDK 只收 job UUID（DELETE /v1/jobs/{id}）；preparation 無 cancel API
  APIError.error_response.status_code  # 402 => INSUFFICIENT_CREDITS

安全防線：
- 絕不用 submit_job()。
- 上限只吃 OQ_SINGLE_RUN_CAP_CREDITS（不猜 USD→credits 匯率）。
  dry-run 且未設上限 → quote-only：upload → prepare → 報價寫 evidence，結束（真跑必須有上限）。
- dry-run 預設 ON：唯有 OQ_DRY_RUN 的字面值 "0" 才允許 create_job。
  dry-run 路徑：upload → prepare → get_preparation_result → 寫 evidence → 直接結束（prep 無 cancel API，無 job 可取消）。
- 只在名稱含 "Public" 的 execution plan 裡選（Spark 免費 credits 只能用在 Public；
  docs.openquantum.com/concepts/credits）。報價裡沒有 Public plan → abort。不以價格推測 Private。
- 在 Public plan 內選最便宜且 combo_total=price+price_increase <= cap 的 (plan, priority)，把原始 id 交給 create_job。
- 花費硬上限 = OQ_SINGLE_RUN_CAP_CREDITS（server 自己的單位，credits）。
- OQ_CREDIT_USD（USD per credit）為選填：官方未公布 credit→USD 匯率，且報價是整數 credits
  （小 job 會進位到 1 credit），故不做 ±20% 雙邊核對。有設時只擋「超收」：
  combo_total > ceil(Public 估價 × 1.2 / OQ_CREDIT_USD) → abort。
- OQ_ORGANIZATION_ID 必填（Environment secret），無預設、不自動猜 org。

證據內容（evidence.json）：
- hypothesis：送出前由 QASM 精確算出理想分佈並固定假設（analysis.py；dry-run 也會寫）。
- analysis：真跑完成後的 verdict（supported / not_supported / not_testable / inconclusive）、
  單尾精確二項檢定 p-value、success rate + Wilson 95% CI、TVD、Hellinger fidelity。dry-run = not_run。
- execution：wall-clock 秒數、submitted_at、transaction_id、message、proof、API 額外欄位；
  原始輸出另存 raw_output.json，校正快照（若有）另存 calibration.json。
"""
import os
import sys
import json
import math
import time
import pathlib
from datetime import datetime, timezone

from openquantum_sdk import (
    APIError, SchedulerClient, ClientCredentialsAuth, ClientCredentials,
)
from openquantum_sdk.models import JobPreparationCreate, JobCreate

import analysis
import preflight

HERE = pathlib.Path(__file__).resolve().parent
LAB = HERE.parent
CIRCUITS = LAB / "circuits"
OUT = LAB / "out"

CIRCUIT_WHITELIST = {
    # 教學電路（circuits/make_circuits.py 產生；每個都有 circuit-specific 檢定與解讀，見 lessons.py）
    "chsh": CIRCUITS / "chsh.qasm",
    "bv_secret": CIRCUITS / "bv_secret.qasm",
    "grover3": CIRCUITS / "grover3.qasm",
    "shor15": CIRCUITS / "shor15.qasm",
    # 暖身／舊電路（只有通用的「不是純雜訊」檢定）
    "bell": CIRCUITS / "bell.qasm",
    "ghz": CIRCUITS / "ghz.qasm",
    "qft": CIRCUITS / "qft.qasm",
    "grover_small": CIRCUITS / "grover_small.qasm",
}

# backend 白名單（官方 ID 格式 provider:name）。IQM/IonQ/AQT 確切 ID 需用 ManagementClient 查證後再加，不猜。
BACKEND_WHITELIST = {
    "rigetti:cepheus-1-108q",
}

# Public column of https://www.openquantum.com/pricing (fetched 2026-12-06, Taipei).
# Free $50 Spark credits are Public-only, so expected cost uses Public prices.
# Private per-shot = 2× Public (same page, Private column); recorded in evidence only.
# Private is excluded by plan name (is_public_plan), not inferred from price.
# Per-task Public fee = $0.18; Private per-task = $0.36.
PUBLIC_PER_TASK_USD = 0.18
PRIVATE_PER_TASK_USD = 0.36
PUBLIC_PER_SHOT_USD = {
    "rigetti:cepheus-1-108q": 0.000255,
    # Pricing-page names below; official backend IDs are not confirmed — do not
    # add them to BACKEND_WHITELIST until ManagementClient has verified the ID.
    "IQM Garnet": 0.00087,
    "IQM Emerald": 0.00096,
    "AQT IBEX Q1": 0.0141,
    "IonQ Forte-1": 0.048,
    "IonQ Forte Enterprise": 0.048,
}

DEFAULT_SUBCATEGORY = "phys:oth"  # SDK docstring 範例 short code；可用 OQ_JOB_SUBCATEGORY_ID 覆寫
PREP_TIMEOUT_S = 300
PREP_POLL_S = 2.0
JOB_TIMEOUT_S = 3000


class Abort(SystemExit):
    pass


def abort(msg):
    print(f"ABORT: {msg}", flush=True)
    preflight.write_summary(f"### ❌ Aborted\n\n{msg}")
    raise Abort(1)


def is_dry_run():
    """dry-run 預設 ON：唯有字面值 "0" 才是真跑。"""
    return os.environ.get("OQ_DRY_RUN", "1") != "0"


def read_caps():
    """上限只吃 credits。不猜匯率。dry-run 時上限可留空（quote-only 模式，回傳 None）。"""
    raw = (os.environ.get("OQ_SINGLE_RUN_CAP_CREDITS") or "").strip()
    cap = None
    if not raw:
        if (os.environ.get("OQ_SINGLE_RUN_CAP_USD") or "").strip():
            abort("只有 USD 上限（OQ_SINGLE_RUN_CAP_USD），沒有 OQ_SINGLE_RUN_CAP_CREDITS，且無官方可信的 USD→credits 匯率；拒絕猜測")
        if not is_dry_run():
            abort("缺 OQ_SINGLE_RUN_CAP_CREDITS（報價單位是 credits）；真跑必填")
        # dry-run 且無上限 → quote-only：只拿報價寫 evidence，絕不 create_job
    else:
        try:
            cap = float(raw)
        except ValueError:
            abort("OQ_SINGLE_RUN_CAP_CREDITS 不是數字")
        if not math.isfinite(cap) or cap <= 0:
            abort("OQ_SINGLE_RUN_CAP_CREDITS 必須是有限正數")
        if cap < 1:                      # 報價是整數 credits（最少 1）：<1 的上限必然 abort，提早講清楚
            abort(preflight.cap_hint(cap))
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


def require_org():
    org = (os.environ.get("OQ_ORGANIZATION_ID") or "").strip()
    if not org:
        abort("缺 OQ_ORGANIZATION_ID（Environment secret，無預設）")
    return org


def expected_costs(backend, shots):
    """Public / Private USD estimates from the embedded pricing table."""
    if backend not in PUBLIC_PER_SHOT_USD:
        abort(
            f"backend '{backend}' 不在定價表（https://www.openquantum.com/pricing，"
            f"fetched 2026-12-06, Taipei），拒絕猜測單價"
        )
    per_shot_pub = PUBLIC_PER_SHOT_USD[backend]
    public_usd = PUBLIC_PER_TASK_USD + shots * per_shot_pub
    private_usd = PRIVATE_PER_TASK_USD + shots * (2.0 * per_shot_pub)
    if not math.isfinite(public_usd) or public_usd <= 0:
        abort("Public 估價不合法")
    return public_usd, private_usd


def read_credit_usd():
    """Optional USD-per-credit factor. Missing/blank → None（不猜）。"""
    raw = os.environ.get("OQ_CREDIT_USD")
    if raw is None or str(raw).strip() == "":
        return None
    try:
        v = float(raw)
    except (TypeError, ValueError):
        abort("OQ_CREDIT_USD 不是數字")
    if not math.isfinite(v) or v <= 0:
        abort("OQ_CREDIT_USD 必須是有限正數（USD per 1 credit）")
    return v


def max_expected_credits(expected_public, factor):
    """Public 估價 +20% 換成 credits 並進位到整數（報價以整數 credits 計，小 job 至少 1）。"""
    return max(1, math.ceil(expected_public * 1.2 / factor - 1e-9))


def check_quote_vs_pricing(combo_total, expected_public, factor):
    """只擋超收：combo_total 超過 Public 估價 +20%（進位到整數 credits）→ abort。回傳換算 USD。"""
    converted = float(combo_total) * float(factor)
    if not math.isfinite(converted):
        abort(f"credits→USD 換算結果不合法: {converted!r}")
    limit = max_expected_credits(expected_public, factor)
    if float(combo_total) > limit:
        abort(
            f"報價 {combo_total} credits（≈${converted:.4f}）超過 Public 估價 ${expected_public:.4f} "
            f"+20% 換算的 {limit} credits（OQ_CREDIT_USD={factor}），疑似超收，拒送"
        )
    return converted


def is_public_plan(plan):
    return "public" in str(getattr(plan, "name", "") or "").lower()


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
    """Iterate plans × queue_priorities; pick the cheapest combo_total <= cap.

    combo_total = QuotePlan.price + QueuePriority.price_increase (credits).
    Returns (plan, priority, combo_total). Abort if no combo is under cap.
    OQ_QUOTE_STRICT_ALL defaults OFF (cheapest-under-cap is the accepted behavior).
    """
    if not quote:
        abort("報價為空（quote 無任何 plan）")
    public = [p for p in quote if is_public_plan(p)]
    if not public:
        names = [getattr(p, "name", None) for p in quote]
        abort(f"報價裡沒有 Public execution plan（{names}）；Spark credits 只能跑 Public，拒送")
    combos = []
    for plan in public:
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
    under = [(t, p, q) for t, p, q in combos if quote_ok(t, cap_credits)]
    if not under:
        cheapest = min(t for t, _, _ in combos)
        abort(f"沒有任何 plan×priority 的 combo_total <= 上限 {cap_credits} credits（最便宜 {cheapest}）")
    under.sort(key=lambda c: c[0])
    total, plan, qp = under[0]
    return plan, qp, total


def quote_as_dicts(quote):
    rows = []
    for p in quote or []:
        rows.append({
            "name": getattr(p, "name", None),
            "price": getattr(p, "price", None),
            "description": getattr(p, "description", None),
            "execution_plan_id": getattr(p, "execution_plan_id", None),
            "queue_priorities": [
                {
                    "name": getattr(q, "name", None),
                    "price_increase": getattr(q, "price_increase", None),
                    "queue_priority_id": getattr(q, "queue_priority_id", None),
                    "description": getattr(q, "description", None),
                }
                for q in (getattr(p, "queue_priorities", None) or [])
            ],
        })
    return rows


def poll_preparation(client, preparation_id, timeout=PREP_TIMEOUT_S, interval=PREP_POLL_S):
    """Poll get_preparation_result until Completed / Failed / timeout."""
    deadline = time.monotonic() + timeout
    last = None
    while time.monotonic() < deadline:
        last = client.get_preparation_result(preparation_id)
        status = getattr(last, "status", None)
        if status == "Failed":
            abort(f"preparation failed: {preflight.explain_preparation_failure(getattr(last, 'message', None))}")
        if status == "Completed":
            return last
        time.sleep(interval)
    abort(f"preparation timed out (last status={getattr(last, 'status', None)})")


def apiish_status(e):
    """APIError HTTP status：SDK 放在 e.error_response.status_code（相容 e.status_code）。"""
    s = getattr(e, "status_code", None)
    if s is None:
        s = getattr(getattr(e, "error_response", None), "status_code", None)
    return s


def make_client():
    cid = os.environ["OPENQUANTUM_CLIENT_ID"]
    sec = os.environ["OPENQUANTUM_CLIENT_SECRET"]
    for v in (cid, sec):
        print(f"::add-mask::{v}", flush=True)
    auth = ClientCredentialsAuth(creds=ClientCredentials(client_id=cid, client_secret=sec))
    return SchedulerClient(auth=auth)


def _safe_cancel(client, target_id):
    """Best-effort cancel of a REAL job (after create_job). Not for dry-run / preparation.

    SDK cancel_job only accepts a job UUID; a preparation id will likely 404. We still
    invoke it (and swallow errors) so a hanging job is cancelled if the id is a job.
    """
    if not target_id:
        return
    try:
        client.cancel_job(target_id)
        print(f"INFO: 已呼叫 cancel_job({target_id})", flush=True)
    except Exception as e:
        print(f"WARN: cancel_job 失敗: {type(e).__name__}", flush=True)


def _write_json(filename, obj):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / filename).write_text(json.dumps(obj, indent=2, default=str))


def collect_execution_metrics(final, created_at, wall_s):
    """JobRead 上可得的執行資訊；SDK 沒有的欄位（如 QPU 時間）從 extra 原樣保留。"""
    proof = getattr(final, "proof", None)
    return {
        "created_at_utc": created_at.isoformat(),
        "completed_seen_at_utc": datetime.now(timezone.utc).isoformat(),
        "wall_clock_seconds": round(wall_s, 3) if wall_s is not None else None,
        "submitted_at": getattr(final, "submitted_at", None),
        "message": getattr(final, "message", None),
        "transaction_id": getattr(final, "transaction_id", None),
        "proof": getattr(proof, "__dict__", proof) if proof is not None else None,
        "api_extra_fields": getattr(final, "extra", None) or {},
    }


def _write_evidence(d):
    OUT.mkdir(parents=True, exist_ok=True)
    d.update({
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "note": "evidence-only artifact; NOT a CI pass/fail gate",
        "quote_unit": "credits",
    })
    (OUT / "evidence.json").write_text(json.dumps(d, indent=2, default=str))


def collect_job(client, evidence, job_id, created_at, timeout, *, deadline=None):
    """Collect results, or leave an unfinished job active until its shared deadline."""
    t0 = time.monotonic()
    final = client.wait_for_job(
        job_id, timeout=timeout,
        raise_on_failure=False, raise_on_timeout=False,
    )
    wall_s = time.monotonic() - t0
    status = getattr(final, "status", None)
    if deadline is not None:
        now = datetime.now(timezone.utc)
        if status not in ("Completed", "Failed", "Canceled") and now < deadline:
            print(f"Job {job_id} remains {status}; continuing in the next Actions job", flush=True)
            return
        wall_s = (now - created_at).total_seconds()
    if status not in ("Completed", "Failed", "Canceled"):
        print(f"WARN: job {job_id} 逾時仍為 {status}，取消以免掛單", flush=True)
        _safe_cancel(client, job_id)
    record_job(client, evidence, job_id, created_at, final, wall_s)


def record_job(client, evidence, job_id, created_at, final, wall_s=None):
    """Record a job status and collect any available measurement output."""
    status = getattr(final, "status", None)
    execution = collect_execution_metrics(final, created_at, wall_s)
    counts, analysis_result = None, {"verdict": "inconclusive", "reason": f"job status {status}"}
    if status == "Completed" and getattr(final, "output_data_url", None):
        hypothesis = evidence["hypothesis"]
        try:
            raw = client.download_job_output(final)
        except Exception as e:                       # 已付費的 job：保留 evidence，不讓下載錯誤吞掉
            raw = None
            analysis_result = {"verdict": "inconclusive", "reason": f"download failed: {type(e).__name__}"}
        if raw is not None:
            _write_json("raw_output.json", raw)
            execution["raw_output_file"] = "raw_output.json"
            counts, path = analysis.extract_counts(raw, hypothesis.get("n_clbits", hypothesis["n_qubits"]))
            if counts is None:
                analysis_result = {
                    "verdict": "inconclusive",
                    "reason": "output format not recognised; see raw_output.json",
                }
            else:
                execution["counts_json_path"] = path
                analysis_result = analysis.analyze(hypothesis, counts)
        if getattr(final, "calibration_data_url", None):
            try:
                _write_json("calibration.json", client.download_job_calibration(final))
                execution["calibration_file"] = "calibration.json"
            except Exception as e:
                execution["calibration_error"] = type(e).__name__
    _write_evidence({
        **evidence, "job_id": job_id, "status": status, "counts": counts,
        "execution": execution, "analysis": analysis_result,
    })
    lr = analysis_result.get("lesson_result") or {}
    total = evidence["combo_total"]
    preflight.write_summary(
        f"### Result: job `{job_id}` {status}, {total} credits\n\n"
        f"Verdict: `{lr.get('verdict') or analysis_result.get('verdict')}`\n\n"
        + "\n".join(f"- {line}" for line in (lr.get("explanation") or {}).get("en", []))
    )
    print(
        f"OK: job={job_id} status={status} backend={evidence['backend']} "
        f"shots={evidence['shots']} circuit={evidence['circuit']} combo_total={total} credits "
        f"verdict={analysis_result.get('verdict')} p={analysis_result.get('p_value')} "
        f"lesson={(analysis_result.get('lesson_result') or {}).get('verdict')}",
        flush=True,
    )


def run(client, cap_credits, shots_cap, default_backend, *,
        job_timeout=JOB_TIMEOUT_S, submit_only=False):
    """核心流程；client 可注入（mock）。"""
    OUT.mkdir(parents=True, exist_ok=True)
    backend, shots, circuit = resolve_inputs(shots_cap, default_backend)
    expected_public, expected_private = expected_costs(backend, shots)
    factor = read_credit_usd()
    dry_run = is_dry_run()
    if cap_credits is None and not dry_run:
        abort("真跑必須有 OQ_SINGLE_RUN_CAP_CREDITS")
    org_id = require_org()
    qasm_text = CIRCUIT_WHITELIST[circuit].read_text()
    try:                                  # 假設在送出前就固定（pre-registered），不看資料再調
        hypothesis = analysis.hypothesis_for(circuit, qasm_text)
    except ValueError as e:
        abort(f"無法由 QASM 算出理想分佈／假設: {e}")
    # 免費 pre-flight：讀今天的 calibration，把電路移離離線的量子位元（理想分佈不受影響：只換實體編號）
    program_text, pre = preflight.prepare_program(client, backend, qasm_text, hypothesis["n_qubits"])
    preflight.write_summary(preflight.preflight_markdown(circuit, backend, shots, pre))
    if program_text is None:
        abort(f"pre-flight: {pre.get('layout_note')}")
    print(f"PRE-FLIGHT: {pre.get('layout_note')} ({pre.get('calibration_note') or 'calibration checked'})", flush=True)
    program = program_text.encode("utf-8")
    not_run = {"verdict": "not_run", "reason": "dry run: no job was executed, so there are no counts"}
    subcat = (os.environ.get("OQ_JOB_SUBCATEGORY_ID") or "").strip() or DEFAULT_SUBCATEGORY
    strict_all = os.environ.get("OQ_QUOTE_STRICT_ALL") == "1"
    name = f"pqc-study-{circuit}-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"

    job_id = None
    try:
        try:
            upload_id = client.upload_job_input(file_content=program)
            prep = client.prepare_job(JobPreparationCreate(
                organization_id=org_id, backend_class_id=backend, name=name,
                upload_endpoint_id=upload_id, job_subcategory_id=subcat,
                shots=shots, configuration_data={"shots": shots},
                submitted_with="sdk", input_format="qasm",
            ))
            result = poll_preparation(client, prep.id)

            if cap_credits is None:      # quote-only dry-run：無上限可比，只記錄報價
                combos = [
                    float(getattr(p, "price", 0) or 0) + float(getattr(q, "price_increase", 0) or 0)
                    for p in (result.quote or []) if is_public_plan(p)
                    for q in (getattr(p, "queue_priorities", None) or [])
                    if _num_ok(getattr(p, "price", None)) and _num_ok(getattr(q, "price_increase", None))
                ]
                cheapest = min(combos) if combos else None
                _write_evidence({
                    "backend": backend, "shots": shots, "circuit": circuit,
                    "preparation_id": prep.id, "cap_credits": None,
                    "quote_only": True,
                    "quote": quote_as_dicts(result.quote),
                    "cheapest_combo_total": cheapest,
                    "cheapest_combo_scope": "Public plans only",
                    "expected_public_usd": expected_public,
                    "expected_private_usd": expected_private,
                    "dry_run": True, "job_id": None,
                    "hypothesis": hypothesis, "analysis": not_run, "preflight": pre,
                })
                preflight.write_summary(
                    f"### Quote (dry-run, nothing charged)\n\n"
                    f"Cheapest Public option: **{cheapest} credits**. Public price-list estimate: "
                    f"${expected_public:.3f}.\n\nFor the real run set `dry_run = 0` and "
                    f"`cap_credits = {math.ceil(cheapest) if cheapest is not None else 'n/a'}` or more "
                    f"(credits, not dollars)."
                )
                print(
                    f"DRY-RUN (quote-only): 最便宜 Public combo = {cheapest} credits"
                    f"（Public 定價表估價 ${expected_public:.4f}）；"
                    f"未設上限，未 create_job。真跑請設 cap_credits >= {cheapest}",
                    flush=True,
                )
                return

            plan, qp, total = pick_plan(result.quote, cap_credits, strict_all)
            if not plan.execution_plan_id or not qp.queue_priority_id:
                abort("選中的 combo 缺 execution_plan_id 或 queue_priority_id，拒絕讓 server 自選")
            converted = None
            if factor is not None:
                converted = check_quote_vs_pricing(total, expected_public, factor)

            evidence = {
                "backend": backend, "shots": shots, "circuit": circuit,
                "preparation_id": prep.id, "cap_credits": cap_credits,
                "quote": quote_as_dicts(result.quote),
                "execution_plan_id": plan.execution_plan_id,
                "queue_priority_id": qp.queue_priority_id,
                "combo_total": total,
                "plan": getattr(plan, "name", None),
                "priority": getattr(qp, "name", None),
                "expected_public_usd": expected_public,
                "expected_private_usd": expected_private,
                "credit_usd": factor,
                "converted_usd": converted,
                "dry_run": dry_run,
                "hypothesis": hypothesis,
                "preflight": pre,
            }

            if dry_run:
                _write_evidence({**evidence, "job_id": None, "analysis": not_run})
                preflight.write_summary(
                    f"### Quote (dry-run, nothing charged)\n\n**{total} credits** (cap {cap_credits:g}); "
                    f"Public estimate ${expected_public:.3f}. Ready for `dry_run = 0`."
                )
                print(
                    f"DRY-RUN: 報價 {total} credits <= 上限 {cap_credits}"
                    f"（Public 定價表估價 ${expected_public:.4f}），"
                    f"已寫 evidence，未 create_job（prep 無 cancel API，無 job 可取消）",
                    flush=True,
                )
                return

            job = client.create_job(JobCreate(
                job_preparation_id=prep.id,
                execution_plan_id=plan.execution_plan_id,
                queue_priority_id=qp.queue_priority_id,
            ))
            job_id = job.id
            created_at = datetime.now(timezone.utc)
            if submit_only:
                _write_json("pending.json", {
                    "evidence": evidence, "job_id": job_id, "created_at": created_at.isoformat(),
                })
                print(f"Submitted job {job_id}; waiting in the next Actions job", flush=True)
                return
            collect_job(client, evidence, job_id, created_at, job_timeout)
        except APIError as e:
            code = apiish_status(e)
            tag = "402 Insufficient credits" if code == 402 else f"APIError {code}"
            print(f"ABORT: {tag}，fail-closed", flush=True)
            raise Abort(1)
        except (RuntimeError, TimeoutError) as e:
            print(f"ABORT: {type(e).__name__}: {e}", flush=True)
            raise Abort(1)
    except Abort:
        if job_id:                       # 只有已 create 的 job 才有 cancel API；prep 不呼叫 cancel
            _safe_cancel(client, job_id)
        raise


if __name__ == "__main__":
    try:
        cap, shots_cap, default_backend = read_caps()
        run(make_client(), cap, shots_cap, default_backend)
    except Abort as a:
        sys.exit(a.code)
