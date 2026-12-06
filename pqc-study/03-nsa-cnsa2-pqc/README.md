# 03-nsa-cnsa2-pqc：NSA CNSA 2.0 PQC 協定講義與實作

## 學習目標

本 lab 講解並演示 NSA CNSA 2.0 採用的三個 NIST 後量子密碼學標準：

| NIST 標準 | 原名 | 用途 | 數學基礎 |
|-----------|------|------|----------|
| **FIPS 203** ML-KEM | CRYSTALS-Kyber | 金鑰封裝 (KEM) | Module-LWE (Lattice) |
| **FIPS 204** ML-DSA | CRYSTALS-Dilithium | 數位簽章 (主要) | Module-LWE (Lattice) |
| **FIPS 205** SLH-DSA | SPHINCS+ | 數位簽章 (備援) | Hash-based |

## CNSA 2.0 的設計理念

### 為什麼有「主要」和「備援」簽章？

```
┌───────────────────────────────────────────────────────┐
│                 CNSA 2.0 密碼學架構                    │
├───────────────────────────────────────────────────────┤
│  主要方案 (Lattice-based)   │  備援方案 (Hash-based)  │
│  ─────────────────────────  │  ─────────────────────  │
│  ML-KEM (金鑰封裝)          │  （無對應 KEM 標準）    │
│  ML-DSA (數位簽章)          │  SLH-DSA (數位簽章)    │
├───────────────────────────────────────────────────────┤
│  共同數學基礎：Module-LWE   │  獨立數學基礎：Hash     │
└───────────────────────────────────────────────────────┘
```

**密碼學多樣性 (Cryptographic Diversity)**：
- ML-KEM 和 ML-DSA 都基於 lattice 問題
- 若未來發現 lattice 問題有弱點，兩者都會受影響
- SLH-DSA 基於 hash functions，數學基礎完全不同
- 可作為緊急備援方案

## 大小比較

| 協定 | 公鑰 | 私鑰 | 密文/簽章 | 備註 |
|------|------|------|-----------|------|
| ML-KEM-768 | 1,184 B | 2,400 B | 1,088 B | KEM |
| ML-DSA-65 | 1,952 B | 4,032 B | 3,309 B | 簽章 |
| SLH-DSA-SHA2-128s | 32 B | 64 B | 7,856 B | 簽章 |
| *對比：ECDSA P-256* | *65 B* | *32 B* | *64 B* | *傳統* |

**觀察**：
- PQC 的金鑰和簽章明顯比傳統方案大
- SLH-DSA 金鑰很小，但簽章很大
- 這是量子安全的「代價」，但對現代網路仍可接受

## 執行方式

### 本機執行

```bash
cd pqc-study/03-nsa-cnsa2-pqc

# 下載依賴
go mod tidy

# 執行測試
go test -v ./...

# 執行演示
go run ./cmd/main.go
```

### CI 執行

GitHub Actions workflow 位於 `.github/workflows/pqc-03-cnsa2-pqc.yml`，會自動：
1. 安裝依賴
2. 執行所有測試
3. 執行演示程式並印出大小比較

## 檔案結構

```
03-nsa-cnsa2-pqc/
├── README.md           # 本文件
├── go.mod              # Go module 定義
├── cmd/
│   └── main.go         # 主演示程式
├── mlkem/
│   ├── notes.md        # ML-KEM 講義
│   ├── mlkem_demo.go   # ML-KEM 演示
│   └── mlkem_test.go   # 單元測試
├── mldsa/
│   ├── notes.md        # ML-DSA 講義
│   ├── mldsa_demo.go   # ML-DSA 演示
│   └── mldsa_test.go   # 單元測試
└── slhdsa/
    ├── notes.md        # SLH-DSA 講義
    ├── slhdsa_demo.go  # SLH-DSA 演示
    └── slhdsa_test.go  # 單元測試
```

## 技術選擇

### 為什麼使用 cloudflare/circl？

- **維護良好**：Cloudflare 團隊積極維護
- **FIPS 相容**：實作符合 NIST FIPS 標準
- **Go 生態**：原生 Go 實作，無 CGO 依賴
- **CI 相容**：可在 GitHub Actions ubuntu-latest 上執行

### 版本說明

本 lab 使用 `github.com/cloudflare/circl v1.5.0`，包含：
- `kem/mlkem/mlkem768`：ML-KEM-768 實作
- `sign/mldsa/mldsa65`：ML-DSA-65 實作
- `sign/slhdsa`：SLH-DSA 實作

## CNSA 2.0 遷移時間線

| 階段 | 時間 | 要求 |
|------|------|------|
| 開始採用 | 2025 | 開始在新系統中使用 PQC |
| 金鑰建立遷移 | 2030 | ML-KEM 取代 RSA/ECDH |
| 簽章遷移 | 2033 | ML-DSA/SLH-DSA 取代 RSA/ECDSA |

## 延伸閱讀

- [NIST FIPS 203 (ML-KEM)](https://csrc.nist.gov/pubs/fips/203/final)
- [NIST FIPS 204 (ML-DSA)](https://csrc.nist.gov/pubs/fips/204/final)
- [NIST FIPS 205 (SLH-DSA)](https://csrc.nist.gov/pubs/fips/205/final)
- [NSA CNSA 2.0 Algorithm Guidance](https://media.defense.gov/2022/Sep/07/2003071834/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS_.PDF)
- [cloudflare/circl](https://github.com/cloudflare/circl)
