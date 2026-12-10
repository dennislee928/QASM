"""Offline mock harness for lab 05 — no network, no secrets, no credits.

    python mock_test.py

Checks the toy curve, the generated circuit's ideal distribution (via lab 04's analysis.py),
the classical discrete-log decoding, and that report.py renders an honest "secp256k1 NOT
broken" verdict for dry-run, failed, and completed evidence. The Open-Quantum-SDK-dependent
parts (run_galactic's whitelist guard) are exercised only when the SDK is installed.
"""
import json
import pathlib
import sys
import traceback

HERE = pathlib.Path(__file__).resolve().parent
LAB = HERE.parent
RUNNER_04 = LAB.parent / "04-openquantum-real" / "runner"
sys.path.insert(0, str(RUNNER_04))
sys.path.insert(0, str(HERE))

import re                  # noqa: E402

import analysis            # noqa: E402  (lab 04)
import preflight           # noqa: E402  (lab 04)
import toy_curve           # noqa: E402
import report              # noqa: E402

CIRCUIT = LAB / "circuits" / "ecdlp_toy_z4.qasm"
PASS, FAIL = [], []


def check(name, fn):
    try:
        fn()
        PASS.append(name)
        print(f"  ok  {name}")
    except Exception as e:                 # noqa: BLE001
        FAIL.append((name, e))
        print(f"FAIL  {name}: {e}")
        traceback.print_exc()


def ideal_counts(shots=4096):
    """Counts proportional to the ideal distribution (keys already c[n-1]..c[0])."""
    dist, _ = analysis.ideal_distribution(CIRCUIT.read_text())
    return {k: round(p * shots) for k, p in dist.items()}


def completed_evidence(counts):
    hyp = analysis.hypothesis_for("ecdlp_toy_z4", CIRCUIT.read_text())
    ana = analysis.analyze(hyp, counts)
    return {
        "dry_run": False, "status": "Completed", "backend": "rigetti:cepheus-1-108q",
        "shots": sum(counts.values()), "circuit": "ecdlp_toy_z4",
        "combo_total": 1, "counts": counts, "hypothesis": hyp, "analysis": ana,
    }


# --- toy curve ---
def t_curve():
    assert toy_curve.is_on_curve(toy_curve.G)
    assert toy_curve.order(toy_curve.G) == 4
    assert toy_curve.public_point() == (2, 9)
    assert toy_curve.recover_check(3) is True
    assert toy_curve.recover_check(2) is False
    assert toy_curve.recover_check(0) is False


# --- circuit ideal distribution ---
def t_ideal():
    hyp = analysis.hypothesis_for("ecdlp_toy_z4", CIRCUIT.read_text())
    assert hyp["n_qubits"] == 7 and hyp["n_clbits"] == 5
    assert abs(hyp["null_p_uniform_noise"] - 0.25) < 1e-9
    assert hyp["testable"] is True
    assert hyp["order_marker"] == {"clbit": 4, "expected": "1"}
    assert len(hyp["success_states"]) == 4
    for s in hyp["success_states"]:
        body = s[1:]
        v, u = int(body[0:2], 2), int(body[2:4], 2)
        assert (v % 4) == (3 * u) % 4, (s, u, v)


# --- classical decoding recovers the toy key ---
def t_decode_ideal():
    table, k_hat, votes, informative, total = report._decode_outcomes(ideal_counts())
    assert k_hat == toy_curve.SECRET_K, (k_hat, votes)
    assert toy_curve.recover_check(k_hat)
    assert informative > 0 and informative < total     # even-u outcomes carry no info
    # every informative outcome must vote for the same k
    assert set(votes) == {toy_curve.SECRET_K}, votes


def t_decode_reversed_order():
    """If the device emits bits reversed, analysis+report must still recover k."""
    counts = ideal_counts()
    rev = {k[::-1]: v for k, v in counts.items()}
    hyp = analysis.hypothesis_for("ecdlp_toy_z4", CIRCUIT.read_text())
    norm = report._normalized_counts({}, rev, hyp)
    _, k_hat, _, _, _ = report._decode_outcomes(norm)
    assert k_hat == toy_curve.SECRET_K, k_hat


# --- report renders honestly in every case ---
def t_report_completed():
    rep = report.build_report(completed_evidence(ideal_counts()))
    assert rep["verdict"]["secp256k1_broken"] is False
    assert rep["verdict"]["bitcoin_crackable_by_this"] is False
    assert rep["toy_result"]["recovered"] is True
    assert rep["toy_result"]["k_hat"] == toy_curve.SECRET_K
    md = report.to_markdown(rep)
    assert "secp256k1 broken:** `False`" in md
    assert "NOT" in md and "2330" in md


def t_report_dry_run():
    rep = report.build_report({"dry_run": True, "hypothesis": {}, "analysis": {}})
    assert rep["verdict"]["secp256k1_broken"] is False
    assert rep["toy_result"]["recovered"] is False
    md = report.to_markdown(rep)
    assert "dry run" in md.lower()


