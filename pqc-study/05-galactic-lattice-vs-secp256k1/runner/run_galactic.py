"""Submit the toy-ECDLP circuit to the real Open Quantum service, reusing lab 04's runner.

Every safety guard comes from lab 04 unchanged: dry-run default ON (only OQ_DRY_RUN="0"
submits a real job), a hard credits cap, Public-plan-only selection, the backend whitelist,
shots <= 1024, the free calibration pre-flight, and best-effort cancel on abort. This file
only points that runner at this lab's circuit and output folder, then calls it.

This is an evidence-only experiment, NOT a CI pass/fail gate. The honest result it is built
to produce: the toy discrete log is recovered, and secp256k1 is left untouched (see report.py).
"""
import argparse
import json
import math
import os
import pathlib
import sys
from datetime import datetime, timedelta, timezone

HERE = pathlib.Path(__file__).resolve().parent
LAB = HERE.parent
CIRCUITS = LAB / "circuits"
OUT = LAB / "out"
JOB_TIMEOUT_S = 12 * 60 * 60
POLL_SLICE_S = 5 * 60 * 60
RUNNER_04 = LAB.parent / "04-openquantum-real" / "runner"

sys.path.insert(0, str(RUNNER_04))        # analysis / preflight / lessons / run_real

import run_real                            # noqa: E402

# Point the shared runner at THIS lab's single whitelisted circuit and output folder.
run_real.CIRCUITS = CIRCUITS
run_real.OUT = OUT
run_real.CIRCUIT_WHITELIST = {"ecdlp_toy_z4": CIRCUITS / "ecdlp_toy_z4.qasm"}


def poll_job(final_poll=False, recover=False):
    pending = json.loads((OUT / "pending.json").read_text())
    created_at = datetime.fromisoformat(pending["created_at"])
    evidence, job_id = pending["evidence"], pending["job_id"]
    client = run_real.make_client()
    if recover:
        final = client.get_job(job_id)
        if final.status != "Completed":
            raise SystemExit(f"Hardware job {job_id} is {final.status}; recovery requires a completed job.")
        if source_run := os.environ.get("OQ_SOURCE_WORKFLOW_RUN"):
            evidence["source_workflow_run_id"] = source_run
        run_real.record_job(client, evidence, job_id, created_at, final)
        return

    deadline = created_at + timedelta(seconds=JOB_TIMEOUT_S)
    remaining = math.ceil((deadline - datetime.now(timezone.utc)).total_seconds())
    # Allow one last status check even if a GitHub runner started after the deadline.
    timeout = max(1, min(POLL_SLICE_S, remaining))
    run_real.collect_job(
        client, evidence, job_id, created_at, timeout, deadline=deadline,
    )
    if final_poll and not (OUT / "evidence.json").is_file():
        raise SystemExit("The hardware job is still pending; rerun this poll to resume it.")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--submit-only", action="store_true")
    mode.add_argument("--poll", action="store_true")
    mode.add_argument("--final-poll", action="store_true")
    mode.add_argument("--recover", action="store_true")
    args = parser.parse_args()
    if args.poll or args.final_poll or args.recover:
        poll_job(final_poll=args.final_poll, recover=args.recover)
        return

    os.environ.setdefault("INPUT_CIRCUIT", "ecdlp_toy_z4")
    if (os.environ.get("INPUT_CIRCUIT") or "").strip() != "ecdlp_toy_z4":
        print("ABORT: this lab only runs the whitelisted circuit 'ecdlp_toy_z4'", flush=True)
        raise SystemExit(1)
    try:
        cap, shots_cap, default_backend = run_real.read_caps()
        run_real.run(
            run_real.make_client(), cap, shots_cap, default_backend,
            job_timeout=JOB_TIMEOUT_S, submit_only=args.submit_only,
        )
    except run_real.Abort as a:
        raise SystemExit(a.code)


if __name__ == "__main__":
    main()
