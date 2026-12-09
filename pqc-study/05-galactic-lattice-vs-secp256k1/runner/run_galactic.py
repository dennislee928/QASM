"""Submit the toy-ECDLP circuit to the real Open Quantum service, reusing lab 04's runner.

Every safety guard comes from lab 04 unchanged: dry-run default ON (only OQ_DRY_RUN="0"
submits a real job), a hard credits cap, Public-plan-only selection, the backend whitelist,
shots <= 1024, the free calibration pre-flight, and best-effort cancel on abort. This file
only points that runner at this lab's circuit and output folder, then calls it.

This is an evidence-only experiment, NOT a CI pass/fail gate. The honest result it is built
to produce: the toy discrete log is recovered, and secp256k1 is left untouched (see report.py).
"""
import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
LAB = HERE.parent
CIRCUITS = LAB / "circuits"
OUT = LAB / "out"
RUNNER_04 = LAB.parent / "04-openquantum-real" / "runner"

sys.path.insert(0, str(RUNNER_04))        # analysis / preflight / lessons / run_real

import run_real                            # noqa: E402

# Point the shared runner at THIS lab's single whitelisted circuit and output folder.
run_real.CIRCUITS = CIRCUITS
run_real.OUT = OUT
run_real.CIRCUIT_WHITELIST = {"ecdlp_toy_z4": CIRCUITS / "ecdlp_toy_z4.qasm"}


def main():
    os.environ.setdefault("INPUT_CIRCUIT", "ecdlp_toy_z4")
    if (os.environ.get("INPUT_CIRCUIT") or "").strip() != "ecdlp_toy_z4":
        print("ABORT: this lab only runs the whitelisted circuit 'ecdlp_toy_z4'", flush=True)
        raise SystemExit(1)
    try:
        cap, shots_cap, default_backend = run_real.read_caps()
        run_real.run(run_real.make_client(), cap, shots_cap, default_backend)
    except run_real.Abort as a:
        raise SystemExit(a.code)


if __name__ == "__main__":
    main()
