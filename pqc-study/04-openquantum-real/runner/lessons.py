"""Circuit-specific teaching analysis: what each circuit demonstrates, the pre-registered
test that answers that question, and a plain-language reading of the result (en + zh-TW).

`counts` passed to evaluate() are already in c[n-1]...c[0] order (analysis.py normalises
them with the order marker). The marker is the highest classical bit, i.e. key[0].
chsh has no marker: its mirrored readout (pair k -> c[k], c[7-k]) is order-independent.
Standard library only.
"""
import math
from fractions import Fraction

ALPHA = 0.01
BV_SECRET = "10110"          # keep in sync with circuits/make_circuits.py
GROVER_MARKED = "110"
SHOR_N, SHOR_A, SHOR_BITS = 15, 7, 3
CHSH_SIGNS = (1, 1, 1, -1)   # S = E00 + E01 + E10 - E11
NO_MARKER = {"chsh"}
TSIRELSON = 2 * math.sqrt(2)


LESSONS = {
    "chsh": {
        "title": "CHSH Bell test: correlations no classical system can produce",
        "question": "Is the device's entanglement real, or could a classical model explain the data?",
        "method": (
            "Four Bell pairs, each measured with one CHSH setting in the same shot. "
            "E = P(same) - P(different) per pair; S = E00 + E01 + E10 - E11."
        ),
        "criterion": "H1: S > 2 (local hidden-variable bound). One-sided z-test, alpha = 0.01. Ideal S = 2.83.",
        "why_it_matters": (
            "The plain Bell circuit's 00/11 histogram is also produced by a classical coin copied to two "
            "bits. CHSH measures in rotated bases, where only entanglement can push S above 2."
        ),
        "lecture": "docs/lectures/00-quantum-basics.md",
    },
    "bv_secret": {
        "title": f"Bernstein-Vazirani: learn a {len(BV_SECRET)}-bit secret with one query",
        "question": f"Can one oracle query reveal the whole secret s = {BV_SECRET}?",
        "method": "Oracle f(x) = s.x mod 2 with phase kickback; every input qubit then reads one bit of s.",
        "criterion": (
            f"H1: P(output = s) > 1/{2 ** len(BV_SECRET)} (random). Exact binomial, alpha = 0.01; "
            "and the per-bit majority vote must equal s."
        ),
        "why_it_matters": (
            "Learning s from inner products is the noise-free version of LWE. Without noise it is easy "
            "(here: one quantum query; classically n queries + Gaussian elimination). With noise it is "
            "LPN/LWE, the hard problem under ML-KEM, and attackers only get classical samples, so this "
            "trick does not apply. Compare with the LWE lab in the frontend (set E = 0)."
        ),
        "lecture": "docs/lectures/02-lattice-lwe.md",
    },
    "grover3": {
        "title": "Grover search over 8 items, 2 iterations",
        "question": f"Does amplitude amplification find |{GROVER_MARKED}> far more often than guessing, and how much does noise cost?",
        "method": "Oracle + diffusion, 2 iterations (24 CNOTs). Ideal success 94.5%; random guess 12.5%.",
        "criterion": (
            f"H1: P({GROVER_MARKED}) > 1/8. Exact binomial, alpha = 0.01; and {GROVER_MARKED} must be the most frequent outcome."
        ),
        "why_it_matters": (
            "Grover gives only a square-root speedup: ~(pi/4)sqrt(N) iterations. For a SHA-256 preimage "
            "that is ~2^128 iterations of a full SHA-256 circuit. The gap between ideal and measured "
            "success here shows how fast noise accumulates with depth."
        ),
        "lecture": "docs/lectures/01-shor-grover.md, docs/lectures/04-bitcoin-sha256.md",
    },
    "shor15": {
        "title": "Shor's algorithm: factor 15 with a = 7",
        "question": "Does the quantum order-finding step produce outcomes that factor 15?",
        "method": (
            "Phase estimation of x -> 7x mod 15 on a 3-qubit counting register. Each shot's y goes through "
            "continued fractions -> r; if 7^r = 1 (mod 15), factors = gcd(7^(r/2) +- 1, 15)."
        ),
        "criterion": "H1: share of shots that yield 3 x 5 > 25% (random). Exact binomial, alpha = 0.01. Ideal 50%.",
        "why_it_matters": (
            "This is the step that breaks RSA and ECDSA (secp256k1). Factoring 15 needs 8 qubits and ~24 "
            "CNOTs; RSA-2048 needs thousands of logical qubits. Controlled-U^1 is compiled for the known "
            "start state, a common shortcut that the README discloses."
        ),
        "lecture": "docs/lectures/01-shor-grover.md",
    },
}


