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
from collections import deque

CAL_TIMEOUT_S = 30
MAX_ROUTING_QUBITS = 40          # safety bound: these are tiny teaching circuits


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


# ---------------------------------------------------------------------------
# coupling map + SWAP routing
# ---------------------------------------------------------------------------
def _edge_pair(entry):
    """Normalise one coupling-map entry to frozenset({a, b}) of physical indices, or None."""
    a = b = None
    if isinstance(entry, (list, tuple)) and len(entry) == 2:
        a, b = _qubit_index(entry[0]), _qubit_index(entry[1])
    elif isinstance(entry, dict):
        a = _qubit_index(entry.get("control", entry.get("from", entry.get("q0", entry.get("a")))))
        b = _qubit_index(entry.get("target", entry.get("to", entry.get("q1", entry.get("b")))))
    elif isinstance(entry, str):
        nums = re.findall(r"\d+", entry)
        if len(nums) >= 2:
            a, b = int(nums[0]), int(nums[1])
    if a is None or b is None or a == b:
        return None
    return frozenset((a, b))


def coupling_edges(doc):
    """Undirected set of coupling-map edges (frozensets of physical indices). Empty = unknown."""
    device = doc.get("device") if isinstance(doc.get("device"), dict) else {}
    raw = device.get("coupling_map") or device.get("coupling") or device.get("edges") or []
    edges = set()
    for entry in raw if isinstance(raw, list) else []:
        pair = _edge_pair(entry)
        if pair is not None:
            edges.add(pair)
    return edges


def _adjacency(edges, offered):
    """Undirected adjacency over OFFERED physical qubits only (offline qubits are unusable)."""
    offered_set = set(offered)
    adj = {}
    for edge in edges:
        a, b = tuple(edge)
        if a in offered_set and b in offered_set:
            adj.setdefault(a, set()).add(b)
            adj.setdefault(b, set()).add(a)
    return adj


def _bfs_path(adj, src, dst):
    """Shortest path src..dst (inclusive) through the offered graph, or None."""
    if src == dst:
        return [src]
    prev = {src: None}
    q = deque([src])
    while q:
        u = q.popleft()
        for v in sorted(adj.get(u, ())):
            if v not in prev:
                prev[v] = u
                if v == dst:
                    path = [v]
                    while prev[path[-1]] is not None:
                        path.append(prev[path[-1]])
                    return path[::-1]
                q.append(v)
    return None


def _induced_adjacency(adj, nodes):
    """Adjacency of the subgraph induced on `nodes` (edges with both ends inside)."""
    node_set = set(nodes)
    return {u: {v for v in adj.get(u, ()) if v in node_set} for u in node_set}


def _is_connected(adj, nodes):
    nodes = list(nodes)
    if not nodes:
        return False
    seen, stack = {nodes[0]}, [nodes[0]]
    while stack:
        u = stack.pop()
        for v in adj.get(u, ()):
            if v in nodes and v not in seen:
                seen.add(v)
                stack.append(v)
    return len(seen) == len(nodes)


def _contiguous_block_layout(adj, n_qubits, offered):
    """Lowest contiguous block {base..base+n-1} of offered qubits whose induced graph is
    connected. Open Quantum requires the used (virtual) qubits to be contiguous, and maps
    q[i] to physical qubit i, so the circuit must live on a contiguous, connected block.
    Preferring base 0 keeps the declared register tight (q[0..n-1], no gaps)."""
    offered_set = set(offered)
    if not offered_set:
        return None
    for base in range(0, max(offered_set) - n_qubits + 2):
        block = list(range(base, base + n_qubits))
        if all(q in offered_set for q in block) and _is_connected(adj, block):
            return block
    return None


def _initial_layout(adj, n_qubits, avoid=()):
    """A connected set of n offered physical qubits, preferring low indices and good RB.
    Fallback when no contiguous block is connected (used set may then be non-contiguous)."""
    avoid = set(avoid)
    rank = lambda x: (x in avoid, x)  # noqa: E731
    for start in sorted(adj, key=rank):
        collected, seen, frontier = [start], {start}, deque([start])
        while frontier and len(collected) < n_qubits:
            u = frontier.popleft()
            for v in sorted(adj.get(u, ()), key=rank):
                if v not in seen:
                    seen.add(v)
                    collected.append(v)
                    frontier.append(v)
                    if len(collected) >= n_qubits:
                        break
        if len(collected) >= n_qubits:
            return collected[:n_qubits]
    return None


def _fmt_op(gate, param, qs):
    p = f"({param})" if param not in (None, "") else ""
    return f"{gate}{p} " + ",".join(f"q[{x}]" for x in qs) + ";"


