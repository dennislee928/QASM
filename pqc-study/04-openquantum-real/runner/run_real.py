"""Open Quantum 真機 runner：quote 先行、fail-closed。

設計要點（對齊 CTO / Security / QA 定版規格）：
- 無 balance API，故每個 job 先取 per-job quote 把關，超過單次上限 → abort、不送任務。
- quote 為 None / NaN / 負數 → 一律 abort、fail-closed（禁止無報價執行）。
- 402 Insufficient credits → 直接 fail-closed（非 0 退出），守住免費額度。
- 真機只送教學電路白名單（bell/ghz/qft/grover_small）；SHA-256／PQC 電路一律拒跑。
- shots 硬上限壓回 1024；backend 格式一律 "provider:device"（如 rigetti:cepheus-1-108q）。
- provider 白名單：{rigetti, iqm, ionq}；非白名單 provider → reject。
- 憑證只走 M2M env var（OPENQUANTUM_CLIENT_ID / OPENQUANTUM_CLIENT_SECRET），
  CI 絕不 save_account；mask 在 workflow step 層已做。
- SDK 送件流程：upload_job_input -> prepare_job -> get_preparation_result (報價) -> create_job
  絕不用 submit_job()（它會跳過報價把關）。
- SDK import 延後到真的要送件時才做，單元測試不需安裝 SDK。
"""
import math
import os
import sys
import json
import pathlib
from datetime import datetime, timezone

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

PROVIDER_ALLOWLIST = {"rigetti", "iqm", "ionq"}


class InsufficientCredits(Exception):
    """402 對應例外；SDK 邊界把 HTTP 402 轉成這個，核心流程才能 fail-closed。"""


class QuoteAbort(Exception):
    """報價不合格（超額、NaN、None、負數）時拋出。"""
    def __init__(self, reason: str, job_id: str | None = None):
        super().__init__(reason)
        self.reason = reason
        self.job_id = job_id


def read_caps():
    return (
        float(os.environ["OQ_SINGLE_RUN_CAP_USD"]),
        int(os.environ["OQ_SHOTS_HARD_CAP"]),
        os.environ["OQ_DEFAULT_BACKEND"],
    )


def parse_backend(backend_str: str, default_backend: str) -> tuple[str, str]:
    """解析 backend 字串，格式 provider:device。回傳 (provider, full_id)。"""
    raw = (backend_str or "").strip() or default_backend
    if ":" not in raw:
        raise ValueError(f"backend 格式錯誤：'{raw}'，需為 'provider:device'（如 rigetti:cepheus-1-108q）")
    provider = raw.split(":")[0].lower()
    if provider not in PROVIDER_ALLOWLIST:
        raise ValueError(f"provider '{provider}' 不在白名單 {sorted(PROVIDER_ALLOWLIST)}")
    return provider, raw


def resolve_inputs(single_cap, shots_cap, default_backend):
    backend_raw = os.environ.get("INPUT_BACKEND") or ""
    provider, backend = parse_backend(backend_raw, default_backend)

    try:
        shots = int(os.environ.get("INPUT_SHOTS") or "256")
    except ValueError:
        print("ABORT: shots 不是整數", flush=True)
        sys.exit(1)
    shots = max(1, min(shots, shots_cap))

    circuit = (os.environ.get("INPUT_CIRCUIT") or "bell").strip()
    if circuit not in CIRCUIT_WHITELIST:
        print(f"ABORT: circuit '{circuit}' 不在教學白名單 {sorted(CIRCUIT_WHITELIST)}，拒送真機", flush=True)
        sys.exit(1)
    return backend, shots, circuit


def load_circuit(circuit):
    return CIRCUIT_WHITELIST[circuit].read_text()


