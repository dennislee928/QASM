# Ch3 三種 NIST 標準演算法：ML-KEM-768、ML-DSA-65、SLH-DSA（與 CNSA 2.0 遷移）

> 系列：PQC-study 講義 · 第 3 章 / 共 5 章
> 對應程式：`pqc-study/03-nsa-cnsa2-pqc/`（Go，使用 `cloudflare/circl` v1.6.5）
> 本章把 Ch2 的格數學落地成「真的能部署」的標準，並修正 repo 中關於 CNSA 2.0 的幾處不精確敘述。

---

## 學習目標

1. 說出 FIPS 203 / 204 / 205 各自標準化了什麼（KEM vs 簽章）、原名、數學基礎。
2. 用「KEM 不是加密、也不是簽章」的觀點，解釋 ML-KEM 在 TLS 等協定中扮演的角色，以及為什麼還需要簽章。
3. 從參數**推導**出 ML-KEM-768、ML-DSA-65、SLH-DSA-SHA2-128s 的金鑰與密文／簽章大小，並和 CI 實測值對照。
4. 比較 lattice-based（ML-KEM/ML-DSA）與 hash-based（SLH-DSA、LMS/XMSS）的取捨：大小、速度、安全假設、state 管理。
5. 正確描述 **NSA CNSA 2.0** 的演算法要求（ML-KEM-1024、ML-DSA-87、LMS/XMSS）與時程，並正確引用 2026-12-02 的 NSA advisory 與相關聲明。
6. 能為一個系統寫出最小可行的 PQC 遷移步驟（inventory → 風險 → hybrid → crypto-agility）。

## 前置知識

- Ch1：Shor 攻破 RSA/ECC，Grover 只讓對稱與 hash 位元減半。
- Ch2：LWE、Module-LWE、雜訊與解密失敗。
- 基本密碼協定概念：key exchange、digital signature、Merkle tree、hash function 的 preimage / collision resistance。

---

## 1. 概念講解

### 1.1 總覽：三個標準、兩類用途、兩種數學

NIST 在 2024-08-13 發布三份最終標準：

| 標準 | 名稱 | 原名 | 用途 | 數學基礎 |
|---|---|---|---|---|
| [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) | ML-KEM | CRYSTALS-Kyber | Key Encapsulation Mechanism | Module-LWE（structured lattice） |
| [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) | ML-DSA | CRYSTALS-Dilithium | Digital Signature | Module-LWE + Module-SIS（structured lattice） |
| [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) | SLH-DSA | SPHINCS+ | Digital Signature | 只依賴 hash function |

