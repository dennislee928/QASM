# Ch4 比特幣案例：SHA-256 誠實實驗與量子威脅

> 系列：PQC-study 講義 · 第 4 章 / 共 5 章（總結章）
> 對應程式：`pqc-study/02-bitcoin-sha256-experiment/`（Go：SHA-256 partial preimage 成本牆、Grover 理論分析；Python/Qiskit：toy Shor）
> ⚠️ 本章使用 **fact-check 修正後**的事實與數字。repo 內 `ANALYSIS.md`、`VERDICT.md` 有多處錯誤，請勿直接引用原文（修正清單見 §1.8）。

---

## 學習目標

1. 拆解 Bitcoin 用到的密碼學元件（SHA-256d、RIPEMD-160、ECDSA／Schnorr on secp256k1），並對每個元件指出對應的量子工具（Shor 或 Grover）。
2. 理解 partial preimage 實驗在量測什麼、為什麼結果呈指數成長，以及**為何每點只跑 2 次的 CI 數據雜訊很大**。
3. 正確計算「500 EH/s 暴力窮舉 2²⁵⁶」與「Grover 2¹²⁸」所需時間，並解釋為何**擬合外推不可當年數主結論**。
4. 說明哪些 Bitcoin 輸出會暴露公鑰、什麼是 on-spend 攻擊窗口，以及社群討論中的緩解方向。
5. 用「削弱 ≠ 攻破」與「無公開證據 ≠ 證明為否」兩把尺，寫出一份誠實的結論（VERDICT）。

## 前置知識

- Ch1（Shor vs Grover、物理／邏輯 qubit、P vs BQP）。
- Ch3（PQC 簽章演算法，作為未來替代 ECDSA 的選項）。
- 機率：幾何分布 (geometric distribution) 的期望值與變異數。
- 最小平方法線性擬合。

---

## 1. 概念講解

### 1.1 核心定調（先講結論）

- **沒有任何公開演算法攻破 Bitcoin。**
- Bitcoin 真正的量子威脅是 **Shor 對 secp256k1 上 ECDSA／Schnorr 簽章**的攻擊（威脅「所有權」），**不是 SHA-256**（Grover 只有 √ 加速，威脅的是「挖礦」也只是削弱）。
- 能執行此攻擊的 CRQC 目前**不存在**；公開的資源估計見 §1.5。
- **削弱 ≠ 攻破。**

### 1.2 Bitcoin 的密碼學地圖

| 元件 | 演算法 | 用途 | 量子工具 | 影響 |
|---|---|---|---|---|
| 交易簽章（legacy / SegWit v0） | ECDSA on secp256k1 | 證明擁有私鑰、授權花費 | **Shor** | **可被攻破**（需 CRQC） |
| 交易簽章（Taproot） | Schnorr on secp256k1（[BIP-340](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki)） | 同上 | **Shor** | **可被攻破**（需 CRQC） |
| Proof-of-Work | SHA-256d（兩次 SHA-256） | 挖礦、區塊鏈接 | Grover | 削弱（√） |
| 區塊 header、Merkle tree、txid | SHA-256d | 完整性 | Grover（preimage）／BHT（collision） | 削弱 |
| 地址（P2PKH／P2WPKH） | HASH160 = RIPEMD-160(SHA-256(pubkey)) | 在花費前隱藏公鑰 | Grover | 削弱；且只在公鑰未曝光前有保護作用 |

