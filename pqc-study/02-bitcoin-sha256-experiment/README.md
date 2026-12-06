# 02-bitcoin-sha256-experiment：SHA-256 實驗與誠實分析

## 學習目標

本 lab 是一個「誠實的實測」，針對「量子電腦破解比特幣」的傳言進行技術分析與實驗驗證。

**核心訊息**：SHA-256 沒有被攻破，也不會因為量子電腦被攻破。

## 內容概覽

### 分析文件

| 文件 | 內容 |
|------|------|
| `ANALYSIS.md` | 2026-12 比特幣價格下跌真相分析，含來源 |
| `VERDICT.md` | 直接回答「破解演算法適合用來破解比特幣嗎？」 |

### Go 實驗

| 實驗 | 內容 |
|------|------|
| 實驗 A | SHA-256 brute-force 成本牆測試 |
| 實驗 B | Grover 演算法理論影響分析 |

### Python/Qiskit 演示

| 檔案 | 內容 |
|------|------|
| `toy_shor/toy_shor.py` | Shor 演算法教學演示（這才是威脅 ECDSA 的機制） |

## 執行方式

### 本機執行

#### Go 實驗

```bash
cd pqc-study/02-bitcoin-sha256-experiment

# 執行測試
go test -v ./...

# 執行完整實驗（約需數分鐘）
go run ./cmd/main.go --max-bits=20 --trials=3

# 只執行 Grover 理論分析（快速）
go run ./cmd/main.go --grover-only

# 輸出 CSV
go run ./cmd/main.go --max-bits=20 --csv=results.csv
```

#### Python Toy Shor

```bash
cd pqc-study/02-bitcoin-sha256-experiment/toy_shor

# 安裝依賴
pip install -r requirements.txt

# 執行演示
python toy_shor.py
```

### CI 執行

GitHub Actions workflow 位於 `.github/workflows/pqc-02-sha256-experiment.yml`，會自動：
1. 執行 Go 測試
2. 執行 SHA-256 brute-force 實驗（max-bits 在 CI 調小以免逾時）
3. 印出成本表與 Grover 分析
4. 安裝 Qiskit 並執行 toy Shor 演示

## 實驗說明

### 實驗 A：SHA-256 Partial Preimage

**目標**：找到一個輸入，使其 SHA-256 hash 有 n 個 leading zero bits。

這模擬了比特幣挖礦的「工作量證明」機制。

**方法**：
1. 對 n = 1 到約 20-28 進行測試
2. 量測找到每個級別所需的平均嘗試次數
3. 用最小平方法擬合 log₂(嘗試次數) vs bits

**預期結果**：
- 每增加 1 bit，成本約 ×2（指數成長）
- slope ≈ 1.0

**外推結論**：
- 完整 256-bit 前像攻擊需要 2^256 次嘗試
- 以全球比特幣算力仍需超過宇宙年齡

### 實驗 B：Grover 理論分析

**計算**：
- 經典 SHA-256 安全性：2^256
- Grover 後安全性：2^128（平方根加速）
- 128-bit 仍然是天文數字

**結論**：
- SHA-256 在量子攻擊下等效約 128-bit 安全性
- 這仍然超過任何實務攻擊能力

### Python Toy Shor

**目的**：演示 Shor 演算法對整數因式分解的攻擊機制。

**重要聲明**：
- 這示範的是對 EC/整數因式分解的攻擊機制
- **不是對 SHA-256 的攻擊**
- 要真的威脅比特幣簽章需要尚不存在的大型容錯量子電腦

## 檔案結構

```
02-bitcoin-sha256-experiment/
├── README.md                    # 本文件
├── ANALYSIS.md                  # 2026-12 事件分析
├── VERDICT.md                   # 最終裁定
├── go.mod                       # Go module
├── sha256_bruteforce.go         # 實驗 A 實作
├── grover_analysis.go           # 實驗 B 實作
├── sha256_bruteforce_test.go    # 單元測試
├── cmd/
│   └── main.go                  # 主程式
└── toy_shor/
    ├── toy_shor.py              # Qiskit 演示
    └── requirements.txt         # Python 依賴
```

## 關鍵結論

1. **SHA-256 沒有被攻破**
   - Brute-force 在物理上不可能
   - Grover 只提供平方根加速，128-bit 仍安全

2. **比特幣的真正量子威脅**
   - 來自 Shor 對 ECDSA 的攻擊
   - 威脅的是「所有權」（簽章），不是挖礦

3. **目前不用恐慌**
   - 威脅 ECDSA 需要約 500,000 物理量子位元以下（估計）
   - 目前量子電腦約 1,000-2,000 物理量子位元
   - 預計 10-15 年內不會有實際威脅

4. **應準備 PQC 遷移**
   - NIST 已發布標準（FIPS 203/204/205）
   - 比特幣社群正在討論升級方案
