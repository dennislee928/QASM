# Ch2 格 (Lattice) 與 LWE：後量子密碼的數學地基

> 系列：PQC-study 講義 · 第 2 章 / 共 5 章
> 對應程式：`pqc-study/01-lattice-lwe-lab/`（Go toy LWE：keygen / encrypt / decrypt round-trip）
> 本章特別鋪陳 **good vs bad basis、CVP、加噪為何變難**，可直接銜接後續的 r3f（react-three-fiber）3D 視覺化。

---

## 學習目標

1. 定義 lattice、basis、fundamental parallelepiped、determinant，並理解「同一個格可以有無限多組 basis」。
2. 用 2D 例子說明 **good basis 與 bad basis** 的差別，以及為什麼 bad basis 讓 Closest Vector Problem (CVP) 變難（Babai rounding 失準）。
3. 說明 SVP、CVP、BDD 這三個格問題，以及「exact 版 NP-hard」與「密碼學用的 approximate 版」的差別。
4. 寫出 LWE 問題，解釋**為什麼加一點小雜訊就讓高斯消去法失效**，以及 LWE 與 q-ary lattice 上 BDD 的對應。
5. 手算 Regev 風格的 toy LWE 加解密，推導**解密正確的條件**（雜訊總和 < q/4）。
6. 解釋為什麼目前沒有已知量子演算法能有效解 LWE（相對於 Shor 對 RSA/ECC），以及 2026-11 Anthropic lattice 論文的實際影響範圍。

## 前置知識

- Ch1：Shor 為何能攻 RSA/ECC（隱藏週期結構）。
- 線性代數：矩陣、行列式、線性方程組、高斯消去法。
- 模運算：Z_q、mod q 下的加法與乘法。

---

## 1. 概念講解

### 1.1 Lattice：無限延伸的整齊點陣

給定 n 個線性獨立向量 b₁, …, bₙ ∈ ℝⁿ（稱為 **basis**），lattice 是它們所有「整數」線性組合：

$$\Lambda(B) = \{\, z_1 \mathbf b_1 + \dots + z_n \mathbf b_n : z_i \in \mathbb Z \,\}$$

直覺：2D 時像一張無限大的、可能是斜的方格紙；每個格點都是「沿 b₁ 走 z₁ 步、沿 b₂ 走 z₂ 步」。

**同一個格，無限多組 basis。** 若 U 是整數矩陣且 det U = ±1（**unimodular**），則 B' = B·U 生成同一個 lattice。因為 U 與 U⁻¹ 都是整數矩陣，B 的整數組合與 B' 的整數組合可以互相表示。

**Fundamental parallelepiped** P(B) = {Σ cᵢbᵢ : 0 ≤ cᵢ < 1}：由 basis 撐出的平行四邊形（2D）或平行六面體（3D）。它的體積 |det B| 是格的不變量——**不管換哪一組 basis，|det B| 都一樣**（因為 |det U| = 1）。所以「格點密度」是格本身的性質，而 basis 的好壞是「描述方式」的性質。

### 1.2 Good basis vs bad basis（本章核心直覺）

用一個具體例子（之後的 r3f 視覺化可以直接用這組數字）：

- **Good basis**：g₁ = (2, 1)、g₂ = (−1, 3)。兩向量短、幾乎正交（內積 = −2 + 3 = 1），|det| = 2·3 − 1·(−1) = 7。
- **Bad basis**：取 U = [[5, 3], [3, 2]]（det U = 10 − 9 = 1），得 b₁ = 5g₁ + 3g₂ = (7, 14)、b₂ = 3g₁ + 2g₂ = (4, 9)。|det| = 7·9 − 14·4 = 63 − 56 = 7，**同一個格**。

兩組 basis 描述一模一樣的點，但 bad basis 的向量又長（‖b₁‖ ≈ 15.65、‖b₂‖ ≈ 9.85，對比 ‖g₁‖ ≈ 2.24、‖g₂‖ ≈ 3.16）又幾乎平行。

衡量 basis 品質的一個指標是 **Hadamard ratio**：

