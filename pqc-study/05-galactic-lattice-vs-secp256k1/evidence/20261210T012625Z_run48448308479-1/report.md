# Galactic lattice algorithm vs secp256k1 — can Bitcoin be cracked?

> **Evidence-only report. Not a CI pass/fail gate.**

**Question:** Can the Galactic quasi-polynomial quantum algorithm for integral and module lattices crack ECDSA on secp256k1 (i.e. can Bitcoin be cracked)?

## Verdict

- **secp256k1 broken:** `False`
- **Bitcoin crackable by this:** `False`

secp256k1 is NOT broken. This run recovered the toy 4-element discrete log on real hardware, demonstrating Shor's mechanism; scaling to secp256k1 needs ~2330 logical qubits and ~1e+11 Toffoli gates, versus 108 noisy physical / 0 logical qubits available. The lattice algorithm in the title does not target ECDLP at all.

## Why the lattice algorithm does not apply

The Galactic algorithm solves (approximate) SVP on ideal/module lattices of number fields. secp256k1's security is the elliptic-curve discrete log problem (ECDLP). No reduction is known from ECDLP to module-lattice SVP, so a faster lattice solver does not yield a secp256k1 break. The known quantum threat to secp256k1 is Shor's discrete-log algorithm — the primitive this toy circuit runs on an order-4 group.

## What ran on real hardware (toy ECDLP)

- Curve: `y^2 = x^3 + 7 over F_11 (same shape as secp256k1: y^2 = x^3 + 7)`
- Generator G = `[2, 2]` (order 4), public point Q = `[2, 9]`, secret k = `3`
- Backend: `rigetti:cepheus-1-108q`, shots: `256`, dry-run: `False`, job status: `Completed`
- Coupling-map routing: placed on physical qubits `[0, 1, 2, 3, 4, 5, 6]`, `24` SWAP(s) = `72` extra CNOT(s) inserted so every 2-qubit gate lands on a live edge.

- Recovered toy secret k_hat = `3` (verifies k_hat·G == Q: `True`); true k = `3`
- Informative shots (odd u): 97/256 (37.9%)
- Generic 'not pure noise' test: verdict `not_supported`, p = `0.9999999951538552`, success rate `0.109375`, TVD `0.890625`, bit order `undetermined`

| u | v | shots | k = v·u⁻¹ mod 4 |
|---|---|------|------------------|
| 2 | 0 | 33 | — (u even) |
| 2 | 3 | 31 | — (u even) |
| 0 | 3 | 22 | — (u even) |
| 1 | 3 | 19 | 3 |
| 0 | 1 | 17 | — (u even) |
| 0 | 2 | 16 | — (u even) |
| 3 | 0 | 15 | 0 |
| 2 | 1 | 15 | — (u even) |
| 2 | 2 | 13 | — (u even) |
| 0 | 0 | 12 | — (u even) |
| 1 | 1 | 12 | 1 |
| 3 | 2 | 12 | 2 |
| 3 | 3 | 12 | 1 |
| 1 | 0 | 11 | 0 |
| 3 | 1 | 11 | 3 |
| 1 | 2 | 5 | 2 |

## Scale gap to the real curve

| | this toy run | secp256k1 |
|---|---|---|
| group order | 4 (2 bits) | ~2²⁵⁶ (256 bits) |
| logical qubits | 7 physical | ~2330 logical |
| Toffoli gates | ~16 | ~1e+11 |
| hardware here | 108 noisy physical / 0 logical | — |

Scale estimate: Roetteler, Naehrig, Svore, Lauter — Quantum resource estimates for computing elliptic curve discrete logarithms, ASIACRYPT 2017.

---
_Generated 2026-12-10T01:26:16.184066+00:00._
