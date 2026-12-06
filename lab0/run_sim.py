# Python used here only as a thin runner because local quantum simulation
# (Qiskit/Aer) has no native Go/Rust equivalent.

"""Lab 0 local Aer simulator runner.

Loads the OpenQASM circuits in ./circuits/, runs each on the Qiskit Aer
local simulator with a fixed seed (no network, no IBM/Classiq credentials),
and prints measurement counts. Pass --check to compare the empirical
distribution against expected.json (ideal probabilities + tolerance).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Fixed for reproducibility. Must stay in sync with expected.json.
SEED = 42
SHOTS = 1024

ROOT = Path(__file__).resolve().parent
CIRCUITS_DIR = ROOT / "circuits"
EXPECTED_PATH = ROOT / "expected.json"

CIRCUITS = ("bell", "ghz", "qft", "grover")


def load_circuit(path: Path):
    """Load an OpenQASM 3.0 file; fall back to OpenQASM 2.0 if needed."""
    from qiskit import qasm2, qasm3
    from qiskit.exceptions import MissingOptionalLibraryError
    from qiskit.qasm3 import QASM3ImporterError

    try:
        return qasm3.load(str(path)), "openqasm3"
    except MissingOptionalLibraryError as exc:
        raise RuntimeError(
            f"OpenQASM 3.0 loader missing while reading {path}. "
            "Install the pinned extra: pip install 'qiskit-qasm3-import==0.6.0' "
            "(Qiskit 2.x does not bundle an OpenQASM 3 parser)."
        ) from exc
    except (QASM3ImporterError, FileNotFoundError, ValueError, OSError) as exc:
        # FileNotFoundError can also come from a missing stdgates.inc include
        # resolution failure on some importer versions.
        try:
            return qasm2.load(str(path)), "openqasm2"
        except Exception as exc2:  # noqa: BLE001 — surface both parse errors
            raise RuntimeError(
                f"Failed to load {path} as OpenQASM 3.0 ({exc}) "
                f"or OpenQASM 2.0 ({exc2})"
            ) from exc2


def run_circuit(name: str, shots: int = SHOTS, seed: int = SEED) -> dict:
    from qiskit_aer import AerSimulator

    path = CIRCUITS_DIR / f"{name}.qasm"
    if not path.is_file():
        raise FileNotFoundError(f"Missing circuit file: {path}")

    circuit, dialect = load_circuit(path)
    # AerSimulator(seed_simulator=...) plus run(shots=...) is the local,
    # credential-free path. Nothing here talks to IBM or Classiq.
    simulator = AerSimulator(seed_simulator=seed, method="statevector")
    result = simulator.run(circuit, shots=shots).result()
    counts = {str(k): int(v) for k, v in result.get_counts().items()}
    return {
        "name": name,
        "dialect": dialect,
        "shots": shots,
        "seed": seed,
        "counts": counts,
    }


def total_variation(counts: dict[str, int], ideal: dict[str, float], shots: int) -> float:
    """TV distance between the empirical distribution and the ideal probs."""
    keys = set(counts) | set(ideal)
    acc = 0.0
    for key in keys:
        empirical = counts.get(key, 0) / shots
        acc += abs(empirical - float(ideal.get(key, 0.0)))
    return 0.5 * acc


def check_results(runs: list[dict], expected: dict, strict: bool = False) -> list[str]:
    failures: list[str] = []
    expected_shots = int(expected["shots"])
    expected_seed = int(expected["seed"])
    max_tv = float(expected["tolerance"]["max_total_variation"])
    max_unexpected = float(expected["tolerance"]["max_unexpected_probability"])

    for run in runs:
        name = run["name"]
        spec = expected["circuits"].get(name)
        if spec is None:
            failures.append(f"{name}: not listed in expected.json")
            continue
        if run["shots"] != expected_shots or run["seed"] != expected_seed:
            failures.append(
                f"{name}: runner shots/seed={run['shots']}/{run['seed']} "
                f"!= expected {expected_shots}/{expected_seed}"
            )
        ideal = {str(k): float(v) for k, v in spec["ideal"].items()}
        counts = run["counts"]
        shots = run["shots"]
        tv = total_variation(counts, ideal, shots)
        unexpected = sum(counts.get(k, 0) for k in counts if k not in ideal) / shots
        if unexpected > max_unexpected:
            failures.append(
                f"{name}: unexpected outcomes probability {unexpected:.4f} "
                f"> {max_unexpected} (counts={counts})"
            )
        if tv > max_tv:
            failures.append(
                f"{name}: total-variation distance {tv:.4f} > {max_tv} "
                f"(counts={counts}, ideal={ideal})"
            )
        # seed_counts is a recorded snapshot from a local Aer run. Exact
        # equality can differ across OS/arch, so it is only enforced when
        # the caller passes strict=True (--strict). CI uses TV tolerance.
        snapshot = spec.get("seed_counts")
        if strict and snapshot is not None:
            snap = {str(k): int(v) for k, v in snapshot.items()}
            if counts != snap:
                failures.append(
                    f"{name}: seed_counts mismatch: got {counts}, expected {snap}"
                )
    return failures


def format_counts(counts: dict[str, int]) -> str:
    return " ".join(f"{k}:{v}" for k, v in sorted(counts.items()))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lab 0 Aer local simulator runner")
    parser.add_argument(
        "--check",
        action="store_true",
        help="assert empirical distributions against expected.json (TV tolerance)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="also require an exact match to per-circuit seed_counts snapshots "
        "(same Aer version / arch; may be flaky across platforms, so CI "
        "should use --check only)",
    )
    parser.add_argument("--shots", type=int, default=SHOTS)
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args(argv)

    runs = [run_circuit(name, shots=args.shots, seed=args.seed) for name in CIRCUITS]
    for run in runs:
        print(
            f"{run['name']}: dialect={run['dialect']} shots={run['shots']} "
            f"seed={run['seed']} counts={{ {format_counts(run['counts'])} }}"
        )

    if not args.check:
        return 0

    if not EXPECTED_PATH.is_file():
        print(f"ERROR: missing {EXPECTED_PATH}", file=sys.stderr)
        return 2
    expected = json.loads(EXPECTED_PATH.read_text(encoding="utf-8"))
    failures = check_results(runs, expected, strict=args.strict)
    if failures:
        print("CHECK FAILED:", file=sys.stderr)
        for item in failures:
            print(f"  - {item}", file=sys.stderr)
        return 1
    print("CHECK PASSED: all circuits match expected.json within tolerance")
    return 0


if __name__ == "__main__":
    sys.exit(main())