$$\mathcal H(B) = \left(\frac{|\det B|}{\prod_i \|\mathbf b_i\|}\right)^{1/n} \in (0, 1]$$

越接近 1 越正交。本例 good ≈ 0.995、bad ≈ 0.213。

### 1.3 CVP 與 Babai rounding：為什麼 bad basis 會找錯點

**Closest Vector Problem (CVP)**：給定 basis B 與任意目標點 t，找格中離 t 最近的點。

最直覺的近似法是 **Babai rounding**：把 t 寫成 basis 的實數座標 x = B⁻¹t，四捨五入成整數 ⌊x⌉，回傳 B⌊x⌉。

對目標 t = (4.6, 2.3)：

| | 實數座標 x = B⁻¹t | 四捨五入 | 得到格點 | 距離 ‖t − v‖ |
|---|---|---|---|---|
| Good basis | (2.3, 0.0) | (2, 0) | (4, 2) | ≈ 0.671 ✅（窮舉確認是最近點） |
| Bad basis | (4.6, −6.9) | (5, −7) | (7, 7) | ≈ 5.277 ❌ |

為什麼？Babai rounding 實際上回傳「t 所在的那個（以格點為中心的）fundamental parallelepiped 的中心格點」。good basis 的平行四邊形接近正方形，「中心」離 t 很近；bad basis 的平行四邊形又細又長，四捨五入的誤差沿著長邊被放大，結果落到很遠的格點。

**這就是格密碼的 trapdoor 思想**（適用於 GGH／NTRU／GPV 類方案）：
- 私鑰 ≈ 一組 good basis（或等價的短向量資訊）→ 能有效解 CVP / 解密。
- 公鑰 ≈ 同一個格的 bad basis → 任何人都能用來加密，但用它解 CVP 很難。
- 攻擊者要做的事就是 **lattice basis reduction**（LLL、BKZ）：從 bad basis 找回夠好的 basis。2D 時這很容易（Gauss/Lagrange reduction 多項式時間內完成），**困難度完全來自高維**：維度數百時，BKZ 要達到足夠好的品質所需時間隨 block size 指數成長。

> **註**：此為 trapdoor 型格密碼的直覺。**Regev-LWE 與 ML-KEM 的私鑰不是「一組 good basis」**，而是短向量 s；知道 s 就能把 BDD 實例解開（即把加噪的向量還原回原本的格點）。

### 1.4 三個格問題：SVP、CVP、BDD

| 問題 | 輸入 | 要找 | 備註 |
|---|---|---|---|
| SVP (Shortest Vector Problem) | basis B | 最短非零格向量 | 近似版 SVP_γ 是 BKZ 的核心子程序 |
| CVP (Closest Vector Problem) | basis B、目標 t | 離 t 最近的格點 | exact CVP 是 NP-hard |
| BDD (Bounded Distance Decoding) | basis B、保證離格點很近的 t | 那個近的格點 | **LWE 實際上就是 BDD** |

一個需要誠實說明的細節：repo `01-lattice-lwe-lab/README.md` 寫「CVP 是 NP-hard」。這對 **exact** 版本成立（van Emde Boas, 1981），但密碼學依賴的是 **approximation factor 為多項式**的版本（以及 BDD），這些版本**並未被證明是 NP-hard**；它們的安全性依據是 (a) 數十年的密碼分析沒有找到有效演算法，(b) Regev 等人的 worst-case to average-case reduction（見 §1.7）。所以正確說法是「被廣泛相信困難」，而不是「因為 NP-hard 所以安全」。

### 1.5 LWE：用小雜訊把秘密藏起來

**Learning With Errors (LWE)** 設定：

- 秘密 s ∈ Z_qⁿ
- 公開隨機矩陣 A ∈ Z_q^{m×n}
- 小雜訊 e ∈ Z^m（每個分量都很小，例如在 [−B, B] 或來自窄的離散高斯 / centered binomial 分布）
- 公開 b = A·s + e (mod q)

**Search-LWE**：給 (A, b)，求 s。**Decision-LWE**：分辨 (A, b) 是 LWE 樣本還是均勻隨機。兩者在適當參數下等價。

