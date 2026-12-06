# Ch0 量子位元與電路基礎（對應 `lab0/`）

> 系列：PQC-study 講義 · 第 0 章 / 共 5 章（Ch0–Ch4）
> 對應程式：`lab0/`（OpenQASM 3.0 電路 + Qiskit Aer 本地模擬器）
> 來源分支：[`cursor/pqc-study-lab-893e`](https://github.com/dennislee928/QASM/tree/cursor/pqc-study-lab-893e/lab0)

---

## 學習目標

讀完本章、跑完 Lab 0 後，你應該能：

1. 用 state vector 描述 1 個與多個 qubit，說明「疊加 (superposition)」與「測量 (measurement)」的關係（Born rule）。
2. 讀懂 H、X、CNOT（CX）、CZ、controlled-phase（CP）、SWAP 這幾個 gate 在 state vector 上做了什麼。
3. 手算 Bell state 與 GHZ state，解釋「糾纏 (entanglement)」為何讓測量結果只剩 `00/11`（或 `000/111`）。
4. 說明 Quantum Fourier Transform (QFT) 的定義，並解釋為什麼 QFT|000⟩ 會得到均勻分布。
5. 解釋 2-qubit Grover 為什麼「一次迭代就 100% 找到答案」——這是 Ch1 的伏筆。
6. 讀懂 Lab 0 的 CI 判準：為什麼用 total-variation (TV) distance 容差，而不是要求 counts 完全相同。

## 前置知識

- 線性代數：向量、矩陣乘法、內積、tensor product（Kronecker product）的基本概念。
- 複數：`e^{iφ}`、絕對值平方 `|z|²`。
- 機率：機率分布、取樣（shots）帶來的統計誤差。
- 不需要任何量子物理背景。

---

## 1. 概念講解

### 1.1 一個 qubit：一個「長度為 1 的複數向量」

古典 bit 只能是 0 或 1。一個 qubit 的狀態寫成

$$|\psi\rangle = \alpha|0\rangle + \beta|1\rangle,\qquad \alpha,\beta\in\mathbb{C},\ |\alpha|^2+|\beta|^2 = 1$$

其中 |0⟩ = (1,0)ᵀ、|1⟩ = (0,1)ᵀ 是 computational basis。直覺上，qubit 不是「同時是 0 和 1」這麼玄，而是：**它是一個 2 維複數向量，測量時才依機率塌縮到某個 basis**。

**Born rule**：在 computational basis 測量，得到 0 的機率是 |α|²、得到 1 的機率是 |β|²。測完之後狀態就變成對應的 |0⟩ 或 |1⟩，原本的 α、β 資訊消失。這就是為什麼量子演算法的難處在於：你雖然能在 2ⁿ 維空間裡操作，但**最後只能讀出 n 個古典 bit**。所有好的量子演算法（Grover、Shor）都在設計「讓正確答案的振幅變大」的干涉 (interference)。

### 1.2 Gate = unitary 矩陣

量子 gate 是 unitary 矩陣 U（U†U = I），保證向量長度（總機率）維持 1。

| Gate | 矩陣 / 作用 | 直覺 |
|---|---|---|
| X | [[0,1],[1,0]] | 量子版 NOT：|0⟩↔|1⟩ |
| H (Hadamard) | (1/√2)[[1,1],[1,−1]] | |0⟩ → (|0⟩+|1⟩)/√2 =: |+⟩；|1⟩ → (|0⟩−|1⟩)/√2 =: |−⟩ |
| Z | diag(1,−1) | 只翻轉 |1⟩ 的相位 (phase) |
| P(φ) | diag(1, e^{iφ}) | 給 |1⟩ 加相位 φ |
| CX (CNOT) | control=1 時對 target 做 X | 產生糾纏的主力 |
| CZ | |11⟩ → −|11⟩，其他不變 | 對稱：哪個當 control 都一樣 |
| CP(φ) | |11⟩ → e^{iφ}|11⟩ | QFT 的核心零件 |
| SWAP | 交換兩個 qubit | QFT 最後用來反轉 bit 順序 |

**重點觀念：相位 (phase) 看不見但很重要。** Z 作用在 |+⟩ 上變成 |−⟩，直接在 computational basis 測量兩者都是 50/50，看不出差別；但再接一個 H，|+⟩ → |0⟩、|−⟩ → |1⟩，差別就顯現了。Grover 與 QFT 都是「先把資訊藏在相位裡，再用 H / QFT 把相位轉成振幅」。

### 1.3 多個 qubit：tensor product 與 2ⁿ 維空間

n 個 qubit 的狀態是 2ⁿ 維的單位向量：

$$|\psi\rangle = \sum_{x\in\{0,1\}^n} \alpha_x |x\rangle$$

這個「2ⁿ」就是古典模擬量子電路很貴的原因：Lab 0 用的 Aer `statevector` method 要存 2ⁿ 個複數；3 個 qubit 只要 8 個，但 50 個 qubit 就要 2⁵⁰ 個（以 complex128 計約 16 PiB），所以本地模擬器只適合小電路。

**Bit 順序（重要的實務坑）**：Qiskit 用 little-endian——印出的 bitstring 最左邊是最高編號的 qubit（`q_{n-1} … q_0`）。Lab 0 的 `expected.json` 也明寫這個約定。

### 1.4 Bell state：最小的糾纏

`circuits/bell.qasm`：

```
h q[0];
cx q[0], q[1];
```

手算：
1. 初始 |00⟩。
2. H on q0：(|0⟩+|1⟩)/√2 ⊗ |0⟩ → (|00⟩ + |01⟩)/√2（little-endian 下 |q1 q0⟩，q0 是右邊那位）。
3. CX(control q0 → target q1)：q0=1 的分量把 q1 翻轉：|01⟩ → |11⟩。

$$|\Phi^+\rangle = \frac{|00\rangle + |11\rangle}{\sqrt2}$$

理想測量分布：`00` 50%、`11` 50%，**永遠不會出現 `01` 或 `10`**。這就是糾纏的操作性定義：這個狀態無法寫成「q0 的狀態 ⊗ q1 的狀態」，兩個 qubit 的測量結果完全相關。

### 1.5 GHZ state：三方糾纏

`circuits/ghz.qasm` 在 Bell 之後再加一個 `cx q[0], q[2]`，同理得到

$$|GHZ\rangle = \frac{|000\rangle + |111\rangle}{\sqrt2}$$

只會測到 `000` 或 `111`。GHZ 是測試硬體糾纏品質的常見基準：真機上若出現 `001`、`110` 等結果，就是雜訊（gate error、readout error、decoherence）。

### 1.6 Quantum Fourier Transform (QFT)

QFT 是離散傅立葉轉換 (DFT) 的量子版，作用在 N = 2ⁿ 維空間：

$$\text{QFT}|x\rangle = \frac{1}{\sqrt N}\sum_{k=0}^{N-1} e^{2\pi i\, xk/N}|k\rangle$$

- 代入 x = 0：所有相位都是 e⁰ = 1，所以 **QFT|000⟩ = 均勻疊加**，每個 basis 機率 1/8。這正是 `qft.qasm` 的預期結果。
- 為什麼 QFT 重要？它能把「週期性」轉成「可測量的尖峰」。若輸入狀態在 x 上有週期 r，QFT 之後的機率會集中在 N/r 的整數倍附近——**這就是 Shor 演算法找週期的核心**（Ch1 詳述）。
- 電路結構：對每個 qubit 做 H，再接一串 controlled-phase CP(π/2)、CP(π/4)…，最後用 SWAP 反轉順序。n-qubit QFT 只需要 O(n²) 個 gate，而古典 FFT 對 2ⁿ 個數要 O(n·2ⁿ) 次運算——但注意：**QFT 的結果藏在振幅裡，不能全部讀出**，所以這不代表「量子電腦能快速做任意 FFT」。

`qft.qasm` 的實際 gate 序列：`h q[0]; cp(π/2) q[1],q[0]; cp(π/4) q[2],q[0]; h q[1]; cp(π/2) q[2],q[1]; h q[2]; swap q[0],q[2];`。因為輸入是 |000⟩，CP gate 只在 |11⟩ 分量加相位，而在這個輸入下它們不改變測量機率；你可以把它當作「結構正確但輸入太簡單」的冒煙測試 (smoke test)。練習題 4 會請你思考如何設計更有鑑別力的測試。

### 1.7 2-qubit Grover：一次就命中

`grover.qasm` 在 N = 4 個候選中找標記狀態 `11`：

1. **均勻疊加**：H⊗H → (|00⟩+|01⟩+|10⟩+|11⟩)/2，每個振幅 1/2。
2. **Oracle**：CZ 把 |11⟩ 的振幅翻成 −1/2。
3. **Diffusion（對平均值反射）**：H⊗H · (2|00⟩⟨00| − I) · H⊗H，在電路中用 `X X; CZ; X X` 夾在 H 中間實作。效果是每個振幅 a ↦ 2⟨a⟩ − a。
   - 平均值 ⟨a⟩ = (1/2+1/2+1/2−1/2)/4 = 1/4。
   - 未標記：2·(1/4) − 1/2 = 0；標記：2·(1/4) − (−1/2) = 1。
4. 結果：|11⟩ 振幅 = 1，**理想機率 100%**。

幾何直覺：令 sin θ = √(M/N) = 1/2，θ = 30°。每次 Grover 迭代把狀態往「答案方向」轉 2θ，k 次後角度為 (2k+1)θ。k=1 時剛好 90°，機率 sin²(90°) = 1。一般 N 很大時要約 (π/4)√(N/M) 次迭代——**這個「√」就是 Grover 的全部加速**，Ch1 會說明為何它無法讓 SHA-256 失效。

### 1.8 模擬器 vs 真機，以及 CI 的統計判準

Aer 是「理想、無雜訊」的模擬器，但測量仍是隨機取樣：1024 shots 的 Bell 電路不會剛好 512/512。Lab 0 因此用兩層判準：

- **TV distance**：TV(p, q) = ½ Σₓ |p(x) − q(x)|，要求 ≤ 0.08；
- **非預期結果機率**：落在理想分布 support 以外的 shots 比例 ≤ 0.02；
- `--strict` 才比對 `seed_counts` 完全相同（只適合同版本、同平台）；CI 不用它，因為跨 OS/arch 時即使固定 `seed_simulator=42` 也可能不同。

這個設計原則延伸到真機：**真機 counts 永遠不該拿來做 exact-match 的 pass/fail gate，只能當證據**。

---

## 2. 對應 Lab 與如何跑

### 2.1 檔案

| 檔案 | 內容 |
|---|---|
| `lab0/circuits/bell.qasm` | 2-qubit Bell |Φ+⟩ |
| `lab0/circuits/ghz.qasm` | 3-qubit GHZ |
| `lab0/circuits/qft.qasm` | 3-qubit QFT on |000⟩ |
| `lab0/circuits/grover.qasm` | 2-qubit Grover，標記 `11`，1 次迭代 |
| `lab0/run_sim.py` | 載入 QASM（先試 OpenQASM 3，失敗回退 2.0）、Aer 執行、TV 檢查 |
| `lab0/expected.json` | 理想分布 + tolerance + `seed_counts` snapshot |
| `lab0/ci/lab0-sim.yml`、`.github/workflows/lab0-sim.yml` | CI（`permissions: contents: read`、action 以 commit SHA pin、無 secrets） |

固定參數：`shots=1024`、`seed_simulator=42`、Aer method `statevector`。套件 pin：`qiskit==2.6.3`、`qiskit-aer==0.18.4`、`qiskit-qasm3-import==0.6.0`（Qiskit 2.x 沒有內建 OpenQASM 3 loader，缺它會丟 `MissingOptionalLibraryError`）。

### 2.2 本機執行（不需任何憑證）

```bash
cd lab0
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run_sim.py                    # 印 counts
python run_sim.py --check            # CI 跑的就是這個：TV 容差檢查
python run_sim.py --check --strict   # 額外要求與 seed_counts 完全相同
```

### 2.3 CI 實際輸出（附 run 連結）

來源：[lab0-sim run 47621673085](https://github.com/dennislee928/QASM/actions/runs/47621673085)（2026-12-06 15:12 Asia/Taipei，commit `33a848ce`，Python 3.13）：

```
bell:   counts={ 00:526 11:498 }
ghz:    counts={ 000:526 111:498 }
qft:    counts={ 000:117 001:140 010:118 011:151 100:136 101:128 110:122 111:112 }
grover: counts={ 11:1024 }
CHECK PASSED: all circuits match expected.json within tolerance
```

這次 CI 輸出剛好與 `expected.json` 的 `seed_counts` 一致。用這些數字算出的 TV distance：Bell ≈ 0.0137、QFT ≈ 0.0420（見練習 3），都在 0.08 以內。

> 提醒：Lab 0 是 simulator-only、credential-free。它**不**連 IBM Quantum、Classiq 或任何雲端後端；真機實驗若之後加入，應放在獨立、需人工核准的 workflow，且不得當 CI pass/fail gate。

---

## 3. 練習題（附解答）

**練習 1（手算 H）** 計算 H|1⟩，並說明為何 H·H = I。

<details><summary>解答</summary>

H|1⟩ = (1/√2)(1·|0⟩ + (−1)·|1⟩) = (|0⟩ − |1⟩)/√2 = |−⟩。
H² = (1/2)[[1,1],[1,−1]]·[[1,1],[1,−1]] = (1/2)[[2,0],[0,2]] = I。所以 grover.qasm 中 diffusion 前後的 H 會「抵消」掉均勻疊加的基底變換。
</details>

**練習 2（Bell state 不可分解）** 證明 (|00⟩+|11⟩)/√2 不能寫成 (a|0⟩+b|1⟩)⊗(c|0⟩+d|1⟩)。

<details><summary>解答</summary>

展開得 ac|00⟩ + ad|01⟩ + bc|10⟩ + bd|11⟩。要求 ac = bd = 1/√2，且 ad = bc = 0。
由 ad = 0 得 a = 0 或 d = 0；但 a = 0 會讓 ac = 0、d = 0 會讓 bd = 0，矛盾。故不可分解，即為糾纏態。
</details>

**練習 3（TV distance）** 用 2.3 節 CI 的 QFT counts，計算 TV distance，並判斷是否通過 `max_total_variation = 0.08`。

<details><summary>解答</summary>

理想每格 0.125 = 128/1024。各格偏差 |count − 128|：11, 12, 10, 23, 8, 0, 6, 16，總和 86。
TV = ½ · 86/1024 = 43/1024 ≈ 0.0420 ≤ 0.08，通過。
（Bell：|526−512| + |498−512| = 28，TV = 14/1024 ≈ 0.0137。）
補充：均勻分布 8 格、1024 shots 時，每格計數的標準差約 √(1024·(1/8)(7/8)) ≈ 10.6，所以偏差 23 大約是 2σ，屬正常統計波動。
</details>

**練習 4（測試設計）** `qft.qasm` 只作用在 |000⟩ 上，就算把所有 `cp` gate 刪掉，測量分布仍是均勻的。請說明原因，並提出一個更能檢驗 QFT 正確性的測試。

<details><summary>解答</summary>

H⊗H⊗H|000⟩ 本身就是均勻疊加；CP gate 只改變相位，相位不影響 computational-basis 的測量機率。所以這個測試抓不到 CP 寫錯的 bug。
更好的測試：(a) 先用 X 準備非零輸入（例如 |001⟩），做 QFT 後再做 inverse QFT，檢查是否回到 |001⟩（round-trip，理想機率 1）；或 (b) 準備週期性輸入，檢查 QFT 後機率集中在 N/r 的倍數。round-trip 測試對相位錯誤最敏感。
</details>

**練習 5（Grover 迭代次數）** N = 8、M = 1 時，1 次與 2 次 Grover 迭代後找到答案的理想機率各是多少？最佳迭代次數是多少？

<details><summary>解答</summary>

sin θ = √(1/8) ≈ 0.3536，θ ≈ 20.70°。
k 次迭代後機率 = sin²((2k+1)θ)：
- k=1：sin²(62.1°) ≈ 0.781
- k=2：sin²(103.5°) ≈ 0.945
- k=3：sin²(144.9°) ≈ 0.330（轉過頭了）

最佳 k = 2，約等於 (π/4)√8 ≈ 2.22 取整。重點：Grover 不是「越多次越好」，而且永遠只有 √N 等級的次數改善。
</details>

**練習 6（模擬成本）** 用 complex128（16 bytes / 振幅）估算 30 與 40 個 qubit 的 statevector 記憶體需求。

<details><summary>解答</summary>

2³⁰ × 16 B = 16 GiB；2⁴⁰ × 16 B = 16 TiB。每多 1 個 qubit，記憶體翻倍——這也是為何「模擬」與「真機」在 Ch1 談到 Shor 的資源估計時是完全不同的兩件事。
</details>

---

## 4. 延伸閱讀

- Qiskit 文件（circuit、Aer、OpenQASM 3 匯入）：https://quantum.cloud.ibm.com/docs 、https://qiskit.github.io/qiskit-aer/
- OpenQASM 3 規格：https://openqasm.com/
- qiskit-qasm3-import：https://github.com/Qiskit/qiskit-qasm3-import
- M. A. Nielsen & I. L. Chuang, *Quantum Computation and Quantum Information*（第 4、5、6 章：gate、QFT、Grover）。出版社頁面：https://doi.org/10.1017/CBO9780511976667
- L. K. Grover, "A fast quantum mechanical algorithm for database search" (1996)：https://arxiv.org/abs/quant-ph/9605043
- 本章對應程式：https://github.com/dennislee928/QASM/tree/cursor/pqc-study-lab-893e/lab0
- CI run：https://github.com/dennislee928/QASM/actions/runs/47621673085

---

下一章 → [Ch1 Shor 與 Grover：量子電腦到底威脅什麼？](./01-shor-grover.md)
