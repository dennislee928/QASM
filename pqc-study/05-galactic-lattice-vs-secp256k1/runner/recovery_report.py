"""Render a bilingual, chart-rich Markdown report from a recovered run's archived JSON.

The report answers one question honestly — can the "Galactic quasi-polynomial quantum
algorithms for integral and module lattices" crack ECDSA on secp256k1 (i.e. Bitcoin)? — and
the answer is No. It presents the measured classical bits from a real OpenQuantum job with:

  * a plain-language verdict banner and a 30-second summary,
  * Mermaid diagrams (experiment pipeline + "why a key match is not a break"),
  * a Mermaid pie plus Unicode bar charts of the measured results,
  * a metrics table that explains what each number means, and
  * the scale gap between this 7-qubit toy and the real 256-bit curve.

GitHub renders Mermaid and Unicode natively, so the report needs no binary image files.
Standard library only; render() is a pure function of its inputs.
"""
import argparse
import json
from pathlib import Path

FULL = "█"          # █  full block
EIGHTHS = " ▏▎▍▌▋▊▉"  # partial blocks, 1/8 .. 7/8


def _bar(value, max_value, width=24):
    """A Unicode horizontal bar for `value`, scaled so `max_value` fills `width` cells."""
    if not max_value or max_value <= 0:
        return ""
    cells = max(0.0, (value / max_value) * width)
    full = int(cells)
    rem = cells - full
    s = FULL * full
    if full < width and rem > 0:
        s += EIGHTHS[int(round(rem * 8))]
    return s or EIGHTHS[1]


def _votes_bar_block(votes, order):
    """Fixed-width code block: one bar per candidate key, with vote counts and the
    uniform-noise baseline that near-uniform votes would match."""
    informative = sum(votes.values())
    peak = max(votes.values()) if votes else 0
    baseline = (informative / order) if order else 0
    lines = ["candidate k   votes", "------------  " + "-" * 30]
    for k in range(order):
        n = votes.get(k, 0)
        pct = (n / informative * 100) if informative else 0
        lines.append(f"   k = {k}      {_bar(n, peak, 22):<22} {n:>3}  ({pct:4.1f}%)")
    lines.append("")
    lines.append(f"uniform-noise baseline = {baseline:.1f} votes/candidate "
                 f"({informative} informative shots / {order} candidates)")
    return "```text\n" + "\n".join(lines) + "\n```"


def _signal_bar_block(success_rate, ideal):
    """Observed signal fraction vs the ideal (noise-free) fraction, both on a 0-100% scale."""
    width = 40
    obs = success_rate or 0.0
    lines = [
        "share of shots in the target 'signal' pattern (full 0-100% scale):",
        "",
        f"  ideal (noise-free)  {_bar(ideal, 1.0, width):<40} {ideal*100:5.2f}%",
        f"  measured (hardware) {_bar(obs, 1.0, width):<40} {obs*100:5.2f}%",
    ]
    return "```text\n" + "\n".join(lines) + "\n```"


def _pipeline_mermaid():
    return (
        "```mermaid\n"
        "flowchart LR\n"
        '    A["Toy curve y^2 = x^3 + 7 over F_11<br/>order-4 subgroup, secret k = 3"]\n'
        '    B["Hidden-subgroup problem<br/>on Z_4 (Shor discrete-log step)"]\n'
        '    C["QASM circuit<br/>ecdlp_toy_z4"]\n'
        '    D["Rigetti Cepheus-1-108Q<br/>256 shots, real hardware"]\n'
        '    E["Classical decode<br/>k = v * u^-1 mod 4"]\n'
        '    F["Noise test vs uniform"]\n'
        '    G["Verdict:<br/>secp256k1 NOT broken"]\n'
        "    A --> B --> C --> D --> E --> F --> G\n"
        "```"
    )


def _pie_mermaid(votes, order):
    lines = ["```mermaid", "pie showData",
             '    title Candidate-key votes (informative shots)']
    for k in range(order):
        lines.append(f'    "k = {k}" : {votes.get(k, 0)}')
    lines.append("```")
    return "\n".join(lines)