def t_report_failed_noise():
    """A noisy/failed completion must not claim recovery, but verdict stays 'not broken'."""
    noise = {format(i, "05b"): 10 for i in range(16, 32)}  # marker=1, uniform body
    rep = report.build_report(completed_evidence(noise))
    assert rep["verdict"]["secp256k1_broken"] is False
    # uniform body: k votes tie-break to some value but recover_check may pass or fail;
    # the real-world verdict must be independent of it
    assert rep["verdict"]["bitcoin_crackable_by_this"] is False


def t_coupling_map_routing():
    """The toy circuit must become legal on a hardware coupling map (the real run's failure)."""
    txt = CIRCUIT.read_text()
    ideal0 = analysis.ideal_distribution(txt)[0]
    # a line map 0-1-...-10: qubits 0 and 5 are NOT directly coupled (the real abort),
    # so the oracle's Toffolis must be routed with SWAPs.
    cmap = {frozenset((i, i + 1)) for i in range(10)}
    routed, info = preflight.route_circuit(txt, 7, cmap, list(range(11)), avoid=[])
    assert routed is not None, info
    assert info["swaps_inserted"] > 0
    assert analysis.ideal_distribution(routed)[0] == ideal0      # logical result unchanged
    used = set()
    for line in routed.splitlines():
        code = line.split("//")[0].strip().rstrip(";")
        if code.startswith("qreg"):
            continue
        qidx = [int(x) for x in re.findall(r"q\[(\d+)\]", code)]
        used |= set(qidx)
        if re.match(r"(cx|cu1|cz|cp)\b", code):
            assert len(qidx) != 2 or frozenset(qidx) in cmap, code  # every 2-qubit gate on a real edge
    # used (virtual) qubits must be contiguous, and on a line that means q[0..6]
    assert info["contiguous"] and sorted(used) == list(range(min(used), max(used) + 1)), sorted(used)
    # and the routed circuit still lets us recover the toy key
    counts = {k: round(p * 4096) for k, p in analysis.ideal_distribution(routed)[0].items()}
    _, k_hat, _, _, _ = report._decode_outcomes(counts)
    assert k_hat == toy_curve.SECRET_K


def t_run_galactic_whitelist():
    try:
        import run_galactic           # noqa: F401
    except ImportError as e:
        print(f"  skip run_galactic (SDK not installed locally: {e})")
        return
    import run_real
    assert set(run_real.CIRCUIT_WHITELIST) == {"ecdlp_toy_z4"}
    assert run_real.OUT == LAB / "out"


def t_recover_completed_job():
    from datetime import datetime, timezone
    from tempfile import TemporaryDirectory
    from types import SimpleNamespace
    from unittest.mock import patch

    try:
        import run_galactic
    except ModuleNotFoundError as e:
        if e.name == "openquantum_sdk":
            print("  skip recovery (SDK not installed locally)")
            return
        raise

    counts = ideal_counts(256)
    observed = SimpleNamespace(status="Queued", output_data_url="mock://results")

    def get_job(job_id):
        assert job_id == "existing-job"
        return observed

    client = SimpleNamespace(get_job=get_job, download_job_output=lambda job: counts)
    checkpoint = {
        "job_id": "existing-job",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "evidence": completed_evidence(counts),
    }
    with TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp)
        (out / "pending.json").write_text(json.dumps(checkpoint))
        with patch.object(run_galactic, "OUT", out), patch.object(run_galactic.run_real, "OUT", out), \
                patch.object(run_galactic.run_real, "make_client", return_value=client):
            try:
                run_galactic.poll_job(recover=True)
            except SystemExit as e:
                assert "Queued" in str(e)
            else:
                raise AssertionError("Recovery must stop if the hardware job is still queued")
            assert not (out / "evidence.json").exists()

            observed.status = "Completed"
            run_galactic.poll_job(recover=True)
            evidence = json.loads((out / "evidence.json").read_text())
            assert evidence["job_id"] == "existing-job"
            assert evidence["counts"] == counts
            assert report.build_report(evidence)["toy_result"]["recovered"]


if __name__ == "__main__":
    for name, fn in [
        ("toy_curve", t_curve),
        ("ideal_distribution", t_ideal),
        ("decode_recovers_k", t_decode_ideal),
        ("decode_reversed_bit_order", t_decode_reversed_order),
        ("report_completed", t_report_completed),
        ("report_dry_run", t_report_dry_run),
        ("report_failed_noise", t_report_failed_noise),
        ("coupling_map_routing", t_coupling_map_routing),
        ("run_galactic_whitelist", t_run_galactic_whitelist),
        ("recover_completed_job", t_recover_completed_job),
    ]:
        check(name, fn)
    print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
    sys.exit(1 if FAIL else 0)
