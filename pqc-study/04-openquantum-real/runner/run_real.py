"""Open Quantum 真機 runner：quote 先行、fail-closed。

設計要點（對齊 CTO / Security / QA 定版規格）：
- 無 balance API，故每個 job 先取 per-job quote 把關，超過單次上限 → abort、不送任務。
- 402 Insufficient credits → 直接 fail-closed（非 0 退出），守住 $50／90 天免費額度。
- 真機只送教學電路白名單（bell/ghz/qft/grover_small）；SHA-256／PQC 電路一律拒跑。
- shots 硬上限壓回 1024；backend 絕不留空，預設最便宜的 Rigetti。
- 憑證只走 M2M env var，CI 絕不 save_account；mask 在 workflow step 層已做。
- SDK 送件 / 報價 / 核准三步抽成可注入 client 的函式，方便 QA 用 mock 跑 4 case，
  且在 SDK 尚未官方確認安裝前，import 延後到真的要送件時才做（單元測試不需安裝 SDK）。

!! 官方套件名尚未從 Open Quantum 後台確認（PyPI 疑似套件 `openquantum`0.0.4 不可裝）。
   jounalist 查到可能是 `openquantum-sdk`（import `openquantum_sdk`，SchedulerClient /
   JobSubmissionConfig，auto_approve_quote 預設 True），但未經官方確認前不鎖版、不實跑。
"""
import os
import sys
import json
import pathlib
from datetime import datetime, timezone

HERE = pathlib.Path(__file__).resolve().parent
LAB = HERE.parent
CIRCUITS = LAB / "circuits"
OUT = LAB / "out"

# 教學電路白名單（唯一允許送上真機的電路）
CIRCUIT_WHITELIST = {
    "bell": CIRCUITS / "bell.qasm",
    "ghz": CIRCUITS / "ghz.qasm",
    "qft": CIRCUITS / "qft.qasm",
    "grover_small": CIRCUITS / "grover_small.qasm",
}


def read_caps():
    return (
        float(os.environ["OQ_SINGLE_RUN_CAP_USD"]),
        int(os.environ["OQ_SHOTS_HARD_CAP"]),
        os.environ["OQ_DEFAULT_BACKEND"],
    )


def resolve_inputs(single_cap, shots_cap, default_backend):
    # backend 絕不留空；shots 壓回硬上限；circuit 只能取白名單 key
    backend = (os.environ.get("INPUT_BACKEND") or "").strip() or default_backend
    try:
        shots = int(os.environ.get("INPUT_SHOTS") or "256")
    except ValueError:
        print("ABORT: shots 不是整數", flush=True)
        sys.exit(1)
    shots = max(1, min(shots, shots_cap))  # 壓回 [1, hard cap]
    circuit = (os.environ.get("INPUT_CIRCUIT") or "bell").strip()
    if circuit not in CIRCUIT_WHITELIST:
        print(f"ABORT: circuit '{circuit}' 不在教學白名單 {sorted(CIRCUIT_WHITELIST)}，拒送真機", flush=True)
        sys.exit(1)
    return backend, shots, circuit


def load_circuit(circuit):
    return CIRCUIT_WHITELIST[circuit].read_text()


# --- SDK 邊界：延後 import，官方套件名確認後只動這三個函式 ---
def make_client():
    # PENDING：官方套件名確認後填入正確 import 與建構子
    # from openquantum_sdk import SchedulerClient
    # return SchedulerClient(client_id=os.environ["OPENQUANTUM_CLIENT_ID"],
    #                        client_secret=os.environ["OPENQUANTUM_CLIENT_SECRET"])
    raise NotImplementedError("Open Quantum SDK 套件名／API 尚未官方確認，暫不實跑")


def submit_and_quote(client, program, backend, shots):
    """送件（auto_approve_quote=False）並取回 per-job 報價。回傳 (job_id, cost_usd)。"""
    # job = client.submit(program=program, backend_class_id=backend, shots=shots,
    #                     execution_plan="auto", queue_priority="auto",
    #                     auto_approve_quote=False)   # 關鍵：不自動核准
    # quote = client.get_preparation_result(job.id)
    # return job.id, float(quote.cost_usd)
    raise NotImplementedError


def approve_and_run(client, job_id):
    # return client.approve_and_run(job_id)
    raise NotImplementedError


def run(client, single_cap, shots_cap, default_backend):
    """核心控制流程；client 可注入，QA 用 mock 驗 4 個 case。"""
    OUT.mkdir(parents=True, exist_ok=True)
    backend, shots, circuit = resolve_inputs(single_cap, shots_cap, default_backend)
    program = load_circuit(circuit)

    try:
        job_id, cost = submit_and_quote(client, program, backend, shots)
    except InsufficientCredits:            # 402 → fail-closed
        print("ABORT: 402 Insufficient credits，fail-closed，不執行", flush=True)
        sys.exit(1)

    if cost > single_cap:                   # 報價超單次上限 → abort，不送任務
        print(f"ABORT: quote ${cost:.4f} > cap ${single_cap:.2f}，不執行", flush=True)
        sys.exit(1)

    result = approve_and_run(client, job_id)  # 僅報價過關才真正跑

    evidence = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "backend": backend,
        "shots": shots,
        "circuit": circuit,
        "quote_usd": cost,
        "job_id": job_id,
        "counts": getattr(result, "counts", None),
        "note": "evidence-only artifact; NOT a CI pass/fail gate",
    }
    (OUT / "evidence.json").write_text(json.dumps(evidence, indent=2))
    print(f"OK: job={job_id} backend={backend} shots={shots} circuit={circuit} quote=${cost:.4f}", flush=True)


class InsufficientCredits(Exception):
    """402 對應例外；SDK 邊界把 HTTP 402 轉成這個，核心流程才能 fail-closed。"""


if __name__ == "__main__":
    single_cap, shots_cap, default_backend = read_caps()
    run(make_client(), single_cap, shots_cap, default_backend)