def lesson_for(circuit):
    return LESSONS.get(circuit)


def _norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def _strip_marker(counts):
    out = {}
    for k, v in counts.items():
        out[k[1:]] = out.get(k[1:], 0) + v
    return out


def _marker_rate(counts, total):
    return sum(v for k, v in counts.items() if k[0] == "1") / total


def _pct(x):
    return f"{100 * x:.1f}%"


def evaluate(circuit, counts):
    from analysis import binom_sf, wilson_ci  # local import: analysis imports this module

    total = sum(counts.values())
    if not total:
        return {"verdict": "inconclusive", "reason": "no shots"}
    if circuit in NO_MARKER:
        base, data = {}, dict(counts)
    else:
        base = {"marker_one_rate": _marker_rate(counts, total)}
        data = _strip_marker(counts)

    if circuit == "chsh":
        Es, terms = [], []
        for k in range(4):
            # c[j] is s[7 - j]; pair k sits in c[k] and c[7-k] -> s[7-k] and s[k]
            same = sum(v for s, v in data.items() if s[7 - k] == s[k])
            E = (2 * same - total) / total
            Es.append(E)
            terms.append((1 - E * E) / total)
        S = sum(sg * E for sg, E in zip(CHSH_SIGNS, Es))
        se = math.sqrt(sum(terms)) or 1e-12
        z = (S - 2) / se
        p = _norm_sf(z)
        ok = S > 2 and p < ALPHA
        visibility = S / TSIRELSON
        res = {
            **base, "E": Es, "S": S, "S_std_error": se, "z_vs_classical_bound": z, "p_value": p,
            "classical_bound": 2, "quantum_max": TSIRELSON, "visibility_S_over_2sqrt2": visibility,
            "verdict": "violates_classical_bound" if ok else "no_significant_violation",
        }
        res["explanation"] = {
            "en": [
                f"Correlations per setting: E = {', '.join(f'{e:+.3f}' for e in Es)} (ideal +0.707, +0.707, +0.707, -0.707).",
                f"S = {S:.3f} +- {se:.3f}. Classical limit 2, quantum maximum {TSIRELSON:.3f}.",
                (f"S exceeds 2 by {z:.1f} standard errors (p = {p:.2g}): no local classical model of these qubits "
                 "can produce this data, so the device really is creating entanglement."
                 if ok else
                 f"S is not significantly above 2 (z = {z:.1f}, p = {p:.2g}): this run does not demonstrate entanglement; "
                 "noise has washed out the quantum correlations."),
                f"S / 2.83 = {visibility:.2f} is roughly the entangled-state visibility left after gate and readout noise.",
                "Caveat: this is not a loophole-free Bell test (qubits sit on one chip, readout is imperfect); "
                "it rules out classical correlations under the usual fair-sampling assumption.",
            ],
            "zh": [
                f"各設定的相關性 E = {', '.join(f'{e:+.3f}' for e in Es)}（理想 +0.707、+0.707、+0.707、-0.707）。",
                f"S = {S:.3f} ± {se:.3f}。古典上限 2，量子上限 {TSIRELSON:.3f}。",
                (f"S 比 2 高出 {z:.1f} 個標準誤（p = {p:.2g}）：任何古典（局域隱變數）模型都產生不出這組資料，"
                 "代表裝置確實產生了糾纏。"
                 if ok else
                 f"S 沒有顯著高於 2（z = {z:.1f}，p = {p:.2g}）：這次無法證明糾纏，量子相關性被雜訊洗掉了。"),
                f"S / 2.83 = {visibility:.2f}，大約是閘與讀取雜訊之後剩下的糾纏「可見度」。",
                "注意：這不是無漏洞 Bell 測試（量子位元在同一顆晶片、讀取有誤差），"
                "它在常見的 fair-sampling 假設下排除古典相關。",
            ],
        }
        return res

    if circuit == "bv_secret":
        n = len(BV_SECRET)
        k = data.get(BV_SECRET, 0)
        p0 = 1 / (1 << n)
        p = binom_sf(k, total, p0)
        bit_acc = []
        majority = ""
        for pos in range(n):                       # string position 0 = s[n-1]
            ones = sum(v for s, v in data.items() if s[pos] == "1")
            majority += "1" if 2 * ones > total else "0"
            right = ones if BV_SECRET[pos] == "1" else total - ones
            bit_acc.append(right / total)
        ok = p < ALPHA and majority == BV_SECRET
        top = sorted(data.items(), key=lambda kv: -kv[1])[:3]
        res = {
            **base, "secret": BV_SECRET, "exact_rate": k / total, "exact_rate_ci95_wilson": wilson_ci(k, total),
            "random_rate": p0, "p_value": p, "majority_vote_secret": majority,
            "per_bit_accuracy_s4_to_s0": bit_acc, "top_outcomes": top,
            "verdict": "secret_recovered" if ok else "secret_not_recovered",
        }
        res["explanation"] = {
            "en": [
                f"Hidden secret s = {BV_SECRET}. {_pct(k / total)} of shots returned exactly s in a single query "
                f"(random guessing: {_pct(p0)}; p = {p:.2g}).",
                f"Bit-by-bit majority vote over all shots: {majority} "
                + ("= s. The whole secret was learned." if majority == BV_SECRET else "!= s. Noise corrupted at least one bit."),
                "Per-bit accuracy (s4..s0): " + ", ".join(_pct(a) for a in bit_acc)
                + ". Bits whose oracle CNOT touches the ancilla tend to be noisier.",
                "Classically you would need 5 queries (x = 00001, 00010, ...). Each shot here is one query.",
                "LWE link: this is learning s from inner products WITHOUT noise. With noise (LPN/LWE) the problem "
                "becomes hard, and attackers only see classical samples, so no one-query trick exists.",
            ],
            "zh": [
                f"隱藏的秘密 s = {BV_SECRET}。只查詢一次，就有 {_pct(k / total)} 的 shots 完整讀出 s"
                f"（亂猜機率 {_pct(p0)}；p = {p:.2g}）。",
                f"對所有 shots 逐位多數決：{majority}"
                + ("，等於 s：整個秘密都被學到了。" if majority == BV_SECRET else "，不等於 s：雜訊至少破壞了一個位元。"),
                "逐位正確率（s4..s0）：" + "、".join(_pct(a) for a in bit_acc) + "。有 CNOT 接到 ancilla 的位元通常較吵。",
                "古典做法需要 5 次查詢（x = 00001、00010、…），這裡每個 shot 只查一次。",
                "和 LWE 的關係：這是「沒有雜訊」的內積學習問題。加上雜訊就變成 LPN/LWE，"
                "而攻擊者只拿得到古典樣本，沒有這種一次查詢的捷徑。",
            ],
        }
        return res

    if circuit == "grover3":
        k = data.get(GROVER_MARKED, 0)
        p = binom_sf(k, total, 1 / 8)
        rate = k / total
        most = max(data.items(), key=lambda kv: kv[1])[0]
        ok = p < ALPHA and most == GROVER_MARKED
        ideal = 0.9453125
        res = {
            **base, "marked": GROVER_MARKED, "success_rate": rate, "success_rate_ci95_wilson": wilson_ci(k, total),
            "random_rate": 0.125, "ideal_rate_2_iterations": ideal, "p_value": p, "most_frequent": most,
            "amplification_vs_random": rate / 0.125,
            "verdict": "marked_item_found" if ok else "not_found",
        }
        res["explanation"] = {
            "en": [
                f"Marked item |{GROVER_MARKED}> came out in {_pct(rate)} of shots: {rate / 0.125:.1f}x random guessing "
                f"(12.5%), versus {_pct(ideal)} on a perfect device (p = {p:.2g}).",
                ("It is the most frequent outcome, so a single run of this search would most likely return the answer."
                 if most == GROVER_MARKED else
                 f"The most frequent outcome is {most}, not the marked item: noise has overwhelmed the amplification."),
                f"The {_pct(ideal - rate)} gap to the ideal is the cost of 24 noisy CNOTs. Deeper circuits lose more.",
                "Iterations matter: 1 gives 78.1%, 2 gives 94.5%, 3 drops to 33% (rotating past the target). "
                "The optimum is ~(pi/4)sqrt(N), a square-root speedup.",
                "For SHA-256 that means ~2^128 iterations of a full SHA-256 circuit: still infeasible, which is why "
                "Bitcoin mining and hashes are not the quantum weak point (Shor on ECDSA is).",
            ],
            "zh": [
                f"被標記的 |{GROVER_MARKED}> 出現在 {_pct(rate)} 的 shots：是亂猜（12.5%）的 {rate / 0.125:.1f} 倍，"
                f"完美裝置則是 {_pct(ideal)}（p = {p:.2g}）。",
                ("它是出現最多次的結果，所以跑一次這個搜尋，大概率就拿到答案。"
                 if most == GROVER_MARKED else
                 f"出現最多的是 {most} 而不是標記項：雜訊已經蓋過了振幅放大。"),
                f"和理想值差 {_pct(ideal - rate)}，這是 24 個帶雜訊 CNOT 的代價；電路越深損失越大。",
                "迭代次數很關鍵：1 次 78.1%、2 次 94.5%、3 次掉到 33%（轉過頭）。最佳約 (π/4)√N，只有平方根加速。",
                "換成 SHA-256 需要約 2^128 次、每次都是完整 SHA-256 電路，仍不可行；"
                "所以雜湊與挖礦不是量子的弱點（Shor 對 ECDSA 才是）。",
            ],
        }
        return res

    if circuit == "shor15":
        table = []
        good = 0
        even = 0
        for y in range(1 << SHOR_BITS):
            key = format(y, f"0{SHOR_BITS}b")
            cnt = data.get(key, 0)
            if y % 2 == 0:
                even += cnt
            frac = Fraction(y, 1 << SHOR_BITS).limit_denominator(SHOR_N)
            r = frac.denominator
            row = {"y": y, "bits": key, "count": cnt, "phase": f"{y}/{1 << SHOR_BITS}", "r_candidate": r}
            if y == 0:
                row["outcome"] = "no information (phase 0)"
            elif pow(SHOR_A, r, SHOR_N) != 1:
                row["outcome"] = f"7^{r} mod 15 = {pow(SHOR_A, r, SHOR_N)} != 1, retry"
            elif r % 2:
                row["outcome"] = "odd r, retry"
            else:
                h = pow(SHOR_A, r // 2, SHOR_N)
                f1, f2 = math.gcd(h - 1, SHOR_N), math.gcd(h + 1, SHOR_N)
                if 1 < f1 < SHOR_N and 1 < f2 < SHOR_N:
                    row["outcome"] = f"r = {r}: gcd({h}-1,15) = {f1}, gcd({h}+1,15) = {f2} -> 15 = {f1} x {f2}"
                    row["factors"] = sorted([f1, f2])
                    good += cnt
                else:
                    row["outcome"] = "trivial factors, retry"
            table.append(row)
        rate = good / total
        p = binom_sf(good, total, 0.25)
        ok = p < ALPHA
        res = {
            **base, "N": SHOR_N, "a": SHOR_A, "per_outcome": table,
            "factoring_shot_rate": rate, "factoring_shot_rate_ci95_wilson": wilson_ci(good, total),
            "random_rate": 0.25, "ideal_rate": 0.5, "even_y_rate": even / total, "p_value": p,
            "verdict": "factored_15" if ok else "no_quantum_advantage_visible",
        }
        res["explanation"] = {
            "en": [
                f"The counting register should read y = 0, 2, 4, 6 (each 25%) because 7 has order r = 4 mod 15. "
                f"Measured share of even y: {_pct(even / total)} (ideal 100%, noise 50%).",
                f"y = 2 and y = 6 give phase 1/4 and 3/4 -> r = 4 -> 7^2 = 49 = 4 (mod 15) -> gcd(3,15) = 3, gcd(5,15) = 5.",
                f"{_pct(rate)} of shots produced the factors 3 x 5 (ideal 50%, pure noise 25%; p = {p:.2g}). "
                + ("The quantum step is clearly doing the work." if ok else "Not distinguishable from noise in this run."),
                "Only the order finding is quantum; continued fractions and gcd are cheap classical steps.",
                "Scale check: this used 8 qubits. Breaking RSA-2048 or secp256k1 needs thousands of error-corrected "
                "qubits, which is why migrating to ML-KEM / ML-DSA now (before such machines exist) is the plan.",
            ],
            "zh": [
                f"因為 7 在 mod 15 下的階 r = 4，計數暫存器理想上只會讀到 y = 0、2、4、6（各 25%）。"
                f"實測偶數 y 比例：{_pct(even / total)}（理想 100%，純雜訊 50%）。",
                "y = 2 與 y = 6 對應相位 1/4、3/4 → r = 4 → 7² = 49 ≡ 4 (mod 15) → gcd(3,15) = 3、gcd(5,15) = 5。",
                f"{_pct(rate)} 的 shots 得到因數 3 × 5（理想 50%，純雜訊 25%；p = {p:.2g}）。"
                + ("量子步驟確實在發揮作用。" if ok else "這次和雜訊分不出來。"),
                "只有「找階」是量子的；連分數與 gcd 都是便宜的古典步驟。",
                "規模對照：這裡用了 8 個量子位元。要破 RSA-2048 或 secp256k1 需要上千個經過糾錯的邏輯量子位元，"
                "這正是要在那種機器出現前就遷移到 ML-KEM / ML-DSA 的原因。",
            ],
        }
        return res

    return None
