# ML-DSA (Module-Lattice-Based Digital Signature Algorithm)

## 標準對應

| 標準名稱 | FIPS 204 |
|---------|----------|
| 原名 | CRYSTALS-Dilithium |
| 標準化組織 | NIST |
| 發布日期 | 2024-08-13 |

## 用途

ML-DSA 是一種**數位簽章演算法 (Digital Signature Algorithm)**，用於：
- 軟體/韌體簽章
- 文件簽章
- 憑證簽章（X.509、TLS）
- 程式碼簽章

**典型流程**：
1. 簽署方生成公私鑰對，發布公鑰
2. 簽署方用私鑰簽署訊息，產生簽章
3. 驗證方用公鑰驗證簽章
4. 驗證通過表示訊息未被竄改且來自私鑰持有者

## 數學基礎：Module-LWE

ML-DSA 與 ML-KEM 一樣基於 **Module-LWE** 問題：

- 使用 Fiat-Shamir with Aborts 技術
- 在多項式環 $R_q = \mathbb{Z}_q[X]/(X^n+1)$ 上運算
- 採用 rejection sampling 確保簽章不洩露私鑰資訊

**為什麼安全？**
- Module-LWE 問題的困難性
- 經過多輪密碼學分析，安全性已得到充分驗證
- 是 NIST PQC 競賽中最被廣泛研究的方案之一

## 參數與大小

| 參數集 | 安全等級 | 公鑰大小 | 私鑰大小 | 簽章大小 |
|--------|----------|----------|----------|----------|
| ML-DSA-44 | Level 2 (~128-bit) | 1,312 bytes | 2,560 bytes | 2,420 bytes |
| ML-DSA-65 | Level 3 (~192-bit) | 1,952 bytes | 4,032 bytes | 3,309 bytes |
| ML-DSA-87 | Level 5 (~256-bit) | 2,592 bytes | 4,896 bytes | 4,627 bytes |

**建議**：一般應用使用 ML-DSA-65（Level 3），高安全需求使用 ML-DSA-87（Level 5）。

## 在 CNSA 2.0 的角色

NSA CNSA 2.0 要求：
- **數位簽章**：ML-DSA（主要）或 SLH-DSA（備援）
- **時間線**：2025 年開始遷移，2033 年前完成

ML-DSA 是 CNSA 2.0 中**主要的 lattice-based 簽章演算法**，取代 RSA 和 ECDSA 簽章。

**為什麼有備援？**
- ML-DSA 和 ML-KEM 都基於 lattice 問題
- 若 lattice 問題被攻破，兩者都會失效
- SLH-DSA (hash-based) 提供不同數學基礎的備援

## 與傳統簽章演算法的比較

| | ML-DSA-65 | ECDSA (P-384) | RSA-3072 |
|---|---|---|---|
| 量子安全 | ✓ | ✗ | ✗ |
| 公鑰大小 | 1,952 B | 97 B | 384 B |
| 簽章大小 | 3,309 B | 96 B | 384 B |
| 簽章速度 | 快 | 中等 | 慢 |
| 驗證速度 | 非常快 | 中等 | 快 |
| 標準化 | FIPS 204 | FIPS 186 | FIPS 186 |

**注意**：ML-DSA 的金鑰和簽章大小顯著大於傳統方案，這是 lattice-based 密碼學的特性。

## 參考資料

- [NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final)
- [CRYSTALS-Dilithium 官方網站](https://pq-crystals.org/dilithium/)