def validate_quote(cost, single_cap: float) -> None:
    """驗證報價：None / NaN / 負數 / 超額 → 拋 QuoteAbort。"""
    if cost is None:
        raise QuoteAbort("quote is None")
    if not math.isfinite(cost):
        raise QuoteAbort(f"quote is not finite: {cost}")
    if cost < 0:
        raise QuoteAbort(f"quote is negative: {cost}")
    if cost > single_cap:
        raise QuoteAbort(f"quote ${cost:.4f} > cap ${single_cap:.2f}")


def make_client():
    """建立 SDK client（延後 import，測試時 mock 此函式）。

    官方 quickstart 格式：
        auth = ClientCredentialsAuth(creds=ClientCredentials(
            client_id=..., client_secret=...))
        client = SchedulerClient(auth=auth)
    """
    from openquantum_sdk import (  # type: ignore
        ClientCredentials,
        ClientCredentialsAuth,
        SchedulerClient,
    )
    creds = ClientCredentials(
        client_id=os.environ["OPENQUANTUM_CLIENT_ID"],
        client_secret=os.environ["OPENQUANTUM_CLIENT_SECRET"],
    )
    auth = ClientCredentialsAuth(creds=creds)
    return SchedulerClient(auth=auth)


class JobSubmissionConfig:
    """SDK 型別的輕量映射，測試用。實際執行時被 SDK 覆蓋。"""
    def __init__(self, configuration_data: dict):
        self.configuration_data = configuration_data


def _get_job_submission_config_class():
    """延後載入 SDK 的 JobSubmissionConfig。測試可覆寫此函式。"""
    from openquantum_sdk import JobSubmissionConfig as SDKConfig  # type: ignore
    return SDKConfig


def upload_prepare_quote(client, program: str, backend: str, shots: int, job_subcategory_id: str = "educational", config_cls=None):
    """上傳 → 準備 → 取報價。回傳 (job_id, cost_usd)。

    官方 quickstart 規定 shots 放在 JobSubmissionConfig(configuration_data={'shots': n})。
    必須帶 job_subcategory_id。
    絕不用 submit_job()（會 auto_approve 跳過報價檢查）。
    """
    if config_cls is None:
        config_cls = _get_job_submission_config_class()

    config = config_cls(configuration_data={"shots": shots})
    input_id = client.upload_job_input(program=program)
    job_id = client.prepare_job(
        input_id=input_id,
        backend_class_id=backend,
        config=config,
        job_subcategory_id=job_subcategory_id,
    )
    result = client.get_preparation_result(job_id)
    return job_id, getattr(result, "cost_usd", None)


def create_and_run(client, job_id: str):
    """報價通過後，正式 create job 並等待結果。"""
    return client.create_job(job_id)


def cancel_job_if_exists(client, job_id: str | None):
    """如有 job_id，呼叫 cancel_job 清理。"""
    if job_id:
        try:
            client.cancel_job(job_id)
        except Exception:
            pass


def run(client, single_cap: float, shots_cap: int, default_backend: str, config_cls=None):
    """核心控制流程；client 可注入，QA 用 mock 驗多個 case。
    
    config_cls: 可選的 JobSubmissionConfig 類別，測試用。
    """
    OUT.mkdir(parents=True, exist_ok=True)
    backend, shots, circuit = resolve_inputs(single_cap, shots_cap, default_backend)
    program = load_circuit(circuit)
    job_id = None

    try:
        job_id, cost = upload_prepare_quote(client, program, backend, shots, config_cls=config_cls)
    except InsufficientCredits:
        print("ABORT: 402 Insufficient credits，fail-closed，不執行", flush=True)
        sys.exit(1)

    try:
        validate_quote(cost, single_cap)
    except QuoteAbort as e:
        print(f"ABORT: {e.reason}，不執行", flush=True)
        cancel_job_if_exists(client, job_id)
        sys.exit(1)

    result = create_and_run(client, job_id)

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


if __name__ == "__main__":
    single_cap, shots_cap, default_backend = read_caps()
    run(make_client(), single_cap, shots_cap, default_backend)
