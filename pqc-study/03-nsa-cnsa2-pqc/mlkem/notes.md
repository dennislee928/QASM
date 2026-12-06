# ML-KEM (Module-Lattice-Based Key-Encapsulation Mechanism)

## 標準對應

| 標準名稱 | FIPS 203 |
|---------|----------|
| 原名 | CRYSTALS-Kyber |
| 標準化組織 | NIST |
| 發布日期 | 2024-08-13 |

## 用途

ML-KEM 是一種**金鑰封裝機制 (Key Encapsulation Mechanism, KEM)**，用於：
- 建立共享秘密金鑰（用於後續對稱加密）
- TLS 1.3 金鑰交換
- 混合加密系統（結合 ECDH）

**典型流程**：
1. 接收方生成公私鑰對，發布公鑰
2. 發送方用公鑰「封裝」(encapsulate) 一個隨機秘密
3. 接收方用私鑰「解封裝」(decapsulate) 得到相同的共享秘密
4. 雙方使用這個共享秘密做對稱加密

## 數學基礎：Module-LWE

ML-KEM 基於 **Module Learning With Errors (Module-LWE)** 問題：

- 是標準 LWE 的「模組化」版本
- 在多項式環 $R_q = \mathbb{Z}_q[X]/(X^n+1)$ 上運算
- 比起純 LWE，提供更好的效率與金鑰大小平衡

**為什麼安全？**
- Module-LWE 被認為可規約到標準的 lattice 困難問題
- 目前沒有已知的量子或古典多項式時間演算法

## 參數與大小

| 參數集 | 安全等級 | 公鑰大小 | 私鑰大小 | 密文大小 | 共享金鑰大小 |
|--------|----------|----------|----------|----------|--------------|
| ML-KEM-512 | Level 1 (128-bit) | 800 bytes | 1,632 bytes | 768 bytes | 32 bytes |
| ML-KEM-768 | Level 3 (192-bit) | 1,184 bytes | 2,400 bytes | 1,088 bytes | 32 bytes |
| ML-KEM-1024 | Level 5 (256-bit) | 1,568 bytes | 3,168 bytes | 1,568 bytes | 32 bytes |

**建議**：一般應用使用 ML-KEM-768（Level 3），需要最高安全性時使用 ML-KEM-1024（Level 5）。

## 在 CNSA 2.0 的角色

NSA CNSA 2.0 要求：
- **金鑰建立**：ML-KEM（或 ML-KEM + ECDH 混合）
- **時間線**：2025 年開始遷移，2030 年前完成

ML-KEM 是 CNSA 2.0 中**唯一的 lattice-based KEM**，負責取代 RSA 金鑰交換和 ECDH。

## 與傳統 KEM 的比較

| | ML-KEM-768 | ECDH (P-384) | RSA-3072 |
|---|---|---|---|
| 量子安全 | ✓ | ✗ | ✗ |
| 公鑰大小 | 1,184 B | 97 B | 384 B |
| 效能 | 快 | 中等 | 慢 |
| 標準化 | FIPS 203 | FIPS 186 | FIPS 186 |

## 參考資料

- [NIST FIPS 203](https://csrc.nist.gov/pubs/fips/203/final)
- [CRYSTALS-Kyber 官方網站](https://pq-crystals.org/kyber/)
