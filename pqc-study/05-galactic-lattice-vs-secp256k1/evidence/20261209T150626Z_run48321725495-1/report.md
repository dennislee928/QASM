# Galactic lattice algorithm vs secp256k1 — can Bitcoin be cracked?

> **Evidence-only report. Not a CI pass/fail gate.**

**Question:** Can the Galactic quasi-polynomial quantum algorithm for integral and module lattices crack ECDSA on secp256k1 (i.e. can Bitcoin be cracked)?

## Verdict

- **secp256k1 broken:** `False`
- **Bitcoin crackable by this:** `False`

secp256k1 is NOT broken. This was a dry run (no job executed); scaling to secp256k1 needs ~2330 logical qubits and ~1e+11 Toffoli gates, versus 108 noisy physical / 0 logical qubits available. The lattice algorithm in the title does not target ECDLP at all.

## Why the lattice algorithm does not apply

The Galactic algorithm solves (approximate) SVP on ideal/module lattices of number fields. secp256k1's security is the elliptic-curve discrete log problem (ECDLP). No reduction is known from ECDLP to module-lattice SVP, so a faster lattice solver does not yield a secp256k1 break. The known quantum threat to secp256k1 is Shor's discrete-log algorithm — the primitive this toy circuit runs on an order-4 group.

## What ran on real hardware (toy ECDLP)

- Curve: `y^2 = x^3 + 7 over F_11 (same shape as secp256k1: y^2 = x^3 + 7)`
- Generator G = `[2, 2]` (order 4), public point Q = `[2, 9]`, secret k = `3`
- Backend: `rigetti:cepheus-1-108q`, shots: `256`, dry-run: `False`, job status: `Queued`
- Coupling-map routing: placed on physical qubits `[0, 1, 2, 3, 4, 5, 6]`, `24` SWAP(s) = `72` extra CNOT(s) inserted so every 2-qubit gate lands on a live edge.

- No measured counts in this evidence file (dry run or no completed job), so there is nothing to decode. The verdict above still holds.

## Scale gap to the real curve

| | this toy run | secp256k1 |
|---|---|---|
| group order | 4 (2 bits) | ~2²⁵⁶ (256 bits) |
| logical qubits | 7 physical | ~2330 logical |
| Toffoli gates | ~16 | ~1e+11 |
| hardware here | 108 noisy physical / 0 logical | — |

Scale estimate: Roetteler, Naehrig, Svore, Lauter — Quantum resource estimates for computing elliptic curve discrete logarithms, ASIACRYPT 2017.

---
_Generated 2026-12-09T15:06:17.567745+00:00._
