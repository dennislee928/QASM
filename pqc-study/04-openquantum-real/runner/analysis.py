"""真機結果分析：預先登錄的假設 + 由 QASM 精確算出的理想分佈 + 統計檢定。只用標準函式庫。

假設（每個電路相同的形式，寫進 evidence 時即使是 dry-run 也會帶上）：
  H1：QPU 產生「理想輸出態」（理想機率 > 0 的 bitstring）的比例，高於完全去極化
      （輸出均勻隨機）的裝置：P(success) > p0，p0 = |success states| / 2^n。
  H0：P(success) <= p0。
  檢定：單尾精確二項檢定，alpha = 0.01（跑之前就固定，不看資料再調）。
若 p0 = 1（例如 qft 對 |000> 的理想輸出本身就是均勻分佈），此檢定無法區分訊號與雜訊，
verdict = "not_testable"，只報 TVD / fidelity。

bitstring 慣例：c[n-1]...c[0]（Qiskit 慣例）。Open Quantum 輸出格式的位元順序未經官方文件
證實，故 evidence 會標示 success states 是否左右對稱（對稱時 verdict 不受位元順序影響）。
"""
import cmath
import math
import re

ALPHA = 0.01
_TOL = 1e-9


# ---------------------------------------------------------------------------
# 理想分佈：極小 statevector 模擬器（只支援教學電路用到的閘）
# ---------------------------------------------------------------------------
_ANGLE_OK = re.compile(r"^[0-9pi+\-*/. ()]+$")


def _angle(expr):
    if not _ANGLE_OK.match(expr):
        raise ValueError(f"不支援的角度表示式: {expr!r}")
    return float(eval(expr, {"__builtins__": {}}, {"pi": math.pi}))  # 只含數字/pi/運算子


def _qubits(args):
    return [int(m) for m in re.findall(r"q\[(\d+)\]", args)]


def ideal_distribution(qasm_text):
    """回傳 ({bitstring: prob}, n_qubits)。未支援的閘 → ValueError。"""
    n = None
    ops = []
    for raw in qasm_text.splitlines():
        line = raw.split("//")[0].strip().rstrip(";").strip()
        if not line or line.startswith(("OPENQASM", "include", "creg", "measure", "barrier")):
            continue
        m = re.match(r"qreg\s+q\[(\d+)\]", line)
        if m:
            n = int(m.group(1))
            continue
        m = re.match(r"([a-z0-9]+)(?:\(([^)]*)\))?\s+(.*)", line)
        if not m:
            raise ValueError(f"無法解析: {raw!r}")
        ops.append((m.group(1), m.group(2), _qubits(m.group(3))))
    if n is None:
        raise ValueError("缺 qreg q[n]")

    state = [0j] * (1 << n)
    state[0] = 1 + 0j
    s2 = 1 / math.sqrt(2)
    for gate, param, qs in ops:
        if gate in ("h", "x"):
            (t,) = qs
            bit = 1 << t
            for i in range(len(state)):
                if i & bit:
                    continue
                a, b = state[i], state[i | bit]
                if gate == "h":
                    state[i], state[i | bit] = s2 * (a + b), s2 * (a - b)
                else:
                    state[i], state[i | bit] = b, a
        elif gate == "cx":
            c, t = qs
            for i in range(len(state)):
                if (i >> c) & 1 and not (i >> t) & 1:
                    j = i | (1 << t)
                    state[i], state[j] = state[j], state[i]
        elif gate in ("cz", "cu1"):
            a_, b_ = qs
            phase = -1 if gate == "cz" else cmath.exp(1j * _angle(param))
            for i in range(len(state)):
                if (i >> a_) & 1 and (i >> b_) & 1:
                    state[i] *= phase
        else:
            raise ValueError(f"不支援的閘: {gate}")

    dist = {}
    for i, amp in enumerate(state):
        p = abs(amp) ** 2
        if p > _TOL:
            dist[format(i, f"0{n}b")] = p
    return dist, n


def hypothesis_for(circuit, qasm_text):
    """預先登錄的假設（不需要任何量測資料）。"""
    ideal, n = ideal_distribution(qasm_text)
    success = sorted(ideal)
    p0 = len(success) / (1 << n)
    testable = p0 < 1 - _TOL
    h = {
        "circuit": circuit,
        "n_qubits": n,
        "ideal_distribution": {k: round(v, 12) for k, v in sorted(ideal.items())},
        "success_states": success,
        "null_p_uniform_noise": p0,
        "alpha": ALPHA,
        "test": "one-sided exact binomial, H1: P(success) > null_p",
        "testable": testable,
        "bit_order_assumed": "c[n-1]...c[0] (Qiskit)",
        "success_states_bit_order_symmetric": {s[::-1] for s in success} == set(success),
    }
    if testable:
        h["claim"] = (
            f"H1: the QPU returns {success} with probability > {p0:g} "
            f"(what a fully depolarized device would give). H0: <= {p0:g}."
        )
    else:
        h["claim"] = (
            "Not testable with this design: the ideal output is uniform, so it cannot be "
            "distinguished from a fully depolarized device. Only TVD/fidelity are reported."
        )
    if circuit in ("bell", "ghz"):
        h["caveat"] = (
            "Computational-basis counts show classical correlation only; they do not prove "
            "entanglement (that needs measurements in other bases, e.g. CHSH / parity oscillation)."
        )
    return h


