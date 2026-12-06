# Ch1 Shor 與 Grover：量子電腦到底威脅什麼？

> 系列：PQC-study 講義 · 第 1 章 / 共 5 章
> 對應程式：`pqc-study/02-bitcoin-sha256-experiment/toy_shor/toy_shor.py`（Shor 的古典模擬 + 概念電路）、`grover_analysis.go`（Grover 理論計算）、`lab0/circuits/grover.qasm`、`lab0/circuits/qft.qasm`
> 本章是「威脅模型」章：先把攻擊者手上的兩把量子工具講清楚，Ch2–Ch4 才知道在防什麼。

---

## 學習目標

1. 說明 Shor 演算法如何把「因數分解 / 離散對數」化約成「找週期」，以及 QFT 在其中的角色。
2. 說明為什麼 Shor 會威脅 **非對稱 (public-key) 密碼**：RSA、Diffie-Hellman、ECDH、ECDSA / Schnorr（含 Bitcoin 的 secp256k1）。
3. 說明 Grover 演算法只提供**平方根 (√) 加速**，對 **對稱密碼與 hash**（AES、SHA-256）的影響是「安全位元數減半」。
4. 用數字說明「**削弱 ≠ 攻破**」：SHA-256 在 Grover 下仍約 128-bit；AES-256 仍約 128-bit。
5. 區分「物理 qubit」與「邏輯 qubit」，並能正確引用 2026 年的公開資源估計（附來源），不誇大也不低估。
6. 正確解釋 P、BQP、NP 的關係，識破「P=BQP 代表量子電腦能解 NP」這類錯誤說法。

## 前置知識

- Ch0：疊加、相位、QFT、2-qubit Grover。
- 模運算：a mod N、gcd（輾轉相除法）。
- 公鑰密碼的基本概念：RSA 依賴「因數分解難」、ECC 依賴「橢圓曲線離散對數 (ECDLP) 難」。
- 大 O 記號。

---

## 1. 概念講解

### 1.1 先畫地圖：兩把工具、兩類目標

| | **Shor (1994)** | **Grover (1996)** |
|---|---|---|
| 解的問題 | 有「隱藏週期 / 群結構」的問題：因數分解、離散對數（含 ECDLP） | 無結構搜尋：找 x 使 f(x) = 1 |
| 加速幅度 | 指數級 → 多項式（古典最佳已知為次指數或 √群大小） | 2ⁿ → 約 2^{n/2}（平方根），且已證明這是上限 |
| 受威脅對象 | RSA、DH、ECDH、ECDSA、EdDSA、Schnorr | AES、SHA-2/SHA-3 的 preimage、PoW 挖礦 |
| 結論 | **攻破**（需要大型容錯量子電腦） | **削弱**（把位元安全性減半），可用加長金鑰／輸出抵銷 |

這張表就是整個 PQC 專案的出發點：**真正要換掉的是 public-key 演算法**；對稱與 hash 主要是「把參數拉大」（例如用 AES-256、SHA-384）。

### 1.2 Shor：把因數分解變成「找週期」

**古典部分（化約）**：要分解 N（例如 15）：

1. 隨機選 a，若 gcd(a, N) ≠ 1，直接得到因數（運氣好）。
2. 否則，找 **週期 (order)** r：最小的 r > 0 使 a^r ≡ 1 (mod N)。
3. 若 r 是偶數且 a^{r/2} ≢ −1 (mod N)，則 gcd(a^{r/2} − 1, N) 與 gcd(a^{r/2} + 1, N) 就是非平凡因數。

為什麼？因為 a^r − 1 = (a^{r/2} − 1)(a^{r/2} + 1) ≡ 0 (mod N)，N 整除這個乘積，卻不整除任一因子（條件保證），所以 N 的質因數必然分散在兩邊。

**量子部分（找週期）**：步驟 2 是古典上的難點（對大 N 沒有已知的有效古典演算法）。Shor 的做法：

1. 用一個 register 做均勻疊加 Σₓ |x⟩（Ch0 的 H⊗n）。
2. 以 controlled modular exponentiation 算出 Σₓ |x⟩|aˣ mod N⟩。因為 aˣ mod N 以 r 為週期，第一個 register 的振幅也帶有週期 r 的結構。
3. 對第一個 register 做 **inverse QFT**：週期 r 被轉成在 2ⁿ/r 整數倍附近的機率尖峰（Ch0 §1.6）。
4. 測量得到 y ≈ k·2ⁿ/r，再用 continued fractions 從 y/2ⁿ 還原出 r。