**為什麼加雜訊就變難？**

- **沒有雜訊**：b = A·s 是線性方程組，高斯消去法 O(n³) 秒解。
- **有雜訊**：高斯消去法要把列 (row) 以大係數相乘再相加（mod q）。每做一步，雜訊也被乘上大係數再累加，幾步之後雜訊就「大到跟 q 同級」，變成均勻隨機，資訊完全淹沒。換句話說：**線性代數只對「精確」的等式有效，對「近似」的等式會把誤差放大到失去意義。**
- 窮舉 s 要試 qⁿ 種；用格的語言，攻擊者要在 m 維的 q-ary lattice 中解 BDD（下一節）。

### 1.6 LWE ↔ 格：b 是「被稍微推離格點」的點

定義 **q-ary lattice**：

$$\Lambda_q(A) = \{\, \mathbf y \in \mathbb Z^m : \mathbf y \equiv A\mathbf s \pmod q \text{ for some } \mathbf s \in \mathbb Z_q^n \,\}$$

A·s mod q 是這個格上的一個點，b = A·s + e 則是被小向量 e「推離」該格點的目標點。只要 e 夠小，**最近的格點就是 A·s**——求 s 就是在這個格上解 BDD / CVP。公開的 A 給出的正是這個格的一組「bad」描述。

這把 Ch2 的兩條線連起來了：**加噪 = 讓目標點不在格上；good/bad basis = 決定你能不能把它拉回正確的格點。**

### 1.7 為什麼 LWE 被視為「後量子」

1. **沒有可被 QFT 抽出的隱藏週期**：Shor 依賴群結構中的週期（abelian hidden subgroup problem）。LWE 中的雜訊破壞了這種乾淨的週期結構。**在 2026-11 之前**，已知最好的量子攻擊對 LWE 只比古典稍好（多為 Grover / quantum sieving 類的多項式級改進）；**11/30 之後對結構化格出現漸近但 galactic 的量子結果**（見下方「2026-11 的新進展」）。
2. **Worst-case 到 average-case 的歸約**：Regev (2005) 證明，若能有效解「隨機的」**plain LWE** 實例，就能用**量子**演算法解「最壞情況」的近似格問題（GapSVP、SIVP）。**但 ML-KEM／ML-DSA 用的是 Module-LWE**，其 worst-case 歸約只歸約到 **module lattice** 上的問題（Langlois–Stehlé），而 Anthropic 的新演算法攻擊的正是 module lattice。所以「破解 ML-KEM 至少和破解最難的一般格問題一樣難」**並不成立**；正確說法是破解 Module-LWE 至少和破解 module lattice 上的最難問題一樣難。
3. **結構化變體**：純 LWE 金鑰很大（A 是 m×n 矩陣）。ML-KEM / ML-DSA 用 **Module-LWE**：把 Z_q 換成多項式環 R_q = Z_q[X]/(Xⁿ + 1)，A 變成 k×k 個多項式組成的矩陣，大幅縮小金鑰。ML-KEM-768 的「768」就是 k·n = 3 × 256（Ch3 詳述）。

