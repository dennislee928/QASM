# 01-lattice-lwe-lab：格 (Lattice) 與 LWE 基礎練習

## 學習目標

本 lab 透過實作一個教學用的 toy LWE (Learning With Errors) 加密系統，讓你理解：

1. **Lattice（格）** 是什麼：基底向量的整數線性組合，形成高維空間的「格點」
2. **Closest Vector Problem (CVP)** 的直覺：在格中找最近點是困難問題
3. **LWE 問題**：如何用「小誤差」把秘密藏起來

## 參考影片

以下影片提供了本 lab 的理論基礎：

- 🎬 [Lattice-based Cryptography (MIT)](https://www.youtube.com/watch?v=vqY8JJTkRNE) - 格密碼學入門
- 🎬 [Learning With Errors (LWE)](https://www.youtube.com/watch?v=K026C5YaB3A) - LWE 問題詳解
- 🎬 [Lattice Problems: SVP and CVP](https://www.youtube.com/watch?v=37Ri1jpl5p8) - 最短向量與最近向量問題
- 🎬 [Post-Quantum Cryptography](https://www.youtube.com/watch?v=7sp2-W9j2OQ) - 後量子密碼學概觀
- 🎬 [CRYSTALS-Kyber Explained](https://www.youtube.com/watch?v=MBdKvBA5vrw) - ML-KEM 的前身 Kyber 解說

## 數學概念與程式對應

### 1. Lattice（格）是什麼？

**定義**：給定 n 個線性獨立的向量 $\mathbf{b}_1, \mathbf{b}_2, \ldots, \mathbf{b}_n$（稱為基底），格 $\Lambda$ 是所有整數線性組合的集合：

$$\Lambda = \left\{ \sum_{i=1}^{n} z_i \mathbf{b}_i : z_i \in \mathbb{Z} \right\}$$

**直覺**：想像 2D 平面上的方格紙，每個格點都是兩個基底向量的整數倍相加。在更高維度，這形成了一個「晶格」結構。

**為什麼困難**：在高維度中，給定一個任意點，找到格中最近的點（CVP）是 NP-hard 問題。

### 2. LWE (Learning With Errors) 問題

**設定**：
- 秘密向量 $\mathbf{s} \in \mathbb{Z}_q^n$
- 隨機矩陣 $\mathbf{A} \in \mathbb{Z}_q^{m \times n}$
- 小誤差向量 $\mathbf{e} \in \mathbb{Z}_q^m$，每個元素都很小

**公開資訊**：$(\mathbf{A}, \mathbf{b})$，其中 $\mathbf{b} = \mathbf{A} \cdot \mathbf{s} + \mathbf{e} \pmod{q}$

**LWE 問題**：給定 $(\mathbf{A}, \mathbf{b})$，找出 $\mathbf{s}$

**為什麼困難**：如果沒有誤差 $\mathbf{e}$，這只是線性代數（高斯消去法）。但因為有小誤差的「噪音」，無法直接解出 $\mathbf{s}$。

### 3. 程式碼對應影片概念

| 影片概念 | 程式碼位置 | 說明 |
|----------|------------|------|
| 格的維度 n | `Params.N` | 向量空間的維度，本例使用 n=4 便於觀察 |
| 模數 q | `Params.Q` | 所有運算都在 $\mathbb{Z}_q$ 上，本例用質數 q=97 |
| 誤差範圍 | `Params.ErrorBound` | 誤差 e 的範圍，本例 ±2 |
| 秘密向量 s | `SecretKey.S` | 私鑰，隨機生成 |
| 公開矩陣 A | `PublicKey.A` | m×n 矩陣，每行是一個 LWE 樣本 |
| 向量 b = As + e | `PublicKey.B` | 加入誤差的結果 |

### 4. 加密流程（對應 Regev 加密）

```
加密 bit m ∈ {0, 1}:
  1. 隨機選擇樣本子集 S ⊆ {1, ..., m}
  2. u = Σ_{i∈S} A[i] (mod q)      ← 對應程式 Encrypt() 中的 u
  3. v = Σ_{i∈S} b[i] + m·⌊q/2⌋   ← bit=1 時加偏移量
  
  密文：(u, v)
```

**重點**：加密 1 時，v 額外加上 $\lfloor q/2 \rfloor$。這個「偏移」是解密時判斷原始 bit 的關鍵。

### 5. 解密流程

```
解密 (u, v):
  1. w = v - u·s (mod q)
  2. 因為 b ≈ A·s：
     w ≈ Σb[i] - u·s ≈ Σ(A[i]·s + e[i]) - Σ(A[i])·s = Σe[i] + m·⌊q/2⌋
  3. 判斷：
     - 若 w 接近 0 → bit = 0
     - 若 w 接近 q/2 → bit = 1
```

**重點**：誤差夠小時，w 只會落在 0 附近或 q/2 附近，可以正確判斷原始 bit。

## 執行方式

### 本機執行

```bash
cd pqc-study/01-lattice-lwe-lab

# 執行測試
go test -v ./...

# 執行教學演示
go run ./cmd/main.go
```

### CI 執行

GitHub Actions workflow 位於 `.github/workflows/pqc-01-lwe-lab.yml`，會自動執行測試並印出演示結果。

## 檔案結構

```
01-lattice-lwe-lab/
├── README.md           # 本文件
├── go.mod              # Go module 定義
├── lwe.go              # LWE 加密系統實作
├── lwe_test.go         # 單元測試
└── cmd/
    └── main.go         # 教學演示程式
```

## 教學演示輸出範例

執行 `go run ./cmd/main.go` 會看到：

1. 參數設定說明
2. 密鑰生成的詳細輸出
3. 加密 bit=0 的過程
4. 解密的中間計算
5. 加密 bit=1 的過程
6. Round-trip 測試結果
7. LWE 安全性總結

## 注意事項

⚠️ **此實作僅供教學用途**

- 參數設定（n=4, q=97）遠小於實際安全標準
- 真實的 LWE-based 密碼系統（如 ML-KEM）使用 n≥512, q≈3329
- 本實作未包含實際系統所需的安全措施（如 constant-time 實作）

## 延伸閱讀

- [NIST FIPS 203 (ML-KEM)](https://csrc.nist.gov/pubs/fips/203/final) - 基於 Module-LWE 的 KEM 標準
- [Regev's LWE Paper](https://www.cims.nyu.edu/~regev/papers/qcrypto.pdf) - LWE 原始論文
- [Lattice-based Cryptography Survey](https://eprint.iacr.org/2015/938) - 格密碼學綜述