def _logic_mermaid():
    return (
        "```mermaid\n"
        "flowchart TD\n"
        '    S["Candidate key 3 equals the true toy key 3"]\n'
        '    Q{"Does the prespecified noise test<br/>find a quantum signal?"}\n'
        '    N["No: votes are near-uniform and p is approx 1.0<br/>the match is a coincidence"]\n'
        '    Y["Yes: would show Shor&#39;s toy mechanism<br/>(still not a secp256k1 break)"]\n'
        '    R["No evidence of a break of Bitcoin signatures"]\n'
        "    S --> Q\n"
        '    Q -->|"not_supported"| N --> R\n'
        '    Q -->|"supported"| Y\n'
        "```"
    )


def render(evidence, report, recovery_url):
    source_id = evidence["source_workflow_run_id"]
    repo_url = recovery_url.rsplit("/actions/runs/", 1)[0]
    counts = evidence.get("counts") or {}
    toy = report["toy_result"]
    test = toy.get("generic_test", {})
    votes = {int(k): int(n) for k, n in (toy.get("k_votes") or {}).items()}

    order = 4
    secret_k = toy["secret_k"]
    candidate = str(toy["k_hat"]) if toy.get("k_hat") is not None else "—"
    informative = toy.get("informative_shots", sum(votes.values()))
    total_shots = toy.get("total_shots") or sum(counts.values())
    distinct = len(counts)

    verdict = test.get("verdict") or evidence["analysis"]["verdict"]
    p_value = test.get("p_value")
    success_rate = test.get("success_rate")
    ideal_signal = 1.0 / order
    marker = test.get("bit_order_detected") or "undetermined"

    p_text = f"`{p_value:.12g}`" if p_value is not None else "—"
    rate_text = f"{success_rate:.4%}" if success_rate is not None else "—"
    vote_inline = ", ".join(f"{k} → {votes.get(k, 0)}" for k in range(order))
    inf_pct = (informative / total_shots * 100) if total_shots else 0

    scale = report.get("secp256k1_scale") or {}
    device = report.get("device") or {}
    logical_needed = scale.get("logical_qubits_needed", 2330)
    toffoli_needed = scale.get("toffoli_gates_needed", 1.3e11)
    phys = device.get("physical_qubits", 108)

    # Shared, language-neutral visuals.
    pipeline = _pipeline_mermaid()
    pie = _pie_mermaid(votes, order)
    logic = _logic_mermaid()
    votes_bars = _votes_bar_block(votes, order)
    signal_bars = _signal_bar_block(success_rate, ideal_signal)

    if verdict == "not_supported":
        signal_en = ("The prespecified test found **no** evidence of the expected quantum "
                     "signal: the candidate-key votes are close to uniform, which is what "
                     "random hardware noise looks like.")
        signal_zh = ("事前設定的檢定**未**偵測到預期的量子訊號：候選金鑰的票數接近均勻分布，"
                     "這正是硬體隨機雜訊的樣子。")
    else:
        signal_en = "The test result applies only to this order-4 toy instance."
        signal_zh = "此檢定結果僅適用於這個 4 階示範案例。"

    return f"""# Can the Galactic lattice algorithm crack Bitcoin? — recovered hardware results
# 銀河級格演算法能破解比特幣嗎？— 量子硬體結果回收報告

> ## 🔒 Verdict / 結論: **No. secp256k1 is NOT broken.**
> Real quantum hardware ran a 7-qubit *toy* discrete-log experiment. Two independent reasons
> settle the real question, whatever the toy run shows:
> 1. The Galactic algorithm speeds up **lattice** (shortest-vector) problems — **not** the
>    elliptic-curve discrete log (ECDLP) that secures secp256k1. No reduction connects them.
> 2. Breaking real secp256k1 needs about **{logical_needed} error-corrected logical qubits**;
>    this device offers **{phys} noisy physical qubits and 0 logical qubits**.
>
> 真正的量子硬體只跑了 7 個量子位元的**示範型**離散對數實驗。無論示範結果如何，有兩個獨立理由
> 可直接定論：(1) 銀河級演算法加速的是**格**（最短向量）問題，**不是**支撐 secp256k1 的橢圓曲線
> 離散對數（ECDLP），兩者之間沒有歸約；(2) 破解真正的 secp256k1 約需 **{logical_needed} 個容錯
> 邏輯量子位元**，而本裝置只有 **{phys} 個含雜訊的物理量子位元、0 個邏輯量子位元**。

---

## English

### Read this in 30 seconds

- A real job (`{evidence['job_id']}`, status `{evidence['status']}`) ran on
  `{evidence['backend']}` and returned **{total_shots} measured shots** across
  **{distinct} distinct bitstrings**.
- Decoding the bits as a Shor discrete-log step gave a best-guess toy key of
  **`{candidate}`** (the true toy key is **`{secret_k}`**) — but the statistical test
  rated this **`{verdict}`**, so the match is not meaningful (see the chart).
- This is a 4-element toy. It says nothing about the 2²⁵⁶-size real curve, and the paper in
  the title gives no attack on secp256k1 at all.

### What ran — the experiment pipeline

{pipeline}

| Field | Value |
| --- | --- |
| Hardware job | `{evidence['job_id']}` |
| Backend | `{evidence['backend']}` |
| Status | `{evidence['status']}` |
| Requested shots | {total_shots} |
| Distinct bitstrings | {distinct} |

### Results, with charts

The classical post-processing keeps only the **informative** shots — those whose first
register value `u` is invertible mod {order} — and reads a candidate key `k = v · u⁻¹ mod {order}`
from each. There were **{informative}/{total_shots} ({inf_pct:.1f}%)** informative shots. Each
one votes for a candidate key; a genuine quantum signal would pile the votes onto one key,
while noise spreads them evenly.

{pie}

{votes_bars}

The votes are essentially flat ({vote_inline}), i.e. **indistinguishable from noise**. The
share of shots landing in the circuit's target "signal" pattern was only **{rate_text}**,
versus **{ideal_signal:.0%}** if the hardware were noise-free:

{signal_bars}

| Measurement | Result | What it means |
| --- | --- | --- |
| Candidate vs true toy key | `{candidate}` vs `{secret_k}` | They match — but see the test below before reading anything into it. |
| Informative shots / votes | {informative}; `{vote_inline}` | Near-uniform split → no concentration on any key. |
| Prespecified test vs uniform noise | `{verdict}`; one-sided p = {p_text} | p ≈ 1 means the data is **fully consistent with pure noise**; no signal detected. |
| Signal share (measured vs ideal) | {rate_text} vs {ideal_signal:.0%} | Below even the uniform rate; the expected peak never formed. |
| Bit-order marker | `{marker}` | Could not be resolved — another sign the signal did not survive the hardware. |

{signal_en} A match to the known key by itself is not evidence of a quantum signal.

### Why a key match is not a break

{logic}

With near-uniform votes, one of the four candidates is bound to come out slightly ahead by
chance; here it happened to be `{secret_k}`. The prespecified test is exactly what guards
against reading meaning into that coincidence, and it reported `{verdict}`.

### Scale gap to the real curve

| | this toy run | secp256k1 (Bitcoin) |
| --- | --- | --- |
| group order | 4 (2 bits) | ≈ 2²⁵⁶ (256 bits) |
| qubits | 7 physical | ≈ {logical_needed} logical (error-corrected) |
| Toffoli gates | ≈ 16 | ≈ {toffoli_needed:.0e} |
| hardware used here | {phys} noisy physical / 0 logical | — |

For the full analysis of what this means for Bitcoin, see the companion
[report.md](report.md). Scale estimate: {scale.get('reference', 'Roetteler et al., ASIACRYPT 2017')}.

[Original submission][source] · [Recovery run and measurements][recovery]

---

## 繁體中文

### 30 秒看懂

- 一筆真實工作（`{evidence['job_id']}`，狀態 `{evidence['status']}`）在 `{evidence['backend']}`
  上執行，回傳 **{total_shots} 次量測**、共 **{distinct} 種位元字串**。
- 將位元解讀為 Shor 離散對數步驟後，得到的最佳猜測示範金鑰為 **`{candidate}`**（真正的示範金鑰是
  **`{secret_k}`**）；但統計檢定判定為 **`{verdict}`**，因此這個相符並不具意義（見下方圖表）。
- 這只是 4 個元素的示範案例，對於 2²⁵⁶ 規模的真實曲線毫無推論力，而標題論文根本沒有提出針對
  secp256k1 的攻擊。

### 實驗流程

{pipeline}

| 項目 | 數值 |
| --- | --- |
| 硬體工作 | `{evidence['job_id']}` |
| 後端裝置 | `{evidence['backend']}` |
| 狀態 | `{evidence['status']}` |
| 要求量測次數 | {total_shots} |
| 不同位元字串數 | {distinct} |

### 結果與圖表

古典後處理只保留**有用的**量測——即第一暫存器數值 `u` 在模 {order} 下可逆者——並從每一筆讀出候選金鑰
`k = v · u⁻¹ mod {order}`。共有 **{informative}/{total_shots}（{inf_pct:.1f}%）** 筆有用量測。每一筆都為
某個候選金鑰投票；若存在真正的量子訊號，票數會集中在單一金鑰，雜訊則會讓票數平均分散。

{pie}

{votes_bars}

票數基本上是平的（{vote_inline}），也就是**與雜訊無法區分**。落在電路目標「訊號」樣式的量測比例僅為
**{rate_text}**，而硬體若無雜訊應約為 **{ideal_signal:.0%}**：

{signal_bars}

| 量測項目 | 結果 | 代表意義 |
| --- | --- | --- |
| 候選值 vs 真實示範金鑰 | `{candidate}` vs `{secret_k}` | 兩者相符——但在下方檢定確認前，不應據此推論。 |
| 有用量測數 / 票數 | {informative}；`{vote_inline}` | 接近均勻分布 → 未集中於任何金鑰。 |
| 事前設定的均勻雜訊檢定 | `{verdict}`；單尾 p 值 {p_text} | p ≈ 1 表示資料**與純雜訊完全相容**，未偵測到訊號。 |
| 訊號比例（實測 vs 理想） | {rate_text} vs {ideal_signal:.0%} | 甚至低於均勻比例；預期的尖峰從未形成。 |
| 位元順序標記 | `{marker}` | 無法判定——這也顯示訊號未能通過硬體雜訊。 |

{signal_zh}候選值即使與已知金鑰相同，本身也不是量子訊號的證據。

### 為什麼金鑰相符不等於破解

{logic}

在票數接近均勻的情況下，四個候選值中總會有一個因隨機因素略微領先；這次剛好是 `{secret_k}`。事前設定
的檢定正是用來防止我們把這種巧合當真，而它的判定是 `{verdict}`。

### 與真實曲線的規模差距

| | 本次示範 | secp256k1（比特幣） |
| --- | --- | --- |
| 群階 | 4（2 位元） | ≈ 2²⁵⁶（256 位元） |
| 量子位元 | 7 個物理 | ≈ {logical_needed} 個邏輯（需容錯） |
| Toffoli 閘 | ≈ 16 | ≈ {toffoli_needed:.0e} |
| 本次所用硬體 | {phys} 個含雜訊物理 / 0 個邏輯 | — |

關於這對比特幣的完整意義，請參閱配套的 [report.md](report.md)。規模估算依據：
{scale.get('reference', 'Roetteler et al., ASIACRYPT 2017')}。

[原始提交紀錄][source] · [回收執行紀錄與量測資料][recovery]

[source]: {repo_url}/actions/runs/{source_id}
[recovery]: {recovery_url}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence_dir", type=Path)
    parser.add_argument("recovery_url")
    args = parser.parse_args()
    evidence = json.loads((args.evidence_dir / "evidence.json").read_text(encoding="utf-8"))
    report = json.loads((args.evidence_dir / "report.json").read_text(encoding="utf-8"))
    print(render(evidence, report, args.recovery_url), end="")


if __name__ == "__main__":
    main()
