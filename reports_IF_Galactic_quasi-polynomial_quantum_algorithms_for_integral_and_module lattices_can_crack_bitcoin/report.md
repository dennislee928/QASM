# Can the Galactic lattice algorithms crack Bitcoin? ／ 銀河級格演算法能破解比特幣嗎？

## English

**Verdict. The paper does not establish a break of secp256k1 ECDSA or Bitcoin.** It gives quasi-polynomial-time quantum algorithms for specific integral and module lattice problems, including approximate shortest-vector problems and search Module-LWE under stated conditions. It provides no reduction from secp256k1's elliptic-curve discrete logarithm problem (ECDLP) to a lattice problem covered by its results. The authors describe the running-time bounds as asymptotic and say the algorithms are impractical for the ML-KEM and ML-DSA parameter sets. [Anthropic paper, abstract and overview][paper] · [SEC 2, §2.4.1][sec2]

### What the workflow recorded

The follow-up recovered 256 measurements from a separate, completed hardware job. See the [recovered hardware results](recovery-run48448308479-1.md).

| Item | Run 48321725495, attempt 1 |
| --- | --- |
| GitHub Actions | Both the evidence and storage jobs reported success. |
| Hardware submission | The runner submitted `ecdlp_toy_z4` to `rigetti:cepheus-1-108q` with 256 requested shots and `dry_run: false`. |
| Last observed hardware status | `Queued` after about 50 minutes. The runner attempted cancellation. |
| Measurement and result | `counts: null`, `k_hat: null`, and analysis verdict `inconclusive`. The archive contains no measurements from which to judge toy key recovery. |

The generated Markdown incorrectly calls the attempt a dry run. The recorded job submission, the raw evidence, and the run log show that the job was submitted and was still queued at the last observation. The circuit models a Shor-style discrete-log experiment in an order-4 subgroup on a curve over the field with 11 elements. Even a completed toy recovery would test only that small instance. [GitHub Actions run][run] · [Hardware job log][job] · [Archived evidence JSON][evidence] · [Generated report][generated]

### What this means for Bitcoin

Bitcoin uses secp256k1 ECDSA for legacy and SegWit v0 signatures and secp256k1 Schnorr signatures for Taproot. A sufficiently capable fault-tolerant quantum computer running Shor's algorithm could recover a private key from its exposed public key by solving ECDLP, threatening funds whose spending conditions can be satisfied with that key. The impact depends on public-key exposure and the output's spending conditions. This analysis concerns transaction signatures. [Proos and Zalka][shor] · [BIP 340][bip340] · [BIP 341][bip341] · [Bitcoin transaction guide][tx]

The workflow report cites a 2017 resource estimate as a scale comparison. A 2026 whitepaper gives a different Shor circuit design for the 256-bit ECDLP with fewer than 1,200 logical qubits and fewer than 90 million Toffoli gates. These are circuit resource estimates, independent of the Galactic paper and the queued seven-physical-qubit toy job. [Roetteler et al. (2017)][resources2017] · [Babbush et al. (2026), v2][resources2026]

## 繁體中文

**結論：這篇論文未證明能破解 secp256k1 上的 ECDSA，也未證明能破解比特幣。**〈針對整數與模格的銀河級準多項式量子演算法〉針對特定的整數格與模格問題提出準多項式時間的量子演算法，涵蓋近似最短向量問題，以及在特定條件下的模組帶誤差學習搜尋問題（search Module-LWE）。論文沒有提出從 secp256k1 的橢圓曲線離散對數問題（ECDLP）到其演算法所涵蓋格問題的歸約。作者也說明，執行時間界限屬於漸近分析，這些演算法在 ML-KEM 與 ML-DSA 的參數下並不實用。 [Anthropic 論文摘要與概述][paper] · [SEC 2，第 2.4.1 節][sec2]

### 工作流程實際記錄的結果

後續從另一筆已完成的硬體工作取回 256 次量測。詳見[量子硬體結果回收報告](recovery-run48448308479-1.md)。

| 項目 | 第 48321725495 次工作流程，第 1 次嘗試 |
| --- | --- |
| GitHub Actions | 蒐集與保存實驗紀錄的兩個工作皆顯示成功。 |
| 硬體工作提交 | 執行程式將 `ecdlp_toy_z4` 提交至 `rigetti:cepheus-1-108q`，要求量測 256 次，且 `dry_run: false`。 |
| 最後觀察到的硬體狀態 | 等待約 50 分鐘後仍為 `Queued`（排隊中），執行程式隨後嘗試取消。 |
| 量測與結果 | `counts: null`、`k_hat: null`，分析判定為 `inconclusive`（無法判定）。存檔中沒有可用來判斷是否還原示範金鑰的量測結果。 |

自動產生的 Markdown 誤稱這次執行為試跑（dry run）。提交紀錄、原始 JSON 與工作日誌均顯示，工作已送出，最後一次查詢時仍在排隊。這個電路以 11 元有限體上的橢圓曲線為基礎，在只有 4 個元素的子群中模擬 Shor 型離散對數實驗。即使成功還原示範金鑰，驗證的範圍也僅限於這個小型案例。 [GitHub Actions 執行紀錄][run] · [硬體工作日誌][job] · [原始 JSON 存檔][evidence] · [自動產生的報告][generated]

### 對比特幣的意義

比特幣的傳統交易和 SegWit v0 使用 secp256k1 上的 ECDSA 簽章，Taproot 則使用同一條曲線上的 Schnorr 簽章。若未來有能力足夠的容錯量子電腦執行 Shor 演算法，就可能求解 ECDLP，從已公開的公鑰還原私鑰，危及可用該私鑰滿足花費條件的資金。實際影響取決於公鑰是否公開，以及交易輸出的花費條件。這項分析的範圍是交易簽章。 [Proos 與 Zalka][shor] · [BIP 340][bip340] · [BIP 341][bip341] · [比特幣交易指南][tx]

工作流程的報告引用了 2017 年的資源估算來比較規模。2026 年的一份白皮書提出另一種針對 256 位元 ECDLP 的 Shor 電路設計，估計需要少於 1,200 個邏輯量子位元及少於 9,000 萬個 Toffoli 閘。這些數字是電路資源估算，與銀河級格演算法論文及這次仍在排隊的七物理量子位元示範工作各自獨立。 [Roetteler 等人（2017）][resources2017] · [Babbush 等人（2026），第 2 版][resources2026]

[paper]: https://github.com/anthropics/formal-math/blob/487d55985d80f85f6b749248c513ec43eae38336/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf
[sec2]: https://www.secg.org/sec2-v2.pdf
[run]: https://github.com/dennislee928/QASM/actions/runs/48321725495/attempts/1
[job]: https://github.com/dennislee928/QASM/actions/runs/48321725495/job/148365781879
[evidence]: ../pqc-study/05-galactic-lattice-vs-secp256k1/evidence/20261209T150626Z_run48321725495-1/evidence.json
[generated]: ../pqc-study/05-galactic-lattice-vs-secp256k1/evidence/20261209T150626Z_run48321725495-1/report.md
[shor]: https://arxiv.org/abs/quant-ph/0301141
[bip340]: https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki
[bip341]: https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki
[tx]: https://developer.bitcoin.org/devguide/transactions.html
[resources2017]: https://arxiv.org/abs/1706.06752
[resources2026]: https://arxiv.org/abs/2603.28846v2
