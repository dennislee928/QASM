"""Mock-based pytest for run_real.py.

SDK import 延後，測試不需安裝 openquantum-sdk。
覆蓋 cases：
1. quote > cap → abort without submitting
2. quote == NaN → abort
3. quote == None → abort
4. quote < 0 → abort
5. 402 → exit 1
6. shots=5000 → clamped to 1024
7. non-allowlist circuit → rejected (exit 1)
8. shell-metachar circuit → treated as string and rejected
9. invalid provider → rejected
"""
import math
import os
import sys
import pytest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(__file__))
import run_real


class FakePreparationResult:
    def __init__(self, cost_usd):
        self.cost_usd = cost_usd


class FakeJobResult:
    def __init__(self, counts=None):
        self.counts = counts or {"00": 500, "11": 500}


class FakeJobSubmissionConfig:
    """測試用的 JobSubmissionConfig。"""
    def __init__(self, configuration_data: dict):
        self.configuration_data = configuration_data


@pytest.fixture
def mock_env(tmp_path, monkeypatch):
    """設定測試環境變數。"""
    monkeypatch.setenv("OQ_SINGLE_RUN_CAP_USD", "0.50")
    monkeypatch.setenv("OQ_SHOTS_HARD_CAP", "1024")
    monkeypatch.setenv("OQ_DEFAULT_BACKEND", "rigetti:cepheus-1-108q")
    monkeypatch.setenv("OPENQUANTUM_CLIENT_ID", "test-id")
    monkeypatch.setenv("OPENQUANTUM_CLIENT_SECRET", "test-secret")
    monkeypatch.setenv("INPUT_CIRCUIT", "bell")
    monkeypatch.setenv("INPUT_BACKEND", "")
    monkeypatch.setenv("INPUT_SHOTS", "256")
    out_dir = tmp_path / "out"
    out_dir.mkdir()
    monkeypatch.setattr(run_real, "OUT", out_dir)
    return out_dir


def make_mock_client(cost_usd=0.10, raise_402=False):
    """建立 mock client。"""
    client = MagicMock()
    client.upload_job_input.return_value = "input-123"
    client.prepare_job.return_value = "job-456"

    if raise_402:
        client.get_preparation_result.side_effect = run_real.InsufficientCredits("402")
    else:
        client.get_preparation_result.return_value = FakePreparationResult(cost_usd)

    client.create_job.return_value = FakeJobResult()
    client.cancel_job.return_value = None
    return client


class TestQuoteValidation:
    """報價驗證測試。"""

    def test_quote_over_cap_aborts(self, mock_env):
        """quote > cap → abort without submitting"""
        client = make_mock_client(cost_usd=0.75)  # > 0.50 cap
        with pytest.raises(SystemExit) as exc:
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        assert exc.value.code == 1
        client.create_job.assert_not_called()
        client.cancel_job.assert_called_once()

    def test_quote_nan_aborts(self, mock_env):
        """quote == NaN → abort"""
        client = make_mock_client(cost_usd=float("nan"))
        with pytest.raises(SystemExit) as exc:
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        assert exc.value.code == 1
        client.create_job.assert_not_called()

    def test_quote_none_aborts(self, mock_env):
        """quote == None → abort"""
        client = MagicMock()
        client.upload_job_input.return_value = "input-123"
        client.prepare_job.return_value = "job-456"
        client.get_preparation_result.return_value = FakePreparationResult(None)
        with pytest.raises(SystemExit) as exc:
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        assert exc.value.code == 1
        client.create_job.assert_not_called()

    def test_quote_negative_aborts(self, mock_env):
        """quote < 0 → abort"""
        client = make_mock_client(cost_usd=-0.10)
        with pytest.raises(SystemExit) as exc:
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        assert exc.value.code == 1
        client.create_job.assert_not_called()

    def test_quote_infinity_aborts(self, mock_env):
        """quote == inf → abort"""
        client = make_mock_client(cost_usd=float("inf"))
        with pytest.raises(SystemExit) as exc:
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        assert exc.value.code == 1
        client.create_job.assert_not_called()


class TestHTTP402:
    """402 Insufficient Credits 測試。"""

    def test_402_exits_1(self, mock_env):
        """402 → exit 1"""
        client = make_mock_client(raise_402=True)
        with pytest.raises(SystemExit) as exc:
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        assert exc.value.code == 1


