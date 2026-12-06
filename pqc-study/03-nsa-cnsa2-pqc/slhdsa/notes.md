# SLH-DSA (Stateless Hash-Based Digital Signature Algorithm)

## 標準對應

| 標準名稱 | FIPS 205 |
|---------|----------|
| 原名 | SPHINCS+ |
| 標準化組織 | NIST |
| 發布日期 | 2024-08-13 |

## 用途

SLH-DSA 是一種**無狀態雜湊式數位簽章演算法 (Stateless Hash-Based Digital Signature Algorithm)**，用於：
- 軟體/韌體簽章
- 長期存檔文件簽章
- 高安全需求場景的簽章

**「無狀態」是什麼意思？**
- 傳統 hash-based 簽章（如 XMSS）需要追蹤已用的簽章次數
- SLH-DSA 不需要維護狀態，每次簽章互相獨立
- 這大幅簡化了部署和使用

## 數學基礎：Hash Functions

SLH-DSA 完全基於**密碼學雜湊函數**，不依賴 lattice 問題：

- 使用 Merkle tree 結構
- 底層可選 SHA-256 或 SHAKE256
- 安全性完全取決於雜湊函數的抗碰撞性和前像攻擊性

**為什麼安全？**
- Hash functions 的安全性已被研究數十年
- 即使量子電腦，Grover 也只能提供平方根加速
- 保守估計安全性是密碼學界的共識

## 參數與大小

SLH-DSA 有多種參數組合，以 `f` (fast) 和 `s` (small) 區分：
- `f` 變體：簽章快，簽章大
- `s` 變體：簽章慢，簽章小

| 參數集 | 安全等級 | 公鑰大小 | 私鑰大小 | 簽章大小 |
|--------|----------|----------|----------|----------|
| SLH-DSA-SHA2-128s | Level 1 | 32 bytes | 64 bytes | 7,856 bytes |
| SLH-DSA-SHA2-128f | Level 1 | 32 bytes | 64 bytes | 17,088 bytes |
| SLH-DSA-SHA2-192s | Level 3 | 48 bytes | 96 bytes | 16,224 bytes |
| SLH-DSA-SHA2-192f | Level 3 | 48 bytes | 96 bytes | 35,664 bytes |
| SLH-DSA-SHA2-256s | Level 5 | 64 bytes | 128 bytes | 29,792 bytes |
| SLH-DSA-SHA2-256f | Level 5 | 64 bytes | 128 bytes | 49,856 bytes |

**注意**：SLH-DSA 的簽章大小非常大（KB 級），但金鑰很小。

## 在 CNSA 2.0 的角色

NSA CNSA 2.0 要求：
- **數位簽章備援**：SLH-DSA
- **主要簽章**：ML-DSA

**為什麼需要備援？**

```
┌───────────────────────────────────────────────────────────┐
│                   CNSA 2.0 安全策略                        │
├───────────────────────────────────────────────────────────┤
│  主要方案 (Lattice-based)    │  備援方案 (Hash-based)      │
│  ─────────────────────────── │  ─────────────────────────  │
│  ML-KEM (金鑰封裝)           │  （無對應 KEM 標準）         │
│  ML-DSA (數位簽章)           │  SLH-DSA (數位簽章)         │
├───────────────────────────────────────────────────────────┤
│  共同數學基礎：Module-LWE    │  獨立數學基礎：Hash 函數     │
└───────────────────────────────────────────────────────────┘
```

如果未來發現 lattice 問題有弱點：
- ML-KEM 和 ML-DSA 都會受影響
- SLH-DSA 基於完全不同的數學，不受影響
- 可以快速切換到 SLH-DSA 作為簽章方案

這是**密碼學多樣性 (cryptographic diversity)** 的體現。

## 與其他簽章演算法的比較

| | SLH-DSA-SHA2-128s | ML-DSA-44 | ECDSA (P-256) |
|---|---|---|---|
| 量子安全 | ✓ | ✓ | ✗ |
| 數學基礎 | Hash functions | Module-LWE | ECDLP |
| 公鑰大小 | 32 B | 1,312 B | 65 B |
| 簽章大小 | 7,856 B | 2,420 B | 64 B |
| 簽章速度 | 慢 | 快 | 中等 |
| 驗證速度 | 中等 | 快 | 中等 |
| 標準化 | FIPS 205 | FIPS 204 | FIPS 186 |

**選擇建議**：
- 一般應用：優先使用 ML-DSA（速度快、簽章小）
- 備援/高安全需求：使用 SLH-DSA（不同數學基礎）
- 頻寬受限：ML-DSA（簽章小）
- 極長期存檔：SLH-DSA（Hash 安全性最保守）

## 參考資料

- [NIST FIPS 205](https://csrc.nist.gov/pubs/fips/205/final)
- [SPHINCS+ 官方網站](https://sphincs.org/)