整個演算法的電路規模對 log N 是多項式的。**瓶頸是 modular exponentiation 的電路深度與容錯所需的物理 qubit 數**，而不是 QFT 本身。

**手算例子（N = 15, a = 7）**：7¹ ≡ 7、7² = 49 ≡ 4、7³ ≡ 28 ≡ 13、7⁴ ≡ 91 ≡ 1 (mod 15)，所以 r = 4。a^{r/2} = 7² ≡ 4，gcd(3, 15) = 3、gcd(5, 15) = 5 → 15 = 3 × 5。

### 1.3 Shor 怎麼攻 ECC（ECDSA / Schnorr）

ECC 的公鑰是 Q = d·G（G 是曲線上的生成點，d 是私鑰）。「已知 Q、G 求 d」是 ECDLP。Shor 的離散對數版本考慮函數 f(x, y) = x·G + y·Q，它在 (x, y) 平面上有一個由 d 決定的週期結構，用 2 維的 QFT 抽出週期就能解出 d。

- 古典最佳已知攻擊（Pollard's rho）大約需要 √n 次群運算；secp256k1 的群大小 n ≈ 2²⁵⁶，因此古典安全性約 **128-bit**（不是 256-bit——repo 的 `ExtrapolateToFullPreimage` 註解也提到「ECDLP 有效安全性約 128 bits」，但程式仍用 256 做外推，請以 128 為準）。
- Shor 把它降到多項式時間，因此 **ECDSA 與 Schnorr（BIP-340）在大型容錯量子電腦面前會被攻破**：從公開的 Q 推出私鑰 d，就能偽造簽章。
- 這就是為什麼 Ch4 會說：**Bitcoin 真正的量子威脅在簽章（所有權），不在 SHA-256（挖礦）。**

### 1.4 Grover：只有 √，而且已被證明不能更好

Grover 在 N 個候選中找 M 個解，需要約 (π/4)√(N/M) 次 oracle 呼叫（Ch0 §1.7 的幾何旋轉）。對 n-bit 的 preimage 搜尋，N = 2ⁿ → 約 2^{n/2}。

關鍵事實：

1. **最佳性**：Zalka（arXiv 1997，期刊 1999）證明在 oracle 模型下 Grover 已是最佳，任何量子演算法對無結構搜尋都無法超過 √ 加速。
2. **難以平行化**：把搜尋空間切給 K 台量子電腦，每台仍要 √(N/K) 次 → 總加速只有 √K，而古典暴力搜尋的平行化是線性的。
3. **必須是序列的長電路**：2¹²⁸ 次 oracle 呼叫需要依序執行，每次 oracle 本身就是一整個量子化的 SHA-256 電路。NIST PQC FAQ 綜合這些因素認為 Grover 對攻擊 AES「little or no advantage」，並寫道「AES 128 will remain secure for decades to come」；但高安全要求的場景（如 NSA CNSA 2.0，見 Ch3）仍直接要求 AES-256 以保留餘裕。

**對照：**

| 目標 | 古典成本 | Grover 後 | 判斷 |
|---|---|---|---|
| SHA-256 preimage | 2²⁵⁶ | ≈ 2¹²⁸ | 削弱，仍不可行 |
| AES-256 金鑰搜尋 | 2²⁵⁶ | ≈ 2¹²⁸ | 削弱，仍不可行 |
| AES-128 金鑰搜尋 | 2¹²⁸ | ≈ 2⁶⁴（理論 oracle 次數） | 高安全場景改用 AES-256 |
| RIPEMD-160 preimage | 2¹⁶⁰ | ≈ 2⁸⁰ | 削弱 |
| secp256k1 ECDLP | ≈ 2¹²⁸（Pollard rho） | **多項式（Shor）** | **攻破**（需 CRQC） |

> CRQC = cryptographically relevant quantum computer，能執行 Shor 攻擊實際參數的量子電腦。

