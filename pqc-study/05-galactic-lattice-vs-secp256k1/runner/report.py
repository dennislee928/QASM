"""Turn the measured classical bits in out/evidence.json into a human-readable report
(report.md + report.json) that answers the question honestly:

  Can the "Galactic quasi-polynomial quantum algorithms for integral and module lattices"
  crack ECDSA on secp256k1 (i.e. can Bitcoin be cracked)?

The report states the result of THIS run (toy discrete log recovered, or not, on real
hardware) and the standing facts that decide the real-world question:

  1. That lattice algorithm solves (approximate) shortest-vector problems on ideal/module
     lattices of number fields. secp256k1's security rests on the elliptic-curve discrete
     log problem (ECDLP). There is no known reduction from ECDLP to module-lattice SVP, so
     breaking lattices does not break secp256k1.
  2. The known quantum attack on secp256k1 is Shor's discrete-log algorithm (the primitive
     this toy circuit runs on an order-4 group). At full scale it needs ~2330 logical qubits
     and ~1.3e11 Toffoli gates (Roetteler, Naehrig, Svore, Lauter, ASIACRYPT 2017). Today's
     device offers ~108 noisy PHYSICAL qubits and 0 error-corrected logical qubits.

So the verdict is "secp256k1 NOT broken" regardless of how the toy run turns out; a successful
toy recovery demonstrates the mechanism, a failed one shows noise already wins at 7 qubits.

Standard library only. Run after run_galactic.py; safe to run on a dry-run evidence file.
"""
import json
import pathlib
import sys
from datetime import datetime, timezone

HERE = pathlib.Path(__file__).resolve().parent
LAB = HERE.parent
OUT = LAB / "out"
RUNNER_04 = LAB.parent / "04-openquantum-real" / "runner"

sys.path.insert(0, str(RUNNER_04))
sys.path.insert(0, str(HERE))
import analysis          # noqa: E402  (lab 04)
import toy_curve         # noqa: E402

# secp256k1 full-scale resource estimate (Roetteler et al., ASIACRYPT 2017, 256-bit ECDLP).
SECP256K1 = {
    "curve": "secp256k1: y^2 = x^3 + 7 over F_p, p ~ 2^256",
    "group_order_bits": 256,
    "logical_qubits_needed": 2330,
    "toffoli_gates_needed": 1.3e11,
    "reference": "Roetteler, Naehrig, Svore, Lauter — Quantum resource estimates for "
                 "computing elliptic curve discrete logarithms, ASIACRYPT 2017",
}
DEVICE = {
    "name": "Rigetti Cepheus-1-108Q (default backend)",
    "physical_qubits": 108,
    "logical_qubits": 0,
    "note": "noisy intermediate-scale (NISQ); no quantum error correction",
}


def _decode_outcomes(counts):
    """counts: {5-bit key c4..c0 (marker=char0)} -> n. Returns per-(u,v) rows and a k vote.

    For each outcome with odd u, Shor's discrete-log step gives k = v * u^-1 (mod 4).
    """
    order = toy_curve.SUBGROUP_ORDER
    rows = {}
    k_votes = {}
    informative = 0
    total = sum(counts.values())
    for key, n in counts.items():
        body = key[1:]                       # drop marker char
        if len(body) < 4:
            continue
        v = int(body[0:2], 2)
        u = int(body[2:4], 2)
        row = rows.setdefault((u, v), {"u": u, "v": v, "count": 0})
        row["count"] += n
        if u % 2 == 1:                       # u invertible mod 4 -> usable
            k = (v * pow(u, -1, order)) % order
            row["k_from_this_outcome"] = k
            k_votes[k] = k_votes.get(k, 0) + n
            informative += n
        else:
            row["k_from_this_outcome"] = None  # u even: no information (phase ambiguity)
    table = sorted(rows.values(), key=lambda r: -r["count"])
    k_hat = max(k_votes, key=k_votes.get) if k_votes else None
    return table, k_hat, k_votes, informative, total


