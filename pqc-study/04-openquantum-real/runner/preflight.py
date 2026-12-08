"""Free pre-flight checks before anything is uploaded or charged.

1. Live calibration: which physical qubits the backend offers today.
   Open Quantum addresses circuit qubit q[i] as physical qubit $i and refuses the
   job at preparation ("Qubit $8 is not offered by the current calibration") when
   one of them is offline. Here we read the same calibration snapshot first and
   move the circuit onto offered qubits, so that refusal does not happen.
2. Plain-language explanations for preparation errors.
3. A Markdown report in the GitHub job summary (quote, suggested cap, layout,
   errors), so the numbers needed for the next run are on the run page.
"""
import os
import re

CAL_TIMEOUT_S = 30


# ---------------------------------------------------------------------------
# calibration
# ---------------------------------------------------------------------------
def _qubit_index(ref):
    m = re.fullmatch(r"\$?(\d+)", str(ref).strip())
    return int(m.group(1)) if m else None


def _http_get_json(url):
    import requests                                   # SDK dependency (hash-locked)

    r = requests.get(url, timeout=CAL_TIMEOUT_S)
    r.raise_for_status()
    return r.json()


def fetch_calibration(client, backend, http_get_json=None):
    """Return (document, None) or (None, reason). Never raises: no calibration = no remap."""
    get = getattr(client, "get_backend_class", None)
    if get is None:
        return None, "client has no get_backend_class"
    try:
        details = get(backend)
    except Exception as e:                            # noqa: BLE001 - report, do not crash
        return None, f"get_backend_class failed: {type(e).__name__}"
    url = details.get("calibration_data_url") if isinstance(details, dict) else None
    if not url:
        return None, "backend publishes no calibration snapshot"
    try:
        doc = (http_get_json or _http_get_json)(url)
    except Exception as e:                            # noqa: BLE001
        return None, f"calibration download failed: {type(e).__name__}"
    return (doc, None) if isinstance(doc, dict) else (None, "calibration is not a JSON object")


def summarize_calibration(doc):
    """Offered qubits plus the quality facts that matter for choosing a layout."""
    device = doc.get("device") if isinstance(doc.get("device"), dict) else {}
    roster = device.get("enabled_qubits")
    if not isinstance(roster, list):
        roster = list((doc.get("qubits") or {}).keys())
    offered = sorted({i for i in (_qubit_index(r) for r in roster) if i is not None})
    n_chip = device.get("num_qubits") if isinstance(device.get("num_qubits"), int) else None
    unmeasured = []
    for ref, q in (doc.get("qubits") or {}).items():
        for b in (q.get("benchmarks") or []) if isinstance(q, dict) else []:
            if isinstance(b, dict) and (b.get("fidelity") or {}).get("status") == "unmeasured":
                unmeasured.append(_qubit_index(ref))
                break
    offline = sorted(set(range(n_chip)) - set(offered)) if n_chip else []
    return {
        "captured_at": (doc.get("snapshot") or {}).get("captured_at"),
        "num_qubits": n_chip,
        "offered_count": len(offered),
        "offline": offline,
        "unmeasured": sorted(i for i in unmeasured if i is not None),
        "offered": offered,
    }


# ---------------------------------------------------------------------------
# layout
# ---------------------------------------------------------------------------
def plan_layout(n_qubits, offered, avoid=()):
    """Map circuit qubits 0..n-1 onto offered physical indices.

    Identity when 0..n-1 are all offered (the common case: nothing changes).
    Otherwise the lowest offered indices, preferring qubits not in `avoid`
    (e.g. RB unmeasured), which keeps the declared register as small as possible.
    Returns (mapping list, reason) or (None, reason) if the chip cannot hold it.
    """
    offered_set = set(offered)
    if all(i in offered_set for i in range(n_qubits)):
        return list(range(n_qubits)), "all of q[0..n-1] are offered: unchanged"
    good = [i for i in sorted(offered_set) if i not in set(avoid)]
    pool = good if len(good) >= n_qubits else sorted(offered_set)
    if len(pool) < n_qubits:
        return None, f"only {len(pool)} qubits offered, circuit needs {n_qubits}"
    mapping = pool[:n_qubits]
    moved = [f"q[{i}]->q[{p}]" for i, p in enumerate(mapping) if i != p]
    return mapping, "moved off offline qubits: " + ", ".join(moved)