class TestShotsCapping:
    """shots 上限測試。"""

    def test_shots_clamped_to_cap(self, mock_env, monkeypatch):
        """shots=5000 → clamped to 1024"""
        monkeypatch.setenv("INPUT_SHOTS", "5000")
        client = make_mock_client(cost_usd=0.10)
        run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        config_call = client.prepare_job.call_args
        assert config_call is not None
        config = config_call.kwargs.get("config")
        assert config.configuration_data["shots"] == 1024


class TestCircuitWhitelist:
    """電路白名單測試。"""

    def test_non_allowlist_circuit_rejected(self, mock_env, monkeypatch):
        """non-allowlist circuit → rejected (exit 1)"""
        monkeypatch.setenv("INPUT_CIRCUIT", "sha256_preimage")
        client = make_mock_client()
        with pytest.raises(SystemExit) as exc:
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        assert exc.value.code == 1
        client.upload_job_input.assert_not_called()

    def test_shell_metachar_circuit_rejected(self, mock_env, monkeypatch):
        """shell-metachar circuit → treated as string and rejected"""
        monkeypatch.setenv("INPUT_CIRCUIT", "$(rm -rf /)")
        client = make_mock_client()
        with pytest.raises(SystemExit) as exc:
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        assert exc.value.code == 1
        client.upload_job_input.assert_not_called()

    def test_path_traversal_circuit_rejected(self, mock_env, monkeypatch):
        """path traversal in circuit name → rejected"""
        monkeypatch.setenv("INPUT_CIRCUIT", "../../../etc/passwd")
        client = make_mock_client()
        with pytest.raises(SystemExit) as exc:
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        assert exc.value.code == 1


class TestProviderAllowlist:
    """Provider 白名單測試。"""

    def test_invalid_provider_rejected(self, mock_env, monkeypatch):
        """non-allowlist provider → rejected"""
        monkeypatch.setenv("INPUT_BACKEND", "aws:braket-sv1")
        client = make_mock_client()
        with pytest.raises(ValueError, match="provider 'aws' 不在白名單"):
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)

    def test_missing_colon_format_rejected(self, mock_env, monkeypatch):
        """backend without colon → rejected"""
        monkeypatch.setenv("INPUT_BACKEND", "rigetti_cepheus_1_108q")
        client = make_mock_client()
        with pytest.raises(ValueError, match="格式錯誤"):
            run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)


class TestValidQuotePasses:
    """合法報價通過測試。"""

    def test_valid_quote_submits(self, mock_env):
        """valid quote < cap → job submitted"""
        client = make_mock_client(cost_usd=0.25)
        run_real.run(client, 0.50, 1024, "rigetti:cepheus-1-108q", config_cls=FakeJobSubmissionConfig)
        client.create_job.assert_called_once_with("job-456")
        client.cancel_job.assert_not_called()


class TestValidateQuoteUnit:
    """validate_quote 單元測試。"""

    def test_none_raises(self):
        with pytest.raises(run_real.QuoteAbort, match="None"):
            run_real.validate_quote(None, 0.50)

    def test_nan_raises(self):
        with pytest.raises(run_real.QuoteAbort, match="not finite"):
            run_real.validate_quote(float("nan"), 0.50)

    def test_negative_raises(self):
        with pytest.raises(run_real.QuoteAbort, match="negative"):
            run_real.validate_quote(-1.0, 0.50)

    def test_over_cap_raises(self):
        with pytest.raises(run_real.QuoteAbort, match=r"\$0\.60.*cap"):
            run_real.validate_quote(0.60, 0.50)

    def test_valid_passes(self):
        run_real.validate_quote(0.25, 0.50)


class TestParseBackend:
    """parse_backend 單元測試。"""

    def test_valid_rigetti(self):
        provider, full_id = run_real.parse_backend("rigetti:cepheus-1-108q", "rigetti:default")
        assert provider == "rigetti"
        assert full_id == "rigetti:cepheus-1-108q"

    def test_valid_iqm(self):
        provider, full_id = run_real.parse_backend("iqm:garnet", "rigetti:default")
        assert provider == "iqm"

    def test_valid_ionq(self):
        provider, full_id = run_real.parse_backend("ionq:harmony", "rigetti:default")
        assert provider == "ionq"

    def test_empty_uses_default(self):
        provider, full_id = run_real.parse_backend("", "rigetti:cepheus-1-108q")
        assert full_id == "rigetti:cepheus-1-108q"

    def test_missing_colon_raises(self):
        with pytest.raises(ValueError, match="格式錯誤"):
            run_real.parse_backend("rigetti_cepheus", "rigetti:default")

    def test_invalid_provider_raises(self):
        with pytest.raises(ValueError, match="白名單"):
            run_real.parse_backend("ibm:brisbane", "rigetti:default")