def build_report(evidence):
    hyp = evidence.get("hypothesis") or {}
    ana = evidence.get("analysis") or {}
    counts = evidence.get("counts")
    dry = evidence.get("dry_run", True)
    status = evidence.get("status")

    curve = toy_curve.summary()
    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "question": ("Can the Galactic quasi-polynomial quantum algorithm for integral and "
                     "module lattices crack ECDSA on secp256k1 (i.e. can Bitcoin be cracked)?"),
        "note": "evidence-only report; NOT a CI pass/fail gate",
        "toy_curve": curve,
        "secp256k1_scale": SECP256K1,
        "device": DEVICE,
        "run": {
            "dry_run": dry,
            "job_status": status,
            "backend": evidence.get("backend"),
            "shots": evidence.get("shots"),
            "circuit": evidence.get("circuit"),
            "combo_total_credits": evidence.get("combo_total"),
            "coupling_map_routing": (evidence.get("preflight") or {}).get("routing"),
        },
        "why_lattice_algo_does_not_apply": (
            "The Galactic algorithm solves (approximate) SVP on ideal/module lattices of number "
            "fields. secp256k1's security is the elliptic-curve discrete log problem (ECDLP). No "
            "reduction is known from ECDLP to module-lattice SVP, so a faster lattice solver does "
            "not yield a secp256k1 break. The known quantum threat to secp256k1 is Shor's "
            "discrete-log algorithm — the primitive this toy circuit runs on an order-4 group."
        ),
    }

    toy = {"recovered": False, "k_hat": None, "secret_k": toy_curve.SECRET_K}
    if counts and not dry and status == "Completed":
        normalized = _normalized_counts(evidence, counts, hyp)
        table, k_hat, votes, informative, total = _decode_outcomes(normalized)
        recovered = toy_curve.recover_check(k_hat)
        toy.update({
            "recovered": bool(recovered),
            "k_hat": k_hat,
            "k_hat_verifies_on_curve": bool(recovered),
            "k_votes": votes,
            "informative_shots": informative,
            "informative_shot_fraction": (informative / total) if total else None,
            "total_shots": total,
            "per_outcome": table,
            "generic_test": {
                "verdict": ana.get("verdict"),
                "p_value": ana.get("p_value"),
                "success_rate": ana.get("success_rate"),
                "success_rate_ci95_wilson": ana.get("success_rate_ci95_wilson"),
                "total_variation_distance": ana.get("total_variation_distance"),
                "bit_order_detected": (ana.get("bit_order") or {}).get("detected"),
            },
        })
    report["toy_result"] = toy

    # The real-world verdict never depends on the toy run.
    report["verdict"] = {
        "secp256k1_broken": False,
        "bitcoin_crackable_by_this": False,
        "statement": (
            "secp256k1 is NOT broken. "
            + ("This run recovered the toy 4-element discrete log on real hardware, demonstrating "
               "Shor's mechanism; "
               if toy["recovered"] else
               ("This run did not even recover the 4-element toy key (noise dominates at 7 qubits); "
                if (counts and not dry) else
                "This was a dry run (no job executed); "))
            + f"scaling to secp256k1 needs ~{SECP256K1['logical_qubits_needed']} logical qubits and "
              f"~{SECP256K1['toffoli_gates_needed']:.0e} Toffoli gates, versus {DEVICE['physical_qubits']} "
              f"noisy physical / {DEVICE['logical_qubits']} logical qubits available. The lattice "
              "algorithm in the title does not target ECDLP at all."
        ),
    }
    return report


def _normalized_counts(evidence, counts, hyp):
    """Put measured counts into c[n-1]..c[0] order using the order marker (reuse analysis)."""
    order, _, _ = analysis.detect_bit_order(counts, hyp.get("order_marker"))
    return analysis.normalize_counts(counts, order)