（[Bitcoin whitepaper](https://bitcoin.org/bitcoin.pdf)、[BIP-341 Taproot](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki)）

### 1.3 SHA-256 partial preimage 實驗：在量測什麼？

**實驗 A**（`sha256_bruteforce.go`）：對 n = 1, 2, …, max-bits，不斷嘗試 `prefix + counter`，直到 SHA-256 輸出前 n 個 bit 都是 0，記錄嘗試次數；每個 n 重複 `--trials` 次取平均，最後對 log₂(平均嘗試次數) vs n 做最小平方擬合。

**理論**：把 SHA-256 當隨機函數，每次嘗試成功機率 p = 2⁻ⁿ，嘗試次數服從**幾何分布**：

$$\mathbb E[T] = \frac1p = 2^n,\qquad \mathrm{Var}[T] = \frac{1-p}{p^2} \approx 4^n,\qquad \sigma \approx 2^n$$

也就是說，**標準差和期望值一樣大**。只取 2 次平均，平均值的標準差 ≈ 2ⁿ/√2 ≈ 0.71 × 期望值——單點數據天生雜訊很大，比值落在 0.1～2 倍之間完全正常。這是判讀下方 CI 表的關鍵。

為什麼這個實驗跟比特幣有關？挖礦就是在找「hash 低於目標值」的 header，概念上是 partial preimage：目標每多 1 個 leading zero bit，期望工作量翻倍。**但完整的 2²⁵⁶ preimage（反推任意 hash 的輸入）和挖礦是不同問題**；實驗只是用小 n 親眼看到「每多 1 bit 成本翻倍」。

### 1.4 CI 實際數據（附 run 連結）

來源：[PQC Part 2 - SHA-256 Experiment run 47619946243](https://github.com/dennislee928/QASM/actions/runs/47619946243)，job「Go SHA-256 Experiments」（2026-12-06 14:50 Asia/Taipei，commit `338047c5`）。**CI 設定：`--max-bits=16 --trials=2`（每點只跑 2 次，雜訊大）。**

| Leading zeros n | 平均嘗試次數（CI 實測） | 理論 2ⁿ | 比率 |
|---|---|---|---|
| 1 | 1.0 | 2 | 0.50 |
| 2 | 4.5 | 4 | 1.13 |
| 3 | 8.0 | 8 | 1.00 |
| 4 | 22.0 | 16 | 1.38 |
| 5 | 13.5 | 32 | 0.42 |
| 6 | 7.5 | 64 | 0.12 |
| 7 | 269.5 | 128 | 2.11 |
| 8 | 351.5 | 256 | 1.37 |
| 9 | 339.0 | 512 | 0.66 |
| 10 | 1,633.5 | 1,024 | 1.60 |
| 11 | 1,210.0 | 2,048 | 0.59 |
| 12 | 2,755.0 | 4,096 | 0.67 |
| 13 | 9,759.5 | 8,192 | 1.19 |
| 14 | 8,881.5 | 16,384 | 0.54 |
| 15 | 32,896.5 | 32,768 | 1.00 |
| 16 | 76,847.0 | 65,536 | 1.17 |

最小平方擬合（CI 輸出）：**log₂(嘗試次數) ≈ 1.0277 × n − 0.5373**。

判讀：
- 個別點忽高忽低（n = 6 只有 0.12 倍、n = 7 有 2.11 倍），正是幾何分布 + 只跑 2 次的結果；**不能**拿單點說「SHA-256 比理論弱／強」。
- 整體斜率 ≈ 1.03 ≈ 1，這是實驗唯一可靠的結論：**每多 1 bit，成本約翻倍**。
- repo `VERDICT.md` 中「實驗結果」表（10 bits ~1,024、15 bits ~32,768、20 bits ~1,048,576）與理論值完全相同，**不是實測數據**，只能視為示意；CI 也沒有跑到 20 bits。

### 1.5 正確的「天文數字」：用理論值，不用擬合外推

**古典暴力窮舉 2²⁵⁶（以全網算力 500 EH/s = 5 × 10²⁰ H/s 計；此算力數字為程式中的假設值）**：

$$\frac{2^{256}}{5\times10^{20}\ \text{H/s}} \approx \frac{1.158\times10^{77}}{5\times10^{20}} \approx 2.32\times10^{56}\ \text{s} \approx 7.3\times10^{48}\ \text{年}$$

約為宇宙年齡（1.38 × 10¹⁰ 年）的 **5.3 × 10³⁸ 倍**。（`VERDICT.md` 寫的「~10⁴⁷ 年、宇宙年齡 10³⁷ 倍」是錯的。）

**Grover（理想量子電腦每秒 10⁹ 次 oracle，程式自稱「極度樂觀」）**：2¹²⁸ / 10⁹ ≈ 3.4 × 10²⁹ s ≈ **1.08 × 10²² 年**（CI 輸出 `1.08e+22`；`VERDICT.md` 寫的 ~10²¹ 年是錯的）。

**為什麼不能用擬合外推當結論？** CI 程式 `ExtrapolateToFullPreimage` 用 slope × 256 + intercept = 1.0277 × 256 − 0.5373 ≈ **262.6**，得出「約 2²⁶³ 次、500 EH/s 需 6.9 × 10⁵⁰ 年」。這比理論值 2²⁵⁶ 多了 2^6.55 ≈ 94 倍，原因只是斜率 1.0277 中的 0.0277 雜訊被乘上 256。**擬合外推只能用來示範「每多 1 bit 成本翻倍」，不可拿來當年數主結論**；年數一律以 2²⁵⁶、2¹²⁸ 的理論值計算。

### 1.6 Grover 能壟斷挖礦嗎？

不能，理由三層：
1. 只有 √ 加速：難度 d bit 的目標，古典期望 2^d 次 hash，Grover 約 (π/4)·2^{d/2} 次 oracle。
2. Oracle 是「量子化的 SHA-256d」，每次呼叫是極深的容錯量子電路，時脈遠慢於 ASIC；而且 Grover 必須**序列**執行，平行化只得 √K（Ch1 練習 4）。
3. 區塊約每 10 分鐘就要產出，Grover 的長序列電路必須在這個時間窗內跑完。`grover_analysis.go` 的結論也是「經濟上不可行，不改變挖礦安全性」。

（程式中「比特幣 PoW 目標約 70+ leading zero bits (2024 年)」未附來源，本講義不引用具體數字。）

### 1.7 真正的威脅：Shor 與「公鑰曝光」

Shor 需要**公鑰**才能算出私鑰。Bitcoin 中公鑰何時可見？
- **P2PK**（早期輸出，常見於 2009–2010 年挖礦獎勵）：公鑰直接寫在輸出裡，長期曝光。
- **地址重用**：一旦從某地址花費過，公鑰就上鏈；剩下的餘額暴露。
- **P2TR（Taproot）**：輸出中直接包含（tweaked）公鑰。
- **P2PKH／P2WPKH（未重用）**：鏈上只有 HASH160(pubkey)；公鑰在**花費時**才出現在交易中。這時存在 **on-spend 攻擊窗口**：交易在 mempool 等待確認的期間，若攻擊者能在幾分鐘內從公鑰算出私鑰，就能搶先廣播一筆轉走資金的交易。Google 2026-03 的論文指出 fast-clock（superconducting 等）CRQC 會讓這種攻擊成為可能（[arXiv:2603.28846](https://arxiv.org/abs/2603.28846)）。

**資源估計（照原文引用，勿加工）**：
- Google Quantum AI（Babbush et al., 2026-03）：256-bit ECDLP 用 < 1,200 邏輯 qubit／< 9,000 萬 Toffoli，或 < 1,450 邏輯 qubit／< 7,000 萬 Toffoli；在 10⁻³ 物理錯誤率、平面連接的 superconducting 架構上，**少於 50 萬物理 qubit**、數分鐘內執行（[arXiv:2603.28846](https://arxiv.org/abs/2603.28846)）。
- Oratomic／Caltech（2026）：neutral-atom 架構最少約 **1 萬** 個原子 qubit；約 **2.6 萬** 物理 qubit 時 P-256 離散對數可能只需數天，整體從**數天到數年**不等（[arXiv:2603.28627](https://arxiv.org/abs/2603.28627)）。
- 現況：superconducting 路線目前約 **1,000–2,000 物理 qubit** 量級（例：IBM Condor 1,121，[Ars Technica](https://arstechnica.com/science/2023/12/ibm-adds-error-correction-to-updated-quantum-computing-roadmap/)），且容錯量子電腦尚未實現。
- **時間表：沒有公開共識。** repo 中「10–15 年是主流看法」無來源，本講義不採用。

**緩解方向（社群討論中，非定案）**：避免地址重用、把資金移到未曝光公鑰的輸出；協定層面有如 [BIP-360（Pay-to-Merkle-Root, P2MR，Status: Draft）](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki) 提議移除 Taproot 的 key-path spend，並討論未來引入 PQ 簽章（如 Ch3 的 ML-DSA、SLH-DSA）。任何協定變更都需要軟分叉與社群共識。

### 1.8 2026-12 事件：修正後的事實

| 主張 | 修正後事實 | 來源 |
|---|---|---|
| 「量子破解演算法導致比特幣暴跌」 | 無任何公開演算法攻破比特幣。BTC 於 12/2 後由約 $59,000 跌至 12/4 晚的 $41,717（約 −30%），可量測的賣壓多為強制平倉：Hyperliquid 至 12/5 12:00 UTC 強平約 $1.9B、借貸協定清算約 $1.07B | [Bitquery](https://bitquery.io/investigations/bitcoin-crash-quantum-warning-liquidations) |
| 「NSA/CISA/白宮要求聯邦機構限期完成遷移」（ANALYSIS.md） | ANALYSIS.md 把 12/2 advisory 說成設了聯邦期限是錯的；**12/2 advisory 對象是 NSS、沒有新期限**。**聯邦期限來自 2026-06 的 EO 14412**，適用 non-NSS 系統（HVA／high impact：2030-12-31 key establishment、2031-12-31 signatures）。同日 NSA/CISA/ONCD 聯合聲明：這些進展「**do not present an immediate and widespread threat**」 | [NSA](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)、[EO 14412](https://www.whitehouse.gov/presidential-actions/2026/06/securing-the-nation-against-advanced-cryptographic-attacks/)、[VentureBeat](https://venturebeat.com/security/nsa-cites-ai-discoveries-in-encryption-warning-as-a-cryptographer-says-the-threat-may-not-require-quantum-computers) |
| 「P=BQP 意味量子電腦可高效解所有 NP 問題」（ANALYSIS.md） | **錯誤定義**。P=BQP 意指古典電腦能有效解量子電腦能解的問題。Shkreli 宣稱 OpenAI 證明 P=BQP，Dan Roberts、Mark Chen 公開否認 | [The Decoder](https://the-decoder.com/openai-denies-martin-shkrelis-unsupported-claim-of-a-pbqp-proof-that-could-threaten-rsa-and-bitcoin-encryption/)、[OfficeChai](https://officechai.com/ai/openais-mark-chen-denies-martin-shkrelis-claims-that-openai-has-proved-pbqp/) |
| Anthropic lattice 論文（11/30） | 針對某些 module-lattice 問題的量子演算法；CIRG 評估套用到 ML-KEM／ML-DSA 時規模 *galactic*，建議繼續遷移；與 Bitcoin（不用格密碼）無直接關係 | [CIRG](https://cirg.org/statements/1/) |
| （ANALYSIS/VERDICT 遺漏）12/5 OpenAI × Anthropic 聯合聲明 | 雙方研究者各自發現部分網路密碼學的弱點；**不影響 NIST PQC 標準**、非立即威脅；與 Anthropic lattice 論文無關；**未公開受影響演算法與方法** | [OpenAI 聲明](https://openai.com/index/joint-statement-recent-advances-cryptography/) |
| 「ECDSA 被破解了嗎？否」（VERDICT.md） | 應寫：**無公開證據；細節未揭露，持續觀察**。NSA advisory 將 P-384／P-521 以外的橢圓曲線列為 CNSA 未核准，但未宣稱任何曲線已被攻破；Valsorda 推測威脅可能不需量子電腦，NSA 未證實 | [VentureBeat](https://venturebeat.com/security/nsa-cites-ai-discoveries-in-encryption-warning-as-a-cryptographer-says-the-threat-may-not-require-quantum-computers)、[hol.org](https://hol.org/blog/nsa-post-quantum-advisory) |
| 「最大量子處理器 1,000–2,000 qubit」 | 只適用 superconducting 路線；neutral-atom 估計見 §1.7 | §1.7 |
| 「10–15 年是主流看法」 | 無來源，刪除；目前**無公開共識** | — |
| 暴力窮舉 ~10⁴⁷ 年／Grover ~10²¹ 年 | **≈ 7.3 × 10⁴⁸ 年**（宇宙年齡 ≈ 5.3 × 10³⁸ 倍）／**≈ 1.08 × 10²² 年** | §1.5 計算 |
| VERDICT「實驗結果」表 | 與理論值相同，非實測；應改用 §1.4 的 CI 數據（附 run 連結）或標「示意」 | §1.4 |

### 1.9 修正後的 VERDICT（建議版本）

| 問題 | 誠實答案 |
|---|---|
| 這個「破解演算法」適合用來破解比特幣嗎？ | **否。目前沒有任何公開演算法攻破比特幣。** |
| SHA-256 被破解了嗎？ | **無公開證據顯示被破解**；Grover 只把 preimage 安全性從 2²⁵⁶ 削弱到約 2¹²⁸，仍不可行。12/2 未公開發現同樣沒有排除，但沒有證據不等於證明為否。 |
| ECDSA／Schnorr（secp256k1）被破解了嗎？ | **無公開證據；細節未揭露，持續觀察。** 理論上 Shor 可攻破，但需要尚不存在的 CRQC。 |
| 比特幣有長期量子風險嗎？ | **有，在簽章（所有權）層**；hash 層只被削弱。 |
| 需要立即恐慌嗎？ | **不需要**（官方評估非立即且廣泛的威脅），但應開始準備 PQ 遷移、避免公鑰曝光。 |

---

## 2. 對應 Lab 與如何跑

### 2.1 Go 實驗

```bash
cd pqc-study/02-bitcoin-sha256-experiment
go test -v ./...                                   # CountLeadingZeroBits、FindPartialPreimage、LeastSquaresFit、ExtrapolateToFullPreimage
go run ./cmd/main.go --max-bits=16 --trials=2      # 與 CI 相同設定
go run ./cmd/main.go --max-bits=20 --trials=10     # 本機建議：更多 trials 降低雜訊（較久）
go run ./cmd/main.go --max-bits=20 --csv=results.csv
go run ./cmd/main.go --grover-only                 # 只看 Grover 理論分析
```

旗標：`--max-bits`（預設 20）、`--trials`（預設 3）、`--csv`、`--grover-only`。CI workflow `.github/workflows/pqc-02-sha256-experiment.yml` 使用 `--max-bits=16 --trials=2` 以免逾時。

### 2.2 Toy Shor（Python）

```bash
cd pqc-study/02-bitcoin-sha256-experiment/toy_shor
pip install -r requirements.txt
python toy_shor.py
```

範圍提醒（詳見 Ch1 §2.1）：週期是用古典方法求的；Qiskit 電路是概念示意，**不是**可實際分解 15 的 Shor 電路；程式也明確印出「這與比特幣的 SHA-256 完全無關」。

### 2.3 判讀程式輸出時要過濾的內容

`PrintQuantumComputerStatus()` 等函式中的以下敘述**沒有來源或已過時**，報告中請改用本章 §1.7 的引用：「2,000–4,000 個邏輯 qubit」、「10–15 年內不太可能（主流看法）」、「NSA/CISA 要求聯邦機構加速遷移」、「IBM Osprey ~1,000 (2022)／Google Sycamore ~70 (2019)」作為現況代表、「ECDSA 目前沒有被攻破」（應改為「無公開證據」）。

---

## 3. 練習題（附解答）

**練習 1（幾何分布雜訊）** n = 10 時，每次 partial preimage 搜尋的嘗試次數標準差約多少？只跑 2 次取平均，平均值的標準差又是多少？CI 中 n = 10 的平均 1,633.5 是否異常？

<details><summary>解答</summary>

p = 2⁻¹⁰，σ = √(1 − p)/p ≈ 1,023.5 ≈ 1,024。2 次平均的標準差 ≈ 1,024/√2 ≈ 724。
1,633.5 − 1,024 ≈ 610 < 1σ（724），完全正常。同理 n = 6 的 7.5（理論 64）也只偏離約 1.2σ（σ/√2 ≈ 45）。結論：要看單點，trials 至少要數十次；要看趨勢，用斜率。
</details>

**練習 2（暴力窮舉年數）** 推導 2²⁵⁶ 次 hash 在 500 EH/s 下需要的年數與宇宙年齡倍數。

<details><summary>解答</summary>

2²⁵⁶ = 2^(256·log₁₀2) = 10^(77.06) ≈ 1.158 × 10⁷⁷。
÷ (5 × 10²⁰ H/s) = 2.316 × 10⁵⁶ s。
÷ (3.156 × 10⁷ s/年) ≈ 7.34 × 10⁴⁸ 年。
÷ 1.38 × 10¹⁰ ≈ 5.3 × 10³⁸ 倍宇宙年齡。
</details>

**練習 3（外推誤差）** 用 CI 擬合結果 slope = 1.0277、intercept = −0.5373，計算外推到 256 bit 的 log₂ 嘗試次數，並說明與理論值差多少倍、原因為何。

<details><summary>解答</summary>

1.0277 × 256 − 0.5373 = 263.09 − 0.54 ≈ 262.55 → 約 2²⁶²·⁶。
相對理論 2²⁵⁶：2^6.55 ≈ 94 倍（CI 印出 6.9 × 10⁵⁰ 年，理論為 7.3 × 10⁴⁸ 年，比值 ≈ 94）。
原因：斜率估計的小誤差（0.0277，來自 trials=2 的雜訊）在外推 256 倍距離時被放大；這就是外推只能示範趨勢、不能當結論的原因。
</details>

**練習 4（擬合斜率的意義）** 若某次 CI 跑出 slope = 0.95，能否宣稱「SHA-256 比理論弱、每多 1 bit 只需 1.93 倍」？

<details><summary>解答</summary>

不能。2^0.95 ≈ 1.93，但在 n ≤ 16、每點 2 次的設定下，斜率本身就有明顯抽樣誤差（本次 1.0277 也偏離 1）。SHA-256 被理想化為隨機函數時，成功機率精確為 2⁻ⁿ，期望值嚴格翻倍。要宣稱偏離理論，需要大量 trials、信賴區間，以及可重現的密碼分析解釋。
</details>

**練習 5（公鑰曝光）** 下列哪些情況下，CRQC 可在「不需等待花費」的情況下攻擊資金？(a) 2010 年的 P2PK 挖礦獎勵；(b) 從未花費過的 P2WPKH 地址；(c) 花費過一次但仍有餘額的 P2PKH 地址；(d) P2TR 輸出。

<details><summary>解答</summary>

(a) 是：公鑰直接在輸出中。
(b) 否：鏈上只有 HASH160；但在花費時會進入 on-spend 攻擊窗口。
(c) 是：先前花費已揭露公鑰。
(d) 是：Taproot 輸出包含（tweaked）公鑰；這也是 BIP-360（P2MR）提案想處理的面向之一。
</details>

**練習 6（改寫結論）** 將下列句子改寫成符合事實與證據強度的版本：「SHA-256 和 ECDSA 都沒被破解，量子威脅至少還要 10–15 年，NSA 已要求聯邦機構限期遷移。」

<details><summary>解答</summary>

參考改寫：「沒有公開證據顯示 SHA-256 被破解，Grover 只能將其 preimage 安全性削弱到約 128-bit。ECDSA 目前沒有公開證據顯示已被破解，但 2026-12 有 AI 公司揭露未公開細節的密碼學弱點，需持續觀察。能以 Shor 攻破 secp256k1 的量子電腦尚不存在，各硬體路線的資源估計差異很大（例如 Google 估 ≤ 50 萬物理 qubit、neutral-atom 估約 1–2.6 萬物理 qubit），時間表沒有公開共識。NSA 2026-12-02 的 advisory 針對 National Security Systems、未訂新期限（non-NSS 聯邦系統另有 EO 14412 期限：2030／2031），同日 NSA/CISA/ONCD 表示這些進展不構成立即且廣泛的威脅。」
</details>

---

## 4. 延伸閱讀

- S. Nakamoto, "Bitcoin: A Peer-to-Peer Electronic Cash System"：https://bitcoin.org/bitcoin.pdf
- BIP-340（Schnorr）：https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki ・ BIP-341（Taproot）：https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki
- BIP-360（P2MR，Draft）：https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki
- Babbush et al., "Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities"（2026-03）：https://arxiv.org/abs/2603.28846
- "Shor's algorithm is possible with as few as 10,000 reconfigurable atomic qubits"（2026）：https://arxiv.org/abs/2603.28627
- Bitquery 鏈上調查（2026-12 暴跌與清算）：https://bitquery.io/investigations/bitcoin-crash-quantum-warning-liquidations
- OpenAI × Anthropic 聯合聲明：https://openai.com/index/joint-statement-recent-advances-cryptography/
- NSA 2026-12-02 新聞稿：https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/
- CIRG 初步評估：https://cirg.org/statements/1/
- 本 lab：https://github.com/dennislee928/QASM/tree/cursor/pqc-study-lab-893e/pqc-study/02-bitcoin-sha256-experiment
- CI run：https://github.com/dennislee928/QASM/actions/runs/47619946243

---

← 上一章 [Ch3 三種 NIST 標準演算法](./03-nist-pqc-standards.md) ・ 回到 [總綱 index](./index.md)
