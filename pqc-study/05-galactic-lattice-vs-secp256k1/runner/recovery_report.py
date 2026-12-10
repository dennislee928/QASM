"""Render a bilingual Markdown report from a recovered run's archived JSON."""
import argparse
import json
from pathlib import Path


def render(evidence, report, recovery_url):
    source_id = evidence["source_workflow_run_id"]
    repo_url = recovery_url.rsplit("/actions/runs/", 1)[0]
    counts = evidence.get("counts") or {}
    toy = report["toy_result"]
    test = toy.get("generic_test", {})
    votes = ", ".join(f"{k} → {n}" for k, n in sorted(toy.get("k_votes", {}).items()))
    verdict = test.get("verdict") or evidence["analysis"]["verdict"]
    p_value = test.get("p_value")
    success_rate = test.get("success_rate")
    p_text = f"`{p_value:.12g}`" if p_value is not None else "—"
    rate_text = f"{success_rate:.4%}" if success_rate is not None else "—"
    marker = test.get("bit_order_detected") or "—"
    candidate = str(toy["k_hat"]) if toy["k_hat"] is not None else "—"
    vote_text = f"`{votes}`" if votes else "—"
    if verdict == "not_supported":
        signal_en = "The prespecified test did not find evidence of the expected signal."
        signal_zh = "事前設定的檢定未偵測到足以支持預期量子訊號的證據。"
    else:
        signal_en = "The result applies to this order-4 toy instance."
        signal_zh = "此結果僅適用於這個 4 階示範案例。"

    return f"""# Recovered quantum hardware results ／ 量子硬體結果回收報告

## English

OpenQuantum reported job `{evidence['job_id']}` as `{evidence['status']}` on
`{evidence['backend']}`. The recovery workflow read the original hardware job
and recorded **{sum(counts.values())} measured shots** across **{len(counts)} distinct bitstrings**.

| Measurement | Result |
| --- | --- |
| Candidate and known toy key | `{candidate}` and `{toy['secret_k']}` |
| Informative shots and votes (candidate → votes) | {toy.get('informative_shots', 0)}; {vote_text} |
| Prespecified test against uniform noise | `{verdict}`; one-sided p-value {p_text}; success rate {rate_text} |
| Bit-order marker | `{marker}` |

{signal_en} A match to the known key by itself is
insufficient to establish the expected quantum signal. The Galactic lattice
paper provides no secp256k1 ECDLP reduction, and the experiment supplies no
evidence of a break of Bitcoin's signatures.

[Original submission][source] · [Recovery run and measurements][recovery]

## 繁體中文

OpenQuantum 顯示工作 `{evidence['job_id']}` 在 `{evidence['backend']}` 上的狀態為
`{evidence['status']}`。回收流程從原有硬體工作讀取結果，取得 **{sum(counts.values())} 次量測**、
共 **{len(counts)} 種位元字串**。

| 量測項目 | 結果 |
| --- | --- |
| 候選值與已知示範金鑰 | `{candidate}` 與 `{toy['secret_k']}` |
| 可用量測數及票數（候選值 → 票數） | {toy.get('informative_shots', 0)} 次；{vote_text} |
| 事前設定的均勻雜訊檢定 | `{verdict}`；單尾 p 值 {p_text}；成功率 {rate_text} |
| 位元順序標記 | `{marker}` |

{signal_zh} 候選值即使與已知金鑰相同，
仍須依檢定結果判斷是否觀察到預期量子訊號。銀河級格演算法論文沒有提出適用於 secp256k1
橢圓曲線離散對數問題的歸約，而這項示範實驗沒有提供比特幣簽章遭破解的證據。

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