def to_markdown(report):
    v = report["verdict"]
    toy = report["toy_result"]
    run = report["run"]
    lines = []
    lines.append("# Galactic lattice algorithm vs secp256k1 — can Bitcoin be cracked?")
    lines.append("")
    lines.append("> **Evidence-only report. Not a CI pass/fail gate.**")
    lines.append("")
    lines.append(f"**Question:** {report['question']}")
    lines.append("")
    lines.append("## Verdict")
    lines.append("")
    lines.append(f"- **secp256k1 broken:** `{v['secp256k1_broken']}`")
    lines.append(f"- **Bitcoin crackable by this:** `{v['bitcoin_crackable_by_this']}`")
    lines.append("")
    lines.append(v["statement"])
    lines.append("")
    lines.append("## Why the lattice algorithm does not apply")
    lines.append("")
    lines.append(report["why_lattice_algo_does_not_apply"])
    lines.append("")
    lines.append("## What ran on real hardware (toy ECDLP)")
    lines.append("")
    lines.append(f"- Curve: `{report['toy_curve']['curve']}`")
    lines.append(f"- Generator G = `{report['toy_curve']['generator_G']}` (order "
                 f"{report['toy_curve']['generator_order']}), public point Q = "
                 f"`{report['toy_curve']['public_point_Q']}`, secret k = "
                 f"`{report['toy_curve']['secret_k']}`")
    lines.append(f"- Backend: `{run['backend']}`, shots: `{run['shots']}`, dry-run: `{run['dry_run']}`, "
                 f"job status: `{run['job_status']}`")
    routing = run.get("coupling_map_routing") or {}
    if routing.get("routed"):
        lines.append(f"- Coupling-map routing: placed on physical qubits `{routing.get('layout')}`, "
                     f"`{routing.get('swaps_inserted')}` SWAP(s) = `{routing.get('added_two_qubit_gates')}` "
                     f"extra CNOT(s) inserted so every 2-qubit gate lands on a live edge.")
    lines.append("")
    if toy.get("per_outcome"):
        g = toy["generic_test"]
        lines.append(f"- Recovered toy secret k_hat = `{toy['k_hat']}` "
                     f"(verifies k_hat·G == Q: `{toy.get('k_hat_verifies_on_curve')}`); "
                     f"true k = `{toy['secret_k']}`")
        lines.append(f"- Informative shots (odd u): "
                     f"{toy['informative_shots']}/{toy['total_shots']} "
                     f"({(toy['informative_shot_fraction'] or 0) * 100:.1f}%)")
        lines.append(f"- Generic 'not pure noise' test: verdict `{g['verdict']}`, "
                     f"p = `{g['p_value']}`, success rate `{g['success_rate']}`, "
                     f"TVD `{g['total_variation_distance']}`, bit order `{g['bit_order_detected']}`")
        lines.append("")
        lines.append("| u | v | shots | k = v·u⁻¹ mod 4 |")
        lines.append("|---|---|------|------------------|")
        for r in toy["per_outcome"]:
            lines.append(f"| {r['u']} | {r['v']} | {r['count']} | "
                         f"{r['k_from_this_outcome'] if r['k_from_this_outcome'] is not None else '— (u even)'} |")
    else:
        lines.append("- No measured counts in this evidence file (dry run or no completed job), "
                     "so there is nothing to decode. The verdict above still holds.")
    lines.append("")
    lines.append("## Scale gap to the real curve")
    lines.append("")
    s, d = report["secp256k1_scale"], report["device"]
    lines.append(f"| | this toy run | secp256k1 |")
    lines.append("|---|---|---|")
    lines.append(f"| group order | 4 (2 bits) | ~2²⁵⁶ ({s['group_order_bits']} bits) |")
    lines.append(f"| logical qubits | 7 physical | ~{s['logical_qubits_needed']} logical |")
    lines.append(f"| Toffoli gates | ~16 | ~{s['toffoli_gates_needed']:.0e} |")
    lines.append(f"| hardware here | {d['physical_qubits']} noisy physical / {d['logical_qubits']} logical | — |")
    lines.append("")
    lines.append(f"Scale estimate: {s['reference']}.")
    lines.append("")
    lines.append("---")
    lines.append(f"_Generated {report['generated_at_utc']}._")
    return "\n".join(lines) + "\n"


def main():
    ev_path = OUT / "evidence.json"
    OUT.mkdir(parents=True, exist_ok=True)
    if not ev_path.exists():
        report = build_report({"dry_run": True, "hypothesis": {}, "analysis": {}})
        report["warning"] = "no evidence.json found; wrote a report from standing facts only"
    else:
        report = build_report(json.loads(ev_path.read_text()))
    (OUT / "report.json").write_text(json.dumps(report, indent=2, default=str))
    (OUT / "report.md").write_text(to_markdown(report))
    print(f"wrote {OUT/'report.md'} and {OUT/'report.json'}")
    print(f"verdict: secp256k1_broken={report['verdict']['secp256k1_broken']} "
          f"toy_recovered={report['toy_result']['recovered']}")


if __name__ == "__main__":
    main()