def route_circuit(qasm_text, n_qubits, edges, offered, avoid=()):
    """Rewrite the circuit so every 2-qubit gate lands on a real coupling-map edge.

    Places the n logical qubits on a CONTIGUOUS, connected block of offered physical qubits
    (Open Quantum requires the used virtual qubits to be contiguous and maps q[i] to physical
    qubit i), then inserts SWAPs (each 3 CNOTs on coupling edges) — confined to that block, so
    no outside qubit is ever touched — to bring the operands of every 2-qubit gate adjacent.
    The logical computation, and the ideal clbit distribution, are unchanged; only physical
    addressing and gate count differ. Returns (program_text, info) or (None, info) if the chip
    cannot host the circuit.
    """
    import analysis  # local import (analysis never imports preflight): parse the circuit

    info = {"routed": False, "layout": None, "contiguous": None, "swaps_inserted": 0,
            "added_two_qubit_gates": 0, "coupling_edges": len(edges)}
    if n_qubits > MAX_ROUTING_QUBITS:
        info["note"] = f"circuit has {n_qubits} qubits (> {MAX_ROUTING_QUBITS}); refusing to route"
        return None, info
    adj = _adjacency(edges, offered)
    if not adj:
        info["note"] = "coupling map has no edges between offered qubits"
        return None, info
    _, n_cl, ops, measures = analysis.parse_circuit(qasm_text)
    layout = _contiguous_block_layout(adj, n_qubits, offered)
    contiguous = layout is not None
    if layout is None:                      # no contiguous block fits; fall back (may be refused)
        layout = _initial_layout(adj, n_qubits, avoid)
    if layout is None:
        info["note"] = f"no connected set of {n_qubits} offered qubits in the coupling map"
        return None, info
    adj = _induced_adjacency(adj, layout)   # confine all routing (and SWAPs) to the block
    if not _is_connected(adj, layout):
        info["note"] = f"chosen qubit set {layout} is not connected within the coupling map"
        return None, info
    info["layout"] = layout
    info["contiguous"] = contiguous

    pos = {i: layout[i] for i in range(n_qubits)}          # logical -> physical
    content = {layout[i]: i for i in range(n_qubits)}       # physical -> logical (or absent)
    out = []
    swaps = added = 0

    def emit_swap(u, v):
        out.extend([_fmt_op("cx", None, [u, v]),
                    _fmt_op("cx", None, [v, u]),
                    _fmt_op("cx", None, [u, v])])
        cu, cv = content.get(u), content.get(v)
        content[u], content[v] = cv, cu
        if cu is not None:
            pos[cu] = v
        if cv is not None:
            pos[cv] = u

    for gate, param, qs in ops:
        if len(qs) == 1:
            out.append(_fmt_op(gate, param, [pos[qs[0]]]))
            continue
        if len(qs) != 2:
            info["note"] = f"cannot route a {len(qs)}-qubit gate ({gate})"
            return None, info
        a, b = qs
        if pos[b] not in adj.get(pos[a], ()):
            path = _bfs_path(adj, pos[a], pos[b])
            if path is None:
                info["note"] = f"no path between physical {pos[a]} and {pos[b]}"
                return None, info
            for j in range(len(path) - 1, 1, -1):          # walk b's content down to path[1]
                emit_swap(path[j - 1], path[j])
                swaps += 1
                added += 3
        out.append(_fmt_op(gate, param, [pos[a], pos[b]]))

    for q_log, c_bit in measures:
        out.append(f"measure q[{pos[q_log]}] -> c[{c_bit}];")

    width = max(pos.values()) + 1
    header = [
        "// Routed for the live coupling map by preflight.route_circuit:",
        f"// logical->physical initial layout {layout}; {swaps} SWAP(s) = {added} extra CNOT(s) inserted.",
        "// The logical computation and the ideal clbit distribution are unchanged.",
        "OPENQASM 2.0;", 'include "qelib1.inc";', f"qreg q[{width}];", f"creg c[{n_cl}];",
    ]
    kind = "contiguous block" if info["contiguous"] else "non-contiguous set (may be refused)"
    info.update({"routed": True, "swaps_inserted": swaps, "added_two_qubit_gates": added,
                 "note": f"routed onto {kind} {layout}; {swaps} SWAP(s) inserted"})
    return "\n".join(header + out) + "\n", info


def prepare_program(client, backend, qasm_text, n_qubits, http_get_json=None):
    """Return (program_text, report). report goes into evidence and the job summary."""
    doc, why = fetch_calibration(client, backend, http_get_json)
    if doc is None:
        return qasm_text, {"calibration": None, "calibration_note": why,
                           "layout": list(range(n_qubits)), "layout_note": "no calibration: unchanged"}
    cal = summarize_calibration(doc)
    edges = coupling_edges(doc)
    if edges:                                     # route to satisfy the live coupling map
        program, rinfo = route_circuit(qasm_text, n_qubits, edges, cal["offered"],
                                       avoid=cal["unmeasured"])
        report = {"calibration": {k: v for k, v in cal.items() if k != "offered"},
                  "layout": rinfo.get("layout"), "layout_note": rinfo.get("note"),
                  "routing": rinfo}
        return program, report                    # program is None on failure (abort upstream)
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
        routing = report.get("routing") or {}
        if routing.get("coupling_edges"):
            lines.append(f"| coupling map | {routing['coupling_edges']} edges; "
                         f"{routing.get('swaps_inserted', 0)} SWAP(s) = "
                         f"{routing.get('added_two_qubit_gates', 0)} extra CNOT(s) inserted |")
        layout = report.get("layout") or []
        holes = [q for q in (cal.get("offline") or []) if layout and q < max(layout)]
        if holes:
            lines += ["", f"> Warning: the register still declares offline qubit(s) "
                          f"{', '.join(f'${q}' for q in holes)} (unused). If Open Quantum refuses at "
                          f"preparation, nothing is charged; use a narrower circuit until they are back."]
    else:
        lines.append(f"Calibration not checked ({report.get('calibration_note')}); circuit sent unchanged.")
    return "\n".join(lines)