`grover_analysis.go` 在 CI 印出（[run 47619946243](https://github.com/dennislee928/QASM/actions/runs/47619946243)）：`2^128 ≈ 3.40e+38`，假設理想量子電腦每秒 10⁹ 次 oracle query（程式註明「極度樂觀」），所需時間 `≈ 1.08e+22 年`。這個數字與手算一致（練習 3）。

### 1.5 「削弱 ≠ 攻破」：為什麼這句話重要

- **削弱 (weaken)**：攻擊成本下降，但仍在物理不可行的範圍；防禦方可以調大參數抵銷（hash 輸出加長、金鑰加長）。
- **攻破 (break)**：存在可行的演算法在合理資源下恢復金鑰或偽造簽章。

2026-12 的各種新聞都要用這把尺量。例如 Anthropic 2026-11-30 發表的 lattice 論文提出了對某些 module-lattice 問題的 quantum quasi-polynomial 演算法；21 人的 Cryptography Incident Review Group (CIRG) 評估：套用到 ML-KEM / ML-DSA 時，所需計算「vastly more than the best previously known attacks」、規模是 *galactic*，並建議**繼續**遷移到 PQC（[CIRG 初步評估](https://cirg.org/statements/1/)）。這是理論上的漸近 (asymptotic) 結果，**不是攻破**。Ch2、Ch3 會再回來看它對格密碼的意義。

### 1.6 物理 qubit vs 邏輯 qubit：如何正確引用資源估計

量子硬體有雜訊，必須用 quantum error correction (QEC) 把許多「物理 qubit」編碼成一個可靠的「邏輯 qubit」。因此「需要幾個 qubit」一定要問清楚是哪一種、在什麼硬體假設下。

2026 年可公開查證的數字（**請以原文為準，不要再加工**）：

| 項目 | 數字 | 來源 |
|---|---|---|
| 現有最大的 superconducting 處理器量級 | 約 1,000–2,000 物理 qubit（例：IBM Condor 1,121 qubit，2023-12） | [Ars Technica 2023-12-04](https://arstechnica.com/science/2023/12/ibm-adds-error-correction-to-updated-quantum-computing-roadmap/) |
| Google Quantum AI（Babbush et al.）2026-03：破解 256-bit ECDLP | < 1,200 邏輯 qubit 且 < 9,000 萬 Toffoli，或 < 1,450 邏輯 qubit 且 < 7,000 萬 Toffoli；在 10⁻³ 物理錯誤率、平面連接的 superconducting 架構上「少於 50 萬物理 qubit」、可在數分鐘內執行 | [arXiv:2603.28846](https://arxiv.org/abs/2603.28846) |
| Oratomic／Caltech 2026：neutral-atom 架構 | 最少約 10,000 個可重組原子 qubit 即可在密碼學相關規模執行 Shor；約 26,000 物理 qubit 時 P-256 離散對數可能「只需數天」，RSA-2048 再慢 1–2 個數量級 | [arXiv:2603.28627](https://arxiv.org/abs/2603.28627) |

閱讀這些數字的正確姿勢：

- 這些是**資源估計 (resource estimates)**，不是「已經造出來的機器」。目前沒有公開的 CRQC。
- 不同硬體路線差很多：superconducting 是「fast-clock」（快但要更多 qubit），neutral-atom 是「slow-clock」（qubit 少但慢，天到年）。Google 論文特別指出 fast-clock CRQC 可能讓「在 mempool 中、花費當下 (on-spend)」攻擊交易成為可能。
- **「還有幾年」沒有公開共識**。repo 內 `grover_analysis.go` 印出的「10–15 年內不太可能出現（密碼學社群主流看法）」**沒有來源，本講義不採用**。

### 1.7 P、BQP、NP：一個常被說錯的關係

- **P**：古典電腦可在多項式時間解的決策問題。
- **BQP**：量子電腦可在多項式時間、以有界錯誤率解的決策問題。已知 P ⊆ BQP。
- **NP**：答案可在多項式時間被驗證的問題。

**P = BQP 的正確意思**：「量子電腦能有效解的問題，古典電腦也都能有效解」——也就是量子電腦**沒有**本質上的多項式優勢。它**不是**「量子電腦能高效解 NP」。（repo `ANALYSIS.md` 第 2 節把它寫成「量子電腦可高效解決所有 NP 問題」是錯的，本講義已修正。）

為什麼這件事和密碼有關？因數分解與離散對數都在 BQP 內（Shor），若 P = BQP，就代表存在**古典**多項式演算法能解它們，RSA 與 ECC 會在古典電腦上被攻破。2026-12-04 Martin Shkreli 在 X 宣稱 OpenAI 證明了 P=BQP，OpenAI 的 Dan Roberts 與 Mark Chen 隨即公開否認（[The Decoder](https://the-decoder.com/openai-denies-martin-shkrelis-unsupported-claim-of-a-pbqp-proof-that-could-threaten-rsa-and-bitcoin-encryption/)、[OfficeChai](https://officechai.com/ai/openais-mark-chen-denies-martin-shkrelis-claims-that-openai-has-proved-pbqp/)）。至今沒有任何論文或證明公開。

另外，NP 與 BQP 的關係未知；**普遍相信 BQP 不包含 NP-complete 問題**，這也是格密碼（其底層問題的某些版本與 NP-hard 問題相關）被選為後量子方案的背景之一（Ch2）。

---

## 2. 對應 Lab 與如何跑

### 2.1 Toy Shor（Python / Qiskit）

```bash
cd pqc-study/02-bitcoin-sha256-experiment/toy_shor
pip install -r requirements.txt     # qiskit>=1.0.0, qiskit-aer>=0.14.0
python toy_shor.py
```

這支程式做兩件事，請誠實理解它的範圍：

1. `classical_shor_simulation(N)`：對 N ∈ {15, 21, 35, 77, 91} 跑完整的 Shor **古典化約流程**，但週期 r 是用 `find_period_classical`（古典暴力）算的——也就是說，它展示的是「有了週期之後如何得到因數」，**量子加速的部分並沒有被執行**。
2. `quantum_simulation_with_qiskit(15)`：建立一個 4-qubit 的「極度簡化概念電路」（H → 一串 CX 代替 controlled modular exponentiation → 簡化 inverse QFT → 測量）。程式自己也註明「僅供概念演示」；**它不是能真正分解 15 的 Shor 電路**，測量分布也不能拿來推週期。

這樣的設計在教學上沒問題，但在報告中不可描述成「我們用量子電腦跑了 Shor」。

### 2.2 Grover 理論計算（Go）

```bash
cd pqc-study/02-bitcoin-sha256-experiment
go run ./cmd/main.go --grover-only
```

印出各 hash 的「經典 vs Grover」安全位元表（SHA-256 256→128、SHA-384 384→192、RIPEMD-160 160→80…），以及 2¹²⁸ 次 oracle 的時間估計。注意：`PrintQuantumComputerStatus()` 中「2,000–4,000 個邏輯 qubit」「10–15 年主流看法」「IBM Osprey、Sycamore」等敘述**未附來源**，請以本章 §1.6 的表為準。

### 2.3 搭配 Lab 0

- `lab0/circuits/grover.qasm`：N=4 時 Grover 1 次命中，親眼看到「振幅放大」。
- `lab0/circuits/qft.qasm`：Shor 第 3 步的 QFT 零件。

### 2.4 CI 參考

- PQC Part 2 workflow（含 `python-toy-shor` job 與 Go 實驗 job）：[run 47619946243](https://github.com/dennislee928/QASM/actions/runs/47619946243)，兩個 job 皆 success（2026-12-06 14:50 Asia/Taipei）。

---

## 3. 練習題（附解答）

**練習 1（Shor 化約，手算）** 用 a = 2 分解 N = 21：求 2 mod 21 的週期 r，並用 gcd 求因數。

<details><summary>解答</summary>

2¹=2, 2²=4, 2³=8, 2⁴=16, 2⁵=32≡11, 2⁶=22≡1 (mod 21) → r = 6（偶數）。
a^{r/2} = 2³ = 8，8 ≢ −1 ≡ 20 (mod 21)，條件成立。
gcd(8 − 1, 21) = gcd(7, 21) = 7；gcd(8 + 1, 21) = gcd(9, 21) = 3 → 21 = 3 × 7。
</details>

**練習 2（失敗情況）** 用 a = 14 嘗試分解 N = 15 會發生什麼？用 a = 4 呢？

<details><summary>解答</summary>

a = 14 ≡ −1 (mod 15)：14² = 196 ≡ 1，r = 2；a^{r/2} = 14 ≡ −1 (mod 15)，落入「a^{r/2} ≡ −1」的失敗情況，要換 a 重來。
a = 4：4² = 16 ≡ 1，r = 2；a^{r/2} = 4，gcd(3, 15) = 3、gcd(5, 15) = 5，成功。
（這正是 toy_shor.py 中「→ a^(r/2) ≡ -1 (mod N)，跳過」分支的意義。Shor 的分析保證隨機 a 成功的機率至少約 1/2，所以重複幾次即可。）
</details>

**練習 3（Grover 時間，驗算 CI 數字）** 驗算 2¹²⁸ 次 oracle、每秒 10⁹ 次需要多少年；再算若用 (π/4)·2¹²⁸ 次會差多少。

<details><summary>解答</summary>

2¹²⁸ ≈ 3.403 × 10³⁸。÷ 10⁹ = 3.403 × 10²⁹ 秒。一年 ≈ 3.156 × 10⁷ 秒 → ≈ 1.08 × 10²² 年（與 CI 輸出 `1.08e+22` 一致）。
(π/4) ≈ 0.785，所以約 8.5 × 10²¹ 年——常數因子不改變結論。對照宇宙年齡 ≈ 1.38 × 10¹⁰ 年，約 7.8 × 10¹¹ 倍。
</details>

**練習 4（平行化）** 若攻擊者有 100 萬台理想量子電腦平行跑 Grover 攻 SHA-256 preimage，總時間縮短幾倍？古典 ASIC 平行 100 萬倍呢？

<details><summary>解答</summary>

量子：每台負責 2²⁵⁶/K 的子空間，需 √(2²⁵⁶/K) = 2¹²⁸/√K 次。K = 10⁶ → 只快 √10⁶ = 1000 倍。
古典：暴力搜尋可完美平行，快 10⁶ 倍。
所以 Grover 的優勢在大規模平行下會被進一步稀釋。
</details>

**練習 5（概念判斷）** 判斷下列敘述對錯並說明：(a)「Grover 讓 SHA-256 只剩 128-bit，所以 Bitcoin 挖礦會被量子電腦壟斷」；(b)「P = BQP 意味量子電腦能在多項式時間解 NP-complete 問題」；(c)「Google 已建造 50 萬物理 qubit 的機器」。

<details><summary>解答</summary>

(a) 錯。128-bit 仍不可行；且挖礦是「找低於目標值的 hash」，Grover 只給 √ 加速、難平行、每個 oracle 是極深的量子電路，對現有 ASIC 沒有經濟優勢（`grover_analysis.go` 的結論也這樣寫）。
(b) 錯。P = BQP 意指古典電腦能有效解量子電腦能解的問題；與 NP 無直接關係。
(c) 錯。arXiv:2603.28846 是**資源估計**：「少於 50 萬物理 qubit」即可在特定假設下破解 256-bit ECDLP；並非已存在的機器。
</details>

**練習 6（安全位元數）** 為何 secp256k1 的古典安全性約 128-bit 而不是 256-bit？Shor 下又是多少？

<details><summary>解答</summary>

群大小 n ≈ 2²⁵⁶；Pollard's rho 利用生日悖論，約 √(πn/4) ≈ 2¹²⁸ 次群運算即可找到碰撞並解出 d，所以古典安全性 ≈ 128-bit。Shor 的成本對 log n 是多項式，談「位元安全性」已無意義——只要有足夠大的 CRQC 就能解。
</details>

---

## 4. 延伸閱讀

- P. W. Shor, "Polynomial-Time Algorithms for Prime Factorization and Discrete Logarithms on a Quantum Computer"：https://arxiv.org/abs/quant-ph/9508027
- L. K. Grover (1996)：https://arxiv.org/abs/quant-ph/9605043
- C. Zalka, "Grover's quantum searching algorithm is optimal"：https://arxiv.org/abs/quant-ph/9711070
- M. Roetteler et al., "Quantum resource estimates for computing elliptic curve discrete logarithms" (2017)：https://arxiv.org/abs/1706.06752
- C. Gidney & M. Ekerå, "How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits" (2019)：https://arxiv.org/abs/1905.09749
- Babbush et al.（Google Quantum AI, 2026-03）：https://arxiv.org/abs/2603.28846
- Oratomic／Caltech（2026）：https://arxiv.org/abs/2603.28627
- NIST PQC FAQ（含 Grover 對 AES 的討論）：https://csrc.nist.gov/projects/post-quantum-cryptography/faqs
- CIRG 對 Anthropic lattice 論文的初步評估（2026-11-30）：https://cirg.org/statements/1/
- P=BQP 傳言與否認：https://the-decoder.com/openai-denies-martin-shkrelis-unsupported-claim-of-a-pbqp-proof-that-could-threaten-rsa-and-bitcoin-encryption/

---

← 上一章 [Ch0 量子位元與電路基礎](./00-quantum-basics.md) ・ 下一章 → [Ch2 格與 LWE](./02-lattice-lwe.md)
