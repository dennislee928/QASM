# Lab 0 — OpenQASM circuits on a local simulator

Lab 0 is the credential-free starting point for the QASM / PQC-study
quantum labs. It ships four small OpenQASM circuits (Bell, 3-qubit GHZ,
3-qubit QFT, 2-qubit Grover) and a thin runner that executes them on
the **Qiskit Aer local simulator**.

This lab is **simulator-only and credential-free**. It does not talk to
IBM Quantum, Classiq, or any other remote backend. There are no API
tokens, no environment secrets, and the draft CI workflow
(`ci/lab0-sim.yml`) must not reference any GitHub secret.

Classiq execution (later) relies on Dennis's Academic Access — personal, non-commercial use only.

## Why Python is used here

Team preference is to avoid Python except where a quantum simulator
genuinely requires it. **Python is used here only as a thin runner
because local quantum simulation (Qiskit/Aer) has no native Go/Rust
equivalent.** The runner (`run_sim.py`) loads each `.qasm` file, runs
a fixed number of shots with a fixed `seed_simulator`, prints counts,
and optionally asserts the empirical distribution against
`expected.json`. Classical crypto work stays in its own Go/C pipeline
and must not share this job or this `requirements.txt`.

## Circuits

| File | Description | Ideal distribution |
| --- | --- | --- |
| `circuits/bell.qasm` | 2-qubit Bell state \|Φ+⟩ | 50/50 on `00` and `11` |
| `circuits/ghz.qasm` | 3-qubit GHZ | 50/50 on `000` and `111` |
| `circuits/qft.qasm` | 3-qubit QFT on \|000⟩ | uniform 1/8 on all 8 basis states |
| `circuits/grover.qasm` | 2-qubit Grover, 1 marked state (`11`), 1 iteration | `11` with probability 1 |

Circuits are written in **OpenQASM 3.0** (`include "stdgates.inc"`).
The runner will fall back to the OpenQASM 2.0 importer and record the
dialect if a file cannot be parsed as 3.0.

Bitstrings follow Qiskit's little-endian convention: the leftmost
character is the highest-index qubit (`q_{n-1} … q_0`).

## Pinned versions

See `requirements.txt`. Versions pinned for this skeleton
(resolved 2026-12-06, Asia/Taipei):

- `qiskit==2.6.3`
- `qiskit-aer==0.18.4`
- `qiskit-qasm3-import==0.6.0` — required to parse OpenQASM 3.0 in Qiskit 2.x (`qiskit.qasm3.load` is not bundled)

Circuits are OpenQASM 3.0 on purpose. A 2.0 rewrite is only needed if you
drop `qiskit-qasm3-import`; the runner will try the OpenQASM 2.0 importer
as a fallback, but the shipped `.qasm` files are 3.0 and will not parse as 2.0.

## Run locally (no credentials)

```bash
cd lab0
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_sim.py          # print counts
python run_sim.py --check  # assert TV distance vs ideal (what CI runs)
python run_sim.py --check --strict  # also require exact seed_counts snapshot
```

Reproducibility knobs (must stay in sync with `expected.json`):

- `shots = 1024`
- `seed_simulator = 42`
- Aer method: `statevector`

`expected.json` lists the **ideal** outcome distribution for each
circuit, plus a `seed_counts` snapshot taken from a local Aer run
(Python 3.13.5, Linux x86_64, `qiskit==2.6.3`, `qiskit-aer==0.18.4`,
`seed_simulator=42`, 1024 shots). CI (`--check`) asserts that the
total-variation distance between the empirical distribution and the
ideal one is ≤ 0.08, and that probability mass on unexpected
bitstrings is ≤ 0.02. Exact `seed_counts` matching is available via
`--strict` for same-machine determinism, but is **not** used as a CI
gate — Aer shot sampling can differ across OS/arch even with a fixed
seed. True QPU jobs (later) must never use exact count matching as a
pass/fail gate either, only as evidence, because hardware noise makes
counts non-deterministic.

## Draft CI

`ci/lab0-sim.yml` is a draft GitHub Actions workflow for a clean
`ubuntu-latest` runner:

- least-privilege `permissions: { contents: read }`
- third-party actions pinned by commit SHA (SHAs recorded from
  `actions/checkout@v7.0.1` and `actions/setup-python@v7.1.0` on
  2026-12-06; re-verify before stacking)
- isolated job installing only this directory's pinned
  `requirements.txt`
- runs `python run_sim.py --check`
- **no secrets**

When the CTO stacks this skeleton onto the main `dennislee928/QASM`
PR branch, the workflow file should be moved (or copied) to
`.github/workflows/lab0-sim.yml`. Until then this tree stays on the
box only: no push, no PR, no merge.

## What this lab does not do

- It does not call IBM Quantum Runtime or Classiq.
- It does not consume any cloud token or Academic Access credential.
- Real-QPU / Classiq jobs, if added later, belong in a **separate**
  optional workflow (`workflow_dispatch` or a protected Environment),
  never as a CI pass/fail gate, and never triggered from
  `pull_request` / `pull_request_target`.