另外，**stateful** hash-based 簽章 LMS 與 XMSS 早在 2020-10 由 [NIST SP 800-208](https://csrc.nist.gov/pubs/sp/800/208/final) 核准，CNSA 2.0 指定它們用於軟體／韌體簽章（§1.6）。

**NIST 安全分類 (security category)** 以「至少和破解某個對稱原語一樣難」定義：Category 1 ≈ AES-128 金鑰搜尋、3 ≈ AES-192、5 ≈ AES-256（[NIST PQC FAQ](https://csrc.nist.gov/projects/post-quantum-cryptography/faqs)）。ML-KEM-768 與 ML-DSA-65 屬 Category 3；SLH-DSA-SHA2-128s 屬 Category 1。

### 1.2 ML-KEM（FIPS 203）：KEM 是什麼、為什麼這樣設計

**KEM 三個操作**：
- `KeyGen() → (ek, dk)`：encapsulation key（公開）與 decapsulation key（私密）。
- `Encaps(ek) → (K, c)`：發送方產生一個隨機的 32-byte 共享秘密 K，並輸出密文 c。
- `Decaps(dk, c) → K`：接收方從 c 還原同一個 K。

之後雙方用 K（經 KDF）做 AES-GCM 等對稱加密。KEM **不提供身份驗證**——中間人可以自己做一次 Encaps。所以 TLS 仍需要簽章（目前多半是 ECDSA/RSA 憑證，未來換成 ML-DSA 等）。這也是為何「先遷 KEM、再遷簽章」：KEM 防的是 **harvest-now-decrypt-later**（現在錄下密文、未來用 CRQC 解），簽章的威脅則要等 CRQC 真的出現才能即時偽造。

**從 Ch2 到 ML-KEM**：
- 把 Ch2 toy 中的「Z_q 向量」換成 R_q = Z_q[X]/(X²⁵⁶ + 1) 中的多項式向量，q = 3329；ML-KEM-768 用 k = 3 個多項式（模組秩），總維度 k·n = 768。
- 秘密與雜訊取自 centered binomial distribution（很小的整數）。
- Toy 版一次加密 1 bit（加 ⌊q/2⌋）；ML-KEM 一次把 256 bit 編碼進一個多項式的係數，原理相同：bit 1 ↦ 約 q/2，解密時看係數靠近 0 還是 q/2。
- **壓縮 (compression)**：密文係數只保留高位（d_u、d_v 個 bit），以小量額外雜訊換取大幅縮小密文。
- **Fujisaki–Okamoto (FO) transform**：把「IND-CPA 的公鑰加密」包成 **IND-CCA2 的 KEM**——Decaps 會重新加密並比對密文，不一致時回傳由秘密值導出的偽隨機 K（implicit rejection），防止攻擊者用「故意做壞的密文」探測私鑰。

**大小推導（FIPS 203 的公式）**：
- ek = 384·k + 32 bytes（k 個多項式 × 256 係數 × 12 bit ÷ 8，再加 32-byte seed ρ，A 由 ρ 展開，不用傳整個矩陣）
- dk = 768·k + 96 bytes
- c = 32·(d_u·k + d_v) bytes

ML-KEM-768（k = 3, d_u = 10, d_v = 4）：ek = 1,184、dk = 2,400、c = 32·(30 + 4) = 1,088 bytes，共享秘密 32 bytes。

### 1.3 ML-DSA（FIPS 204）：Fiat–Shamir with Aborts

ML-DSA 的骨架是「身分識別協定 + Fiat–Shamir」：

1. 簽署者選短的遮罩向量 y，送出承諾 w = A·y 的高位。
2. Challenge c = H(承諾 ‖ 訊息)（Fiat–Shamir：用 hash 取代驗證者的隨機挑戰），c 是係數只有 0、±1 的稀疏多項式。
3. 回應 z = y + c·s₁（s₁ 是短的秘密）。
4. **Abort（rejection sampling）**：如果 z 太大、或某些量會洩漏 s₁ 的資訊，就丟掉重來。這讓 z 的分布與 s₁ 無關——這是「with aborts」的意思，也是簽章時間不固定的原因。
5. 驗證者檢查 z 足夠短，且由 A·z − c·t 重算的高位與 c 一致。

安全性依賴 Module-LWE（公鑰 t = A·s₁ + s₂ 看起來隨機）與 Module-SIS（找不到短向量偽造 z）。

**大小推導**：公鑰 = 32 + 320·k bytes（t₁ 每係數 10 bit）。ML-DSA-65 的 k = 6 → 1,952 bytes。簽章 = λ/4 + ℓ·32·(1 + log₂γ₁) + ω + k，ML-DSA-65 的 λ = 192、ℓ = 5、γ₁ = 2¹⁹、ω = 55、k = 6 → 48 + 3,200 + 55 + 6 = **3,309** bytes。私鑰 4,032 bytes。

FIPS 204 同時定義 hedged（加隨機數）與 deterministic 兩種簽章模式；lab 中 `mldsa65.SignTo(sk, message, nil, false, signature)` 的第 4 個參數 `false` 代表不使用 randomized 模式。

### 1.4 SLH-DSA（FIPS 205）：只相信 hash

SLH-DSA 的安全性只依賴 hash function（SHA-2 或 SHAKE）的性質，**完全不依賴格問題**。結構由下而上：

1. **WOTS+（Winternitz one-time signature）**：用 hash chain 簽一則訊息，**同一把 key 只能簽一次**。
2. **XMSS tree**：用 Merkle tree 把 2^{h'} 個 WOTS+ 公鑰聚合成一個 root。
3. **Hypertree**：d 層 XMSS 樹疊起來，上層簽下層的 root，總高度 h。
4. **FORS（Forest of Random Subsets）**：few-time signature，直接簽訊息摘要；簽章時用訊息決定的「偽隨機索引」挑選 hypertree 底部的葉子。

為什麼「stateless」？因為葉子索引由訊息與隨機值決定，而 h 很大（128s 中 h = 63），重複選到同一片葉子的機率可忽略，而且 FORS 本來就容忍少量重複。相對地，**LMS / XMSS 是 stateful**：簽署方必須可靠地記錄「下一個未使用的葉子」，備份還原或多台機器共用金鑰時若重用 state，安全性會崩潰。

**大小推導（SLH-DSA-SHA2-128s，n = 16、h = 63、d = 7、a = 12、k = 14、w = 16 → len = 35）**：
簽章 = n·(1 + k·(1 + a) + h + d·len) = 16·(1 + 182 + 63 + 245) = 16·491 = **7,856** bytes。
公鑰 = 2n = 32 bytes、私鑰 = 4n = 64 bytes。`s`（small）變體簽章較小但簽章很慢；`f`（fast）變體反之。

### 1.5 大小比較與取捨（數字來自 CI 實測）

| 演算法 | 公鑰 | 私鑰 | 密文 / 簽章 | NIST 類別 | 數學 |
|---|---|---|---|---|---|
| ML-KEM-768 | 1,184 B | 2,400 B | 1,088 B（密文） | 3 | Module-LWE |
| ML-DSA-65 | 1,952 B | 4,032 B | 3,309 B（簽章） | 3 | Module-LWE/SIS |
| SLH-DSA-SHA2-128s | 32 B | 64 B | 7,856 B（簽章） | 1 | Hash |
| *ECDSA P-256（傳統，對照）* | *65 B（未壓縮）* | *32 B* | *64 B* | — | ECDLP（Shor 可破） |

觀察：
- Lattice 方案金鑰與密文／簽章是 KB 級，比 ECC 大一到兩個數量級，但運算很快。
- SLH-DSA 金鑰極小、簽章大且簽章慢，換來**最保守的安全假設**。
- 這正是 **cryptographic diversity**：ML-KEM 與 ML-DSA 同屬 structured lattice，若格問題出現實質突破會一起受影響；hash-based 簽章提供數學上獨立的備援。2026-11 CIRG 也建議「hybrids that combine schemes based on different mathematical foundations」並請 NIST 標準化更多樣的設計（見 [CIRG 初步評估](https://cirg.org/statements/1/)）。

### 1.6 CNSA 2.0：正確版本（修正 repo 敘述）

repo `03-nsa-cnsa2-pqc/README.md` 與 notes 把本 lab 描述為「NSA CNSA 2.0 採用的三個標準」，並稱 SLH-DSA 是 CNSA 2.0 的「備援簽章」。這需要修正：

| 用途 | **CNSA 2.0 實際要求** | 本 lab 示範的 |
|---|---|---|
| Key establishment | **ML-KEM-1024**（所有機密等級） | ML-KEM-768 |
| 一般數位簽章 | **ML-DSA-87**（**亦可用於韌體簽章**） | ML-DSA-65 |
| 軟體／韌體簽章 | **LMS 或 XMSS**（SP 800-208，stateful，**允許**，NSA 偏好用於長壽命簽章）；**只准單樹，HSS／XMSS^MT 不允許**；NSA 推薦 LMS SHA-256/192 | SLH-DSA-SHA2-128s（**不在** CNSA 2.0 清單；FAQ：「not part of CNSA and is not approved for any use in NSS」） |
| 對稱加密 | AES-256 | — |
| Hash | SHA-384 或 SHA-512 | — |

來源：[NSA CNSA 2.0 Algorithms (2025-05 重新上架)](https://media.defense.gov/2025/May/30/2003728741/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS.PDF)、[NSA CNSA 2.0 FAQ v2.2](https://www.nsa.gov/Portals/75/documents/CNSA%20Suite%20documents%2009-2026/CSI_CNSA_2.0_FAQ_.pdf)（2022 版以 CRYSTALS-Kyber／Dilithium 的 Level V 參數表述，FIPS 發布後即對應 ML-KEM-1024／ML-DSA-87）；VentureBeat 2026-12-02 報導亦指出 NSA advisory 將兩者列為 ML-KEM-1024 與 ML-DSA-87（[VentureBeat](https://venturebeat.com/security/nsa-cites-ai-discoveries-in-encryption-warning-as-a-cryptographer-says-the-threat-may-not-require-quantum-computers)）。

所以本 lab 的正確定位是：「**NIST FIPS 203/204/205 的入門示範**」，用 Category 3 / Category 1 參數；**不是** CNSA 2.0 合規實作。要對齊 CNSA 2.0，可把 `mlkem768` 換成 `mlkem1024`、`mldsa65` 換成 `mldsa87`（circl 皆有提供），韌體簽章另行評估 LMS/XMSS。

**時程**（三層，請區分適用對象）：

| 適用對象 | 來源 | 時程 |
|---|---|---|
| **NSS（CNSSP 15）** | NSA CNSA 2.0 FAQ v2.2 | 2027-01-01 新採購須支援；**最遲於 2030-12-31 前**淘汰無法支援者；**最遲於 2031-12-31 前** CNSA 2.0 為強制使用；NSM-10 目標 2035 |
| **non-NSS 聯邦（EO 14412）** | [EO 14412（2026-06-22）](https://www.whitehouse.gov/presidential-actions/2026/06/securing-the-nation-against-advanced-cryptographic-attacks/) | HVA 與 high impact systems **2030-12-31** 前完成 PQC key establishment、**2031-12-31** 前完成 PQC digital signatures；FAR Council 須提案要求 covered contractors 2030-12-31 前符合 FIPS |
| **CNSA 2.0 設備類別** | 2022 advisory | 軟體／韌體簽章與傳統網路設備 2030 前 exclusively use；瀏覽器／伺服器／雲端、作業系統 2033 |

repo README 的「2025 開始、2030 金鑰建立、2033 簽章」表格是對 2022 advisory 的簡化，與上述類別別時程並不完全一致，請以本節為準。NSA 12/2 advisory 本身沒有新期限，不等於聯邦沒有期限。

### 1.7 2026-12 的事件：怎麼正確描述

- **2026-12-02 NSA advisory**：NSA 建議 **National Security Systems** 的擁有者、營運者與供應商「immediately accelerate」PQC 遷移，理由是前沿 AI（官方用語 SI）公司負責任揭露了影響部分現用密碼系統的發現；advisory《Immediate Actions to Push Toward Post-Quantum》列出六項行動，**未設定新期限**（[NSA 新聞稿](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)、[VentureBeat](https://venturebeat.com/security/nsa-cites-ai-discoveries-in-encryption-warning-as-a-cryptographer-says-the-threat-may-not-require-quantum-computers)）。
- **同日 NSA／CISA／ONCD 聯合聲明**：「recent SI advances **do not present an immediate and widespread threat** to that cryptography」（[Breaking Defense](https://breakingdefense.com/2026/12/nsa-urges-immediate-shift-to-post-quantum-encryption-for-national-security-systems/)）。
- **2026-12-05 OpenAI 與 Anthropic 聯合聲明**：雙方研究者在測試未發布模型時**各自**發現部分保護網路的密碼學存在弱點；這些發現**不影響 NIST 的後量子標準**，也不是對大眾的立即威脅；與 Anthropic 先前的 lattice 論文無關；兩家將自身系統遷移提前到 2027 上半年（[OpenAI 聲明](https://openai.com/index/joint-statement-recent-advances-cryptography/)）。**具體受影響的演算法與方法均未公開。**
- VentureBeat 報導 advisory 將 P-384、P-521 以外的橢圓曲線列為未核准；hol.org 的整理強調 advisory 列出的是「未被 CNSA 核准」的演算法，**並未宣稱它們已被攻破**（[hol.org](https://hol.org/blog/nsa-post-quantum-advisory)）。Filippo Valsorda 推測威脅可能不需要量子電腦，NSA 未證實（VentureBeat）。

教學上的結論：**PQC 遷移的理由同時來自 CRQC 與尚未公開細節的新密碼分析；NIST PQC 標準目前仍被官方與業界評估為安全；沒有任何公開證據顯示特定演算法已被實際攻破。**

### 1.8 遷移實務：最小可行步驟

綜合 NSA advisory 的行動清單（[NSA 新聞稿](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/)）與 [NIST IR 8547 final（2026-10-27）](https://csrc.nist.gov/pubs/ir/8547/final)（將量子脆弱 public-key 演算法定為 2030 後 deprecated、2035 後 disallowed；不改變 EO 14412 的較早期限；NIST 又於 12/3 表示將發布更積極的 deprecation 時程）：

1. **Inventory**：盤點 TLS、SSH、IPsec、PKI、code signing、韌體驗證、身分憑證中用到的 public-key 演算法、產品、版本與負責人。
2. **風險排序**：資料保密期長（HNDL 風險高）與難以更新的 hardware root of trust 優先。
3. **先上 hybrid KEM**：例如 TLS 1.3 的 X25519MLKEM768，在古典與 PQ 任一方安全時整體仍安全。（注意：這是 PQ，但不是 CNSA 2.0 參數。）
4. **簽章與 PKI**：規劃 ML-DSA 憑證鏈；韌體簽章評估 LMS/XMSS（state 管理）或 SLH-DSA。
5. **Crypto-agility**：演算法可設定、可替換；預留 CPU／記憶體／封包大小（PQ 金鑰與簽章大很多）。

---

## 2. 對應 Lab 與如何跑：`03-nsa-cnsa2-pqc`

### 2.1 程式結構

| 路徑 | 內容 |
|---|---|
| `mlkem/mlkem_demo.go` | `mlkem768.GenerateKeyPair` → `EncapsulateTo` → `DecapsulateTo`，比對兩端共享秘密 |
| `mldsa/mldsa_demo.go` | `mldsa65.GenerateKey` → `SignTo` → `Verify`，並示範竄改訊息後驗證失敗 |
| `slhdsa/slhdsa_demo.go` | `slhdsa.GenerateKey(rand.Reader, slhdsa.SHA2_128s)` → `SignRandomized` → `Verify`，含竄改測試 |
| `*/notes.md` | 各演算法講義（注意：CNSA 2.0 段落請以本章 §1.6 為準） |
| `cmd/main.go` | 依序跑三個 demo 並印大小比較表 |

依賴：`go.mod` 宣告 `go 1.25.0`、`github.com/cloudflare/circl v1.6.5`。（README 寫 v1.5.0，與 go.mod 不一致；CI 實際下載 v1.6.5。）

### 2.2 執行

```bash
cd pqc-study/03-nsa-cnsa2-pqc
go mod tidy
go test -v ./...
go run ./cmd/main.go
```

### 2.3 CI 實際輸出（附 run 連結）

來源：[PQC Part 3 - CNSA 2.0 PQC run 47619946265](https://github.com/dennislee928/QASM/actions/runs/47619946265)（2026-12-06 14:50 Asia/Taipei，go1.25.14 linux/amd64）。所有測試（KeyGeneration、EncapsulateDecapsulate、SignVerify、TamperDetection、MultipleKeyPairs、Sizes）PASS。節錄：

```
ML-KEM-768   公鑰 1184 / 私鑰 2400 / 密文 1088 / 共享秘密 32 bytes
             共享秘密前 16 bytes（封裝端 = 解封裝端）一致
ML-DSA-65    公鑰 1952 / 私鑰 4032 / 簽章 3309 bytes
SLH-DSA-SHA2-128s  公鑰 32 / 私鑰 64 / 簽章 7856 bytes (7.67 KB)
```

（CI log 中印出的共享秘密與簽章 hex 前綴是一次性的隨機值，本講義不轉載；任何真實金鑰材料在文件中一律以 `***` 表示。）

CI 中 SLH-DSA 的 `TestSignVerify` 耗時約 0.99 s，而 ML-DSA 的對應測試顯示 0.00 s——直觀呈現「`s` 變體簽章很慢」。

---

## 3. 練習題（附解答）

**練習 1（ML-KEM 大小推導）** 用 §1.2 的公式推導 ML-KEM-1024（k = 4、d_u = 11、d_v = 5）的 ek、dk、密文大小。

<details><summary>解答</summary>

ek = 384·4 + 32 = 1,568 bytes；dk = 768·4 + 96 = 3,168 bytes；c = 32·(11·4 + 5) = 32·49 = 1,568 bytes。與 `mlkem/notes.md` 表格一致。這是 CNSA 2.0 要求的參數集。
</details>

**練習 2（ML-DSA 公鑰）** 為什麼 ML-DSA 公鑰是 32 + 320·k bytes？ML-DSA-87（k = 8）是多少？

<details><summary>解答</summary>

公鑰 = 32-byte seed ρ（展開出矩陣 A）+ t₁。t₁ 有 k 個多項式、每個 256 係數、每係數 10 bit：k·256·10/8 = 320·k bytes。ML-DSA-87：32 + 2,560 = 2,592 bytes。
</details>

**練習 3（SLH-DSA 簽章大小）** 驗證 SLH-DSA-SHA2-128s 的簽章為 7,856 bytes，並指出四個組成部分各佔多少。

<details><summary>解答</summary>

n = 16 bytes。
- 隨機值 R：1·n = 16
- FORS 簽章：k·(1 + a)·n = 14·13·16 = 2,912（每棵樹 1 個秘密值 + a 個 authentication path 節點）
- Hypertree 中 d 層 WOTS+ 簽章：d·len·n = 7·35·16 = 3,920
- Hypertree 的 authentication path：h·n = 63·16 = 1,008
總和 16 + 2,912 + 3,920 + 1,008 = 7,856 ✓。
</details>

**練習 4（頻寬估算）** TLS 1.3 若從純 X25519（雙方各送 32 bytes）改為 hybrid X25519MLKEM768，ClientHello 與 ServerHello 的 key share 各增加多少 bytes？

<details><summary>解答</summary>

Client 送 X25519 公鑰 32 + ML-KEM-768 ek 1,184 = 1,216 bytes（增加 1,184）。
Server 送 X25519 公鑰 32 + ML-KEM-768 密文 1,088 = 1,120 bytes（增加 1,088）。
合計多約 2.3 KB，對多數網路可接受，但可能讓 ClientHello 超過單一 TCP/QUIC 封包，需注意中介設備相容性。
</details>

**練習 5（選型）** 某 IoT 廠商要為裝置韌體更新設計簽章，裝置要在現場服役 15 年、簽章伺服器有 HSM。若要對齊 CNSA 2.0 應選什麼？若不受 CNSA 約束、又擔心 state 管理，有什麼替代？

<details><summary>解答</summary>

CNSA 2.0：**LMS 或 XMSS（允許）或 ML-DSA-87**；**只准單樹，HSS／XMSS^MT 不允許**；NSA 推薦 LMS SHA-256/192 用於長壽命簽章。若選 LMS/XMSS，必須在 HSM 中嚴格管理 state（每個葉子只能用一次、禁止從備份還原後重複簽章），並預估總簽章次數以決定樹高。
不受 CNSA 約束時：SLH-DSA 免 state 管理，代價是 KB 級簽章與較慢的簽章速度（韌體簽章頻率低，通常可接受）；**但在 NSS 內 SLH-DSA 不被核准**（FAQ：「not part of CNSA and is not approved for any use in NSS」）。ML-DSA 也是選項，但與 KEM 同屬 lattice，缺乏數學多樣性。韌體 root of trust 難以更新，NSA advisory 特別要求優先處理。
</details>

**練習 6（概念題）** 判斷對錯：(a)「ML-KEM 可以直接取代 ECDSA 憑證」；(b)「2026-12-02 NSA 要求所有聯邦機構在限期內完成遷移」；(c)「OpenAI 與 Anthropic 證實 ECDSA 已被攻破」。

<details><summary>解答</summary>

(a) 錯。ML-KEM 是 KEM，只能建立共享秘密，不能簽章；ECDSA 憑證要換成 ML-DSA（或 SLH-DSA / LMS / XMSS）等簽章演算法。
(b) 錯。12/2 NSA advisory 本身對象是 National Security Systems，**沒有新期限**；**NSS 依 CNSSP 15（2027／2030／2031），其餘聯邦系統依 EO 14412（2030／2031）**。聲明說的是「這些進展不構成立即且廣泛的威脅」，不是「沒有任何期限」。
(c) 錯。聯合聲明只說各自發現「部分」網路密碼學的弱點、不影響 NIST PQC 標準；未公開具體演算法。正確描述是「無公開證據，細節未揭露」。
</details>

---

## 4. 延伸閱讀

- FIPS 203 ML-KEM：https://csrc.nist.gov/pubs/fips/203/final
- FIPS 204 ML-DSA：https://csrc.nist.gov/pubs/fips/204/final
- FIPS 205 SLH-DSA：https://csrc.nist.gov/pubs/fips/205/final
- NIST SP 800-208（LMS／XMSS）：https://csrc.nist.gov/pubs/sp/800/208/final
- NIST IR 8547 final（量子脆弱演算法的過渡時程）：https://csrc.nist.gov/pubs/ir/8547/final
- NSA CNSA 2.0 Algorithms：https://media.defense.gov/2025/May/30/2003728741/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS.PDF
- NSA CNSA 2.0 FAQ v2.2：https://www.nsa.gov/Portals/75/documents/CNSA%20Suite%20documents%2009-2026/CSI_CNSA_2.0_FAQ_.pdf
- NSA 2026-12-02 新聞稿：https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/
- NSA/CISA/ONCD 聲明報導（Breaking Defense）：https://breakingdefense.com/2026/12/nsa-urges-immediate-shift-to-post-quantum-encryption-for-national-security-systems/
- OpenAI × Anthropic 聯合聲明（2026-12-05）：https://openai.com/index/joint-statement-recent-advances-cryptography/
- CIRG 初步評估：https://cirg.org/statements/1/
- cloudflare/circl：https://github.com/cloudflare/circl
- CRYSTALS（Kyber / Dilithium）：https://pq-crystals.org/ ・ SPHINCS+：https://sphincs.org/
- CI run：https://github.com/dennislee928/QASM/actions/runs/47619946265

---

← 上一章 [Ch2 格與 LWE](./02-lattice-lwe.md) ・ 下一章 → [Ch4 比特幣案例](./04-bitcoin-sha256.md)