**2026-11 的新進展要怎麼看？** Anthropic 2026-11-30 發表的論文給出對**某些 module-lattice 問題**的 quantum quasi-polynomial-time 演算法（時間 n^{poly(k)·log n}）。CIRG 的初步評估指出：(a) 套用到 ML-KEM、ML-DSA 時需要的計算「vastly more computation than the best previously known attacks」、規模是 *galactic*；(b) Anthropic 自述在**古典**攻擊與對**非結構化 (unstructured) lattice** 的量子攻擊上沒有改進；(c) 其意義是**漸近 (asymptotic)** 的；(d) CIRG 建議繼續 PQC 遷移、並合理預期攻擊會被改進（[CIRG 2026-11-30](https://cirg.org/statements/1/)）。

**關鍵限定**：漸近優勢發生在**環度 n 變大**時；ML-KEM／ML-DSA 靠增加 rank k 提高安全、**n 固定為 256**（CIRG 腳註 3）。CIRG 腳註 2 更指出：即使 2¹⁰⁰⁰ 次量子運算也遠低於對最小參數集（ML-KEM-512、ML-DSA-44）的攻擊成本。

也就是說：**結構化格的長期信心被削弱，但沒有被攻破**——這正是 CNSA 2.0 要求最高參數、以及業界強調 hybrid 與演算法多樣性的原因（Ch3）。

---

## 2. 對應 Lab 與如何跑：`01-lattice-lwe-lab`

### 2.1 程式結構

| 檔案 | 內容 |
|---|---|
| `lwe.go` | `Params{N, Q, ErrorBound}`、`GenerateKey`、`Encrypt`、`Decrypt`、`DecryptWithDetail`、`Mod` |
| `lwe_test.go` | `TestEncryptDecryptRoundTrip`、`TestMultipleKeyPairs`、`TestInvalidBit`、`TestDifferentParams`、`TestModFunction` |
| `cmd/main.go` | 逐步印出參數、金鑰、加密、解密中間值，以及 20 次 round-trip |

預設參數 `DefaultParams()`：**n = 4、q = 97、雜訊 e ∈ [−2, 2]（均勻）**；`cmd/main.go` 用 **m = 6** 個樣本（`GenerateKey(params, 6)`；不指定時預設 m = 2n）。程式明確標示「僅供學習，非實際安全」。

### 2.2 演算法（Regev 風格，加密 1 個 bit）

- **KeyGen**：s ← Z_qⁿ 均勻；A ← Z_q^{m×n} 均勻；e 每格 ← [−2, 2]；b = A·s + e mod q。公鑰 (A, b)，私鑰 s。
- **Encrypt(bit)**：隨機選子集 S ⊆ {1..m}（非空），u = Σ_{i∈S} Aᵢ，v = Σ_{i∈S} bᵢ + bit·⌊q/2⌋（mod q）。
- **Decrypt(u, v)**：w = v − ⟨u, s⟩ mod q。若 w ∈ [0, q/4] ∪ [3q/4, q) → 0，否則 → 1（程式用整數 `threshold = Q/4 = 24`）。

推導：w = Σ_{i∈S}(⟨Aᵢ, s⟩ + eᵢ) + bit·⌊q/2⌋ − ⟨Σ Aᵢ, s⟩ = **Σ_{i∈S} eᵢ + bit·⌊q/2⌋** (mod q)。秘密 s 抵消，只剩「小雜訊總和」加上「0 或 q/2 的偏移」。只要 |Σeᵢ| 夠小，就能分辨 w 靠近 0 還是 q/2。

### 2.3 執行

```bash
cd pqc-study/01-lattice-lwe-lab
go test -v ./...
go run ./cmd/main.go
```

### 2.4 CI 實際輸出（附 run 連結）

來源：[PQC Part 1 - LWE Lab run 47619946240](https://github.com/dennislee928/QASM/actions/runs/47619946240)（2026-12-06 14:50 Asia/Taipei，Go 1.22.12）。全部測試 PASS，demo 節錄：

```
參數: n=4, q=97, 誤差範圍=±2
加密 bit=0 的結果：密文: u = [22 30 3 80], v = 32
計算 w = v - u·s mod q = 32 - 36 mod 97 = 93
✓ 解密結果：0（正確！原始 bit=0）
加密 bit=1 的結果：密文: u = [91 7 26 89], v = 46
計算 w = v - u·s mod q = 46 - 2 mod 97 = 44
✓ 解密結果：1（正確！原始 bit=1）
結果：20/20 成功 (100.0%)
```

（每次執行金鑰與密文都是隨機的，你本機跑出的數字會不同；20/20 成功是必然的，理由見練習 4。）

### 2.5 給 r3f 視覺化的對應註記

> ⚠️ **可用 n ≤ 3 的 toy 視覺化示意，實際安全性來自高維，非真實參數。** 2D/3D 中 lattice reduction 幾乎瞬間完成，畫面上的「難」只是示意；真實的 ML-KEM-768 對應的格維度是數百以上（k·n = 768 的 module 結構）。

建議的視覺化場景（皆可用本章的數字重現）：

1. **同一格、兩組 basis**：畫格點 + good basis (2,1)、(−1,3) 與 bad basis (7,14)、(4,9) 的箭頭，以及兩者的 fundamental parallelepiped（面積都是 7）。滑桿切換 unimodular 變換。
2. **Babai rounding 失準**：目標 t = (4.6, 2.3)；good basis 落到 (4,2)、bad basis 落到 (7,7)，畫出兩條距離線。
3. **LWE 雜訊雲**：在 3D 中畫 q-ary lattice 的一小塊（mod q 的環繞可用「多個週期副本」表示），在格點 A·s 周圍畫半徑 ~‖e‖ 的雜訊球，b 落在球內。
4. **解密圓環**：把 Z_q 畫成一個圓，標出 0 與 q/2 兩個區域（各佔 q/2 的弧長），把 w = Σeᵢ + bit·⌊q/2⌋ 的分布畫成兩團點；讓使用者調大 ErrorBound 或 m，看兩團點何時越過 q/4 邊界（解密錯誤）。

---

## 3. 練習題（附解答）

**練習 1（unimodular 與 determinant）** 驗證 U = [[5, 3], [3, 2]] 是 unimodular，並說明為何 good basis 與 bad basis 的 |det| 必相等。

<details><summary>解答</summary>

det U = 5·2 − 3·3 = 1，且 U 為整數矩陣，U⁻¹ = [[2, −3], [−3, 5]] 也是整數矩陣，所以是 unimodular。
B_bad = B_good · U → det B_bad = det B_good · det U = 7 · 1 = 7。一般地 |det(BU)| = |det B|·|det U| = |det B|，所以 determinant（fundamental parallelepiped 的體積）是格的不變量。
</details>

**練習 2（Babai rounding 手算）** 對 t = (4.6, 2.3)，用 good basis G = [g₁ g₂]（以行向量排成矩陣：G = [[2, −1], [1, 3]]）計算 G⁻¹t、四捨五入、得到的格點，以及距離。

<details><summary>解答</summary>

G⁻¹ = (1/7)[[3, 1], [−1, 2]]。
G⁻¹t = (1/7)(3·4.6 + 2.3, −4.6 + 2·2.3) = (1/7)(16.1, 0) = (2.3, 0)。
四捨五入 → (2, 0)；格點 = 2·g₁ + 0·g₂ = (4, 2)。
距離 = ‖(0.6, 0.3)‖ = √0.45 ≈ 0.671。（對 bad basis 做同樣計算會得到 (4.6, −6.9) → (5, −7) → (7, 7)，距離 ≈ 5.277。）
</details>

**練習 3（為什麼要足夠多的樣本）** q = 13、n = 2、s = (3, 5)。A 的三列為 (1,2)、(4,7)、(9,3)，雜訊 e = (1, −1, 0)，所以 b = (1, 7, 3)。(a) 若攻擊者忽略雜訊、只用前兩個方程式做高斯消去，會得到什麼 s'？(b) 已知 |eᵢ| ≤ 1，只有這 3 個樣本時能唯一確定 s 嗎？

<details><summary>解答</summary>

(a) 解 x + 2y ≡ 1、4x + 7y ≡ 7 (mod 13)：x = 1 − 2y 代入得 4 − y ≡ 7 → y ≡ −3 ≡ 10，x ≡ 1 − 20 ≡ 7。得 s' = (7, 10) ≠ (3, 5)——雜訊讓精確解法給出錯誤答案。
(b) 不能。窮舉 169 種 s，滿足「每個殘差 |bᵢ − ⟨Aᵢ, s⟩| ≤ 1」的有 4 個：(0,1)、(3,5)、(7,10)、(9,9)。這說明 LWE 需要足夠多的樣本（m 夠大）才有唯一解；但在 toy 尺寸下，攻擊者仍可窮舉 qⁿ = 169 種配合更多樣本輕易求解。真實參數中 qⁿ 天文數字，窮舉不可行。
</details>

**練習 4（解密正確的條件）** 在 lab 的參數 q = 97、e ∈ [−2, 2]、閾值 ⌊q/4⌋ = 24 下：(a) 證明 m = 6 時解密必定正確；(b) 求能「保證」正確的最大 m；(c) 給出 m 再大 1 時的失敗例子。

<details><summary>解答</summary>

w = E + bit·48 (mod 97)，其中 E = Σ_{i∈S} eᵢ，|E| ≤ 2|S| ≤ 2m。
- bit = 0：需要 E mod 97 ∈ [0, 24] ∪ [73, 96]，即 −24 ≤ E ≤ 24。
- bit = 1：需要 24 < 48 + E < 73，即 −23 ≤ E ≤ 24。
兩者合起來，|E| ≤ 23 即保證正確。
(a) m = 6：|E| ≤ 12 ≤ 23 ✓（所以 CI 的 20/20 是必然）。
(b) 2m ≤ 23 → m ≤ 11。
(c) m = 12、S 為全部、且每個 eᵢ = −2：E = −24，加密 1 時 w = 24 → 被判為 0，解密錯誤。
這就是真實方案要精心選擇雜訊分布與 q 的原因：雜訊太大會解密失敗（decryption failure），太小會讓 LWE 變簡單。
</details>

**練習 5（讀 CI 輸出）** 2.4 節 CI 中，bit=0 時 w = 93、bit=1 時 w = 44。分別推算雜訊總和 E，並說明為何解密正確。

<details><summary>解答</summary>

bit=0：w = 93 ≡ −4 (mod 97)，E = −4；93 ≥ 97 − 24 = 73，落在「靠近 0」區 → 0 ✓。
bit=1：w = 44 = 48 + E → E = −4；24 < 44 < 73，落在「靠近 q/2」區 → 1 ✓。
兩次 |E| = 4，遠小於 23 的安全邊界。
</details>

**練習 6（toy 參數有多不安全）** 計算 lab 預設參數下窮舉秘密 s 的搜尋空間大小，並與 ML-KEM-768 的「格維度」k·n 比較。

<details><summary>解答</summary>

qⁿ = 97⁴ = 88,529,281 ≈ 8.9 × 10⁷——現代 CPU 幾秒內即可窮舉（對每個候選檢查 m 個殘差是否都 ≤ 2）。
ML-KEM-768 的模組維度 k·n = 3 × 256 = 768、q = 3329；即使秘密分量很小（centered binomial），窮舉也完全不可行，最佳攻擊是 BKZ 類的 lattice reduction，其成本隨維度指數成長。這就是「實際安全性來自高維」的具體意義。
</details>

---

## 4. 延伸閱讀

- O. Regev, "On Lattices, Learning with Errors, Random Linear Codes, and Cryptography"（LWE 原始論文，含量子歸約）：https://cims.nyu.edu/~regev/papers/qcrypto.pdf
- C. Peikert, "A Decade of Lattice Cryptography"（綜述）：https://eprint.iacr.org/2015/939
- CRYSTALS-Kyber Round 3 specification（Module-LWE、參數與安全估計）：https://pq-crystals.org/kyber/data/kyber-specification-round3-20210804.pdf
- Lattice problems（SVP/CVP/BDD 與複雜度概覽）：https://en.wikipedia.org/wiki/Lattice_problem
- LLL lattice basis reduction：https://en.wikipedia.org/wiki/Lenstra%E2%80%93Lenstra%E2%80%93Lov%C3%A1sz_lattice_basis_reduction_algorithm
- CIRG, "Initial Assessment of Anthropic's Findings on Lattice Cryptography"（2026-11-30）：https://cirg.org/statements/1/
- repo lab README 中列出的影片（MIT lattice 入門、LWE、SVP/CVP、Kyber 解說）：https://github.com/dennislee928/QASM/blob/cursor/pqc-study-lab-893e/pqc-study/01-lattice-lwe-lab/README.md
- CI run：https://github.com/dennislee928/QASM/actions/runs/47619946240

---

← 上一章 [Ch1 Shor 與 Grover](./01-shor-grover.md) ・ 下一章 → [Ch3 三種 NIST 標準演算法](./03-nist-pqc-standards.md)
