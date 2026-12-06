# PQC Study Lab

後量子密碼學 (Post-Quantum Cryptography) 教學實驗室

## 內容概覽

本實驗室包含三個部分，針對 CTO/工程背景設計，繁體中文講義、技術術語保留英文。

| 部分 | 主題 | 語言 |
|------|------|------|
| [01-lattice-lwe-lab](./01-lattice-lwe-lab/) | 格 (Lattice) 與 LWE 基礎 | Go |
| [02-bitcoin-sha256-experiment](./02-bitcoin-sha256-experiment/) | SHA-256 實驗與比特幣量子威脅分析 | Go + Python |
| [03-nsa-cnsa2-pqc](./03-nsa-cnsa2-pqc/) | NSA CNSA 2.0 PQC 協定 | Go |

## 快速開始

### 本機執行

```bash
# Part 1: LWE Lab
cd pqc-study/01-lattice-lwe-lab
go test -v ./...
go run ./cmd/main.go

# Part 2: SHA-256 Experiment
cd pqc-study/02-bitcoin-sha256-experiment
go test -v ./...
go run ./cmd/main.go --max-bits=20

# Part 2: Toy Shor (Python)
cd pqc-study/02-bitcoin-sha256-experiment/toy_shor
pip install -r requirements.txt
python toy_shor.py

# Part 3: CNSA 2.0 PQC
cd pqc-study/03-nsa-cnsa2-pqc
go mod tidy
go test -v ./...
go run ./cmd/main.go
```

### CI 執行

每個部分都有對應的 GitHub Actions workflow：

- `.github/workflows/pqc-01-lwe-lab.yml`
- `.github/workflows/pqc-02-sha256-experiment.yml`
- `.github/workflows/pqc-03-cnsa2-pqc.yml`

在 push 或 PR 時會自動執行測試和演示。

## 學習路徑

### Part 1：格與 LWE 基礎

- 理解 Lattice（格）是什麼
- 理解 Closest Vector Problem (CVP) 的困難性
- 動手實作 toy LWE 加密系統
- 對應 ML-KEM/ML-DSA 的數學基礎

### Part 2：SHA-256 與量子威脅

- 理解比特幣的密碼學架構
- 實測 SHA-256 brute-force 的指數成本牆
- 理解 Grover 演算法的平方根加速
- 區分 Shor（威脅 ECDSA）vs Grover（影響 SHA-256）
- 誠實分析 2026-12 的「量子破解」傳言

### Part 3：NSA CNSA 2.0 PQC

- 理解 FIPS 203 (ML-KEM)、FIPS 204 (ML-DSA)、FIPS 205 (SLH-DSA)
- 理解 Lattice-based vs Hash-based 的取捨
- 動手測試三個協定的金鑰生成、加密/簽章、驗證
- 比較金鑰和簽章大小

## 技術選擇

| 組件 | 選擇 | 理由 |
|------|------|------|
| Go | 1.22+ | CI 相容性 |
| PQC 函式庫 | cloudflare/circl | FIPS 相容、維護良好 |
| 量子模擬 | Qiskit | 標準量子電路模擬器 |

## 設計約束

1. **語言偏好**：Go 為主，只在量子電路模擬時用 Python
2. **CI 相容**：所有實驗都能在 GitHub Actions ubuntu-latest 執行
3. **誠實數據**：程式自己算出來的才寫，外部事實附來源
4. **無 Secrets**：不依賴任何憑證或付費資源

## 參考資源

- [NIST PQC Standards](https://csrc.nist.gov/projects/post-quantum-cryptography)
- [cloudflare/circl](https://github.com/cloudflare/circl)
- [Qiskit](https://qiskit.org/)
- 各部分的 README 有更詳細的參考連結