# ---------------------------------------------------------------------------
# 量測輸出解析（Open Quantum 的 output JSON 格式未有官方 schema，故防禦式解析）
# ---------------------------------------------------------------------------
_BITS = re.compile(r"^[01]+$")
_COUNT_KEYS = ("counts", "measurement_counts", "histogram", "results", "result", "data", "measurements")


def _norm_key(k, n):
    k = str(k).replace(" ", "")
    if k.lower().startswith("0x"):
        try:
            return format(int(k, 16), f"0{n}b")
        except ValueError:
            return None
    if _BITS.match(k):
        return k.zfill(n) if len(k) <= n else None
    if k.isdigit():                      # 整數索引形式
        v = int(k)
        return format(v, f"0{n}b") if v < (1 << n) else None
    return None


def _as_counts(obj, n):
    if isinstance(obj, dict) and obj and all(
        isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in obj.values()
    ):
        out = {}
        for k, v in obj.items():
            nk = _norm_key(k, n)
            if nk is None:
                return None
            out[nk] = out.get(nk, 0) + v
        return out
    if isinstance(obj, list) and obj:
        out = {}
        for shot in obj:
            if isinstance(shot, str) and _BITS.match(shot) and len(shot) == n:
                key = shot
            elif isinstance(shot, list) and len(shot) == n and all(b in (0, 1) for b in shot):
                key = "".join(str(b) for b in reversed(shot))  # shot[i] = c[i]
            else:
                return None
            out[key] = out.get(key, 0) + 1
        return out
    return None


def extract_counts(output, n, path="$", depth=0):
    """回傳 (counts, json_path) 或 (None, None)。"""
    c = _as_counts(output, n)
    if c is not None:
        return c, path
    if depth > 4:
        return None, None
    if isinstance(output, dict):
        keys = [k for k in _COUNT_KEYS if k in output] + [k for k in output if k not in _COUNT_KEYS]
        for k in keys:
            c, p = extract_counts(output[k], n, f"{path}.{k}", depth + 1)
            if c is not None:
                return c, p
    if isinstance(output, list) and len(output) == 1:
        return extract_counts(output[0], n, f"{path}[0]", depth + 1)
    return None, None


# ---------------------------------------------------------------------------
# 統計
# ---------------------------------------------------------------------------
def binom_sf(k, n, p):
    """P(X >= k), X ~ Binomial(n, p)，log 空間求和避免 underflow。"""
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    lp, lq = math.log(p), math.log1p(-p)
    terms = [
        math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq
        for i in range(k, n + 1)
    ]
    m = max(terms)
    return min(1.0, math.exp(m) * sum(math.exp(t - m) for t in terms))


def wilson_ci(k, n, z=1.959963984540054):
    if n == 0:
        return None
    ph = k / n
    den = 1 + z * z / n
    centre = (ph + z * z / (2 * n)) / den
    half = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return [max(0.0, centre - half), min(1.0, centre + half)]


def analyze(hypothesis, counts):
    """依預先登錄的假設評估實測 counts。"""
    n_bits = hypothesis["n_qubits"]
    ideal = hypothesis["ideal_distribution"]
    total = sum(counts.values())
    if total <= 0:
        return {"verdict": "inconclusive", "reason": "counts 總數為 0"}
    observed = {k: v / total for k, v in sorted(counts.items())}
    keys = set(ideal) | set(observed)
    tvd = 0.5 * sum(abs(ideal.get(k, 0.0) - observed.get(k, 0.0)) for k in keys)
    bc = sum(math.sqrt(ideal.get(k, 0.0) * observed.get(k, 0.0)) for k in keys)
    k_succ = sum(counts.get(s, 0) for s in hypothesis["success_states"])
    res = {
        "shots_counted": total,
        "observed_distribution": observed,
        "success_count": k_succ,
        "success_rate": k_succ / total,
        "success_rate_ci95_wilson": wilson_ci(k_succ, total),
        "total_variation_distance": tvd,
        "hellinger_fidelity": bc * bc,
        "uniform_noise_tvd": 0.5 * sum(
            abs(ideal.get(format(i, f"0{n_bits}b"), 0.0) - 1 / (1 << n_bits)) for i in range(1 << n_bits)
        ),
    }
    if not hypothesis["testable"]:
        res["verdict"] = "not_testable"
        res["reason"] = "ideal output is uniform; see hypothesis.claim"
        return res
    p = binom_sf(k_succ, total, hypothesis["null_p_uniform_noise"])
    res["p_value"] = p
    res["verdict"] = "supported" if p < hypothesis["alpha"] else "not_supported"
    return res