def relabel(qasm_text, mapping):
    """Rewrite q[i] -> q[mapping[i]] and grow `qreg q[..]` to cover the largest index."""
    width = max(mapping) + 1
    out = []
    for line in qasm_text.splitlines():
        code, sep, comment = line.partition("//")
        if re.match(r"\s*qreg\s+q\[\d+\]", code):
            code = re.sub(r"qreg\s+q\[\d+\]", f"qreg q[{width}]", code)
        else:
            code = re.sub(r"\bq\[(\d+)\]", lambda m: f"q[{mapping[int(m.group(1))]}]", code)
        out.append(code + sep + comment)
    return "\n".join(out) + ("\n" if qasm_text.endswith("\n") else "")


def prepare_program(client, backend, qasm_text, n_qubits, http_get_json=None):
    """Return (program_text, report). report goes into evidence and the job summary."""
    doc, why = fetch_calibration(client, backend, http_get_json)
    if doc is None:
        return qasm_text, {"calibration": None, "calibration_note": why,
                           "layout": list(range(n_qubits)), "layout_note": "no calibration: unchanged"}
    cal = summarize_calibration(doc)
    mapping, note = plan_layout(n_qubits, cal["offered"], avoid=cal["unmeasured"])
    report = {"calibration": {k: v for k, v in cal.items() if k != "offered"},
              "layout": mapping, "layout_note": note}
    if mapping is None:
        return None, report
    if mapping == list(range(n_qubits)):
        return qasm_text, report
    return relabel(qasm_text, mapping), report


# ---------------------------------------------------------------------------
# plain-language errors
# ---------------------------------------------------------------------------
def explain_preparation_failure(message):
    msg = str(message or "")
    m = re.search(r"Qubit \$(\d+) is not offered", msg)
    if m:
        return (
            f"{msg} -> '${m.group(1)}' is PHYSICAL QUBIT {m.group(1)} (OpenQASM 3 notation), not a price. "
            f"Open Quantum addresses circuit qubit q[i] as physical qubit $i, and qubit {m.group(1)} is "
            f"offline in today's calibration. Nothing was charged: preparation is free and no job was created. "
            f"The pre-flight moves circuits off offline qubits, but every q[i] below the largest one is still "
            f"declared in the register; if Open Quantum checks declared qubits too, a circuit this wide cannot "
            f"run until the qubit is back. Pick a narrower circuit or retry after the next calibration."
        )
    return msg


def cap_hint(cap):
    """Explain a cap that cannot work because quotes are whole credits."""
    return (
        f"cap_credits = {cap:g} is below 1. The cap is in CREDITS and quotes are whole credits "
        f"(minimum 1; bell at 256 shots quoted 1 credit). {cap:g} looks like a USD amount: the "
        f"Public price estimate for 256 shots on Cepheus is $0.18 task fee + 256 x $0.000255 = $0.245. "
        f"Set cap_credits to 2 (or run a dry-run first: its summary prints the exact quote)."
    )


# ---------------------------------------------------------------------------
# GitHub job summary
# ---------------------------------------------------------------------------
def write_summary(markdown):
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if not path:
        return
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(markdown.rstrip() + "\n\n")
    except OSError:
        pass


def preflight_markdown(circuit, backend, shots, report):
    cal = report.get("calibration")
    lines = [f"### Pre-flight: `{circuit}` on `{backend}`, {shots} shots", ""]
    if cal:
        lines += [
            "| check | value |", "|---|---|",
            f"| calibration captured | `{cal.get('captured_at')}` |",
            f"| qubits offered | {cal.get('offered_count')} / {cal.get('num_qubits')} |",
            f"| offline today | {', '.join(f'${q}' for q in cal.get('offline') or []) or 'none'} |",
            f"| RB unmeasured (avoided) | {', '.join(f'${q}' for q in cal.get('unmeasured') or []) or 'none'} |",
            f"| layout | {report.get('layout_note')} |",
        ]
        layout = report.get("layout") or []
        holes = [q for q in (cal.get("offline") or []) if layout and q < max(layout)]
        if holes:
            lines += ["", f"> Warning: the register still declares offline qubit(s) "
                          f"{', '.join(f'${q}' for q in holes)} (unused). If Open Quantum refuses at "
                          f"preparation, nothing is charged; use a narrower circuit until they are back."]
    else:
        lines.append(f"Calibration not checked ({report.get('calibration_note')}); circuit sent unchanged.")
    return "\n".join(lines)
