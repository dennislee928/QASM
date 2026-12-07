# PQC-study 講義總綱：從量子電路到後量子遷移

> Repo：[dennislee928/QASM](https://github.com/dennislee928/QASM)，lab 分支 [`cursor/pqc-study-lab-893e`](https://github.com/dennislee928/QASM/tree/cursor/pqc-study-lab-893e)
> 語言：繁體中文，技術術語保留 English。對象：具工程背景、想「真的理解」量子威脅與 PQC 的讀者（CTO／資深工程師）。
> 撰寫日期：2026-12-06（Asia/Taipei）。所有外部事實附來源；CI 數字皆附 run 連結。

---

## 一句話主線

量子電腦（Shor）會攻破今天的 public-key 密碼（RSA、ECC，包括 Bitcoin 的 ECDSA／Schnorr）；Grover 只會削弱 hash 與對稱密碼。所以我們要把 public-key 換成以格 (lattice) 與 hash 為基礎的 NIST PQC 標準——而 2026-12 的新聞，**沒有任何公開證據**顯示 Bitcoin 的 SHA-256 或 NIST PQC 標準已被攻破；部分被揭露的弱點細節未公開。

---

## 章節地圖

| 章 | 檔案 | 主題 | 對應 lab / 程式 | 一句話摘要 |
|---|---|---|---|---|
| Ch0 | [00-quantum-basics.md](./00-quantum-basics.md) | 量子位元與電路基礎 | `lab0/`（Bell、GHZ、QFT、Grover；Qiskit Aer） | 用 state vector 手算 Bell/GHZ/QFT/Grover，並理解為何 CI 用 TV distance 而非 exact counts。 |
| Ch1 | [01-shor-grover.md](./01-shor-grover.md) | Shor 與 Grover 演算法 | `02-…/toy_shor/`、`grover_analysis.go`、`lab0/circuits/{grover,qft}.qasm` | Shor 攻破非對稱密碼（RSA/ECDSA），Grover 只給對稱／hash √ 加速——削弱 ≠ 攻破。 |
| Ch2 | [02-lattice-lwe.md](./02-lattice-lwe.md) | 格與 LWE | `pqc-study/01-lattice-lwe-lab/`（Go toy LWE） | good vs bad basis、CVP/BDD、加噪為何讓線性代數失效，並推導 toy LWE 的解密正確條件。 |
| Ch3 | [03-nist-pqc-standards.md](./03-nist-pqc-standards.md) | ML-KEM-768／ML-DSA-65／SLH-DSA 與 CNSA 2.0 | `pqc-study/03-nsa-cnsa2-pqc/`（cloudflare/circl） | 從參數推導三個 FIPS 標準的大小與設計，並修正 CNSA 2.0 實際要求（ML-KEM-1024、ML-DSA-87、LMS/XMSS）。 |
| Ch4 | [04-bitcoin-sha256.md](./04-bitcoin-sha256.md) | 比特幣案例：SHA-256 誠實實驗與量子威脅 | `pqc-study/02-bitcoin-sha256-experiment/` | 用 CI 實測數據看指數成本牆，用理論值算正確年數，並以修正後事實重寫 VERDICT。 |

每章固定結構：**學習目標 → 前置知識 → 概念講解 → 對應 lab 與如何跑 → 練習題（附解答）→ 延伸閱讀**。

---

## 依賴關係

```
Ch0 量子電路基礎
  │  (QFT、Grover 振幅放大)
  ▼
Ch1 Shor & Grover ──────────────┐
  │  (為何要換 public-key)        │ (Shor 攻 ECDSA、Grover 攻 SHA-256)
  ▼                              │
Ch2 格與 LWE                      │
  │  (Module-LWE)                 │
  ▼                              ▼
Ch3 NIST PQC 標準 ───────────▶ Ch4 比特幣案例（總結：把前四章用在一個真實事件上）
```

## 建議學習路徑

| 路徑 | 對象 | 順序 | 預估時間 |
|---|---|---|---|
| **完整路徑**（推薦） | 想打好基礎的工程師 | Ch0 → Ch1 → Ch2 → Ch3 → Ch4，每章跑完 lab、做完練習 | 約 5 個半天 |
| **決策者快速路徑** | 需要對團隊說明「比特幣／PQC 到底怎麼了」 | Ch1 §1.1、§1.5–1.7 → Ch4 §1.1、§1.5、§1.8–1.9 → Ch3 §1.6–1.8 | 約 1.5 小時 |
| **密碼工程路徑** | 要動手遷移系統 | Ch2 → Ch3（含練習 1–5）→ Ch1 §1.4–1.6 | 約 1 天 |
| **視覺化／前端路徑**（r3f） | 要做互動教材 | Ch2 §1.2–1.3、§2.5（視覺化場景與數字）→ Ch0 §1.6–1.7 | 約半天 |

> ⚠️ **r3f 視覺化警告**：n≤3 為 toy 示意，實際安全性來自高維，非真實參數；educational demo, not production crypto.

## 全系列共用的「事實紀律」

本講義採用 fact-check 後的事實（來源：box 上 `docs/fact-check-quantum-bitcoin.md`、`docs/factcheck-ANALYSIS-VERDICT-2026-12-06.md`，並逐條回到原始來源複核）。repo 內 `ANALYSIS.md`／`VERDICT.md` 與部分程式輸出有錯，**請以講義為準**：

1. **P=BQP** 意指「古典電腦能有效解量子電腦能解的問題」，不是「量子電腦能高效解 NP」。
2. **NSA 2026-12-02 advisory** 對象是 National Security Systems、未訂新期限；同日 NSA/CISA/ONCD 聲明這些進展「do not present an immediate and widespread threat」。**non-NSS 聯邦系統另有 EO 14412（2026-06-22）**：HVA 與 high impact systems 於 **2030-12-31** 前完成 PQC key establishment、**2031-12-31** 前完成 PQC digital signatures；NSS 被排除（[EO 14412](https://www.whitehouse.gov/presidential-actions/2026/06/securing-the-nation-against-advanced-cryptographic-attacks/)）。
3. **2026-12-05 OpenAI × Anthropic 聯合聲明**：各自發現部分網路密碼學弱點，不影響 NIST PQC 標準。ECDSA 是否被破解：**無公開證據，細節未揭露**（不寫死「否」）。
4. **Qubit 估計**：superconducting 現況約 1,000–2,000 物理 qubit；neutral-atom（Oratomic／Caltech）約 1–2.6 萬物理 qubit、數天至數年（arXiv:2603.28627）；Google 2026-03 估「少於 50 萬物理 qubit」（arXiv:2603.28846）。
5. **時間表**：「10–15 年是主流看法」無來源，不採用；目前無公開共識。
6. **數字**：500 EH/s 窮舉 2²⁵⁶ ≈ 7.3 × 10⁴⁸ 年（≈ 宇宙年齡 5.3 × 10³⁸ 倍）；Grover ≈ 1.08 × 10²² 年。擬合外推（slope ≈ 1.0277）只示範「每多 1 bit 成本翻倍」。
7. **實驗數據**：引用 CI 數字一律附 run 連結；CI 設定 `--max-bits=16 --trials=2`，每點只跑 2 次、雜訊大。理論值表只能標「示意」。
8. **定調**：沒有任何公開演算法攻破 Bitcoin；真正威脅是 Shor 對 secp256k1 上 ECDSA／Schnorr，不是 SHA-256。削弱 ≠ 攻破。
9. **CNSA 2.0**：實際要求 ML-KEM-1024、ML-DSA-87；韌體／軟體簽章**允許** LMS 或 XMSS（SP 800-208，單樹限定，HSS／XMSS^MT 不允許），**ML-DSA-87 亦可用於韌體簽章**（NSA 目前偏好 LMS/XMSS 用於長壽命簽章）。本 repo 的 03 lab 是 FIPS 203/204/205 入門示範，**不是** CNSA 2.0 合規實作。

## 本講義引用的 CI runs（2026-12-06，Asia/Taipei）

| Workflow | Run | 時間 | 結果 |
|---|---|---|---|
| lab0-sim | [47621673085](https://github.com/dennislee928/QASM/actions/runs/47621673085) | 15:12 | success |
| PQC Part 1 - LWE Lab | [47619946240](https://github.com/dennislee928/QASM/actions/runs/47619946240) | 14:50 | success |
| PQC Part 2 - SHA-256 Experiment | [47619946243](https://github.com/dennislee928/QASM/actions/runs/47619946243) | 14:50 | success |
| PQC Part 3 - CNSA 2.0 PQC | [47619946265](https://github.com/dennislee928/QASM/actions/runs/47619946265) | 14:50 | success |

## 快速開始（全部 lab）

```bash
# Ch0
cd lab0 && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && python run_sim.py --check

# Ch2
cd pqc-study/01-lattice-lwe-lab && go test -v ./... && go run ./cmd/main.go

# Ch3（需要 Go ≥ 1.25）
cd pqc-study/03-nsa-cnsa2-pqc && go mod tidy && go test -v ./... && go run ./cmd/main.go

# Ch1 / Ch4
cd pqc-study/02-bitcoin-sha256-experiment && go test -v ./... && go run ./cmd/main.go --max-bits=16 --trials=2
cd toy_shor && pip install -r requirements.txt && python toy_shor.py
```

所有 lab 皆不需要任何憑證或 secrets；如需在文件中出現金鑰或密碼，一律以 `***` 表示。

## 核心參考資料

- NIST PQC 專案：https://csrc.nist.gov/projects/post-quantum-cryptography
- FIPS 203／204／205：https://csrc.nist.gov/pubs/fips/203/final ・ https://csrc.nist.gov/pubs/fips/204/final ・ https://csrc.nist.gov/pubs/fips/205/final
- NSA CNSA 2.0 Algorithms：https://media.defense.gov/2025/May/30/2003728741/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS.PDF
- NSA CNSA 2.0 FAQ v2.2：https://www.nsa.gov/Portals/75/documents/CNSA%20Suite%20documents%2009-2026/CSI_CNSA_2.0_FAQ_.pdf
- Shor：https://arxiv.org/abs/quant-ph/9508027 ・ Grover：https://arxiv.org/abs/quant-ph/9605043
- Regev LWE：https://cims.nyu.edu/~regev/papers/qcrypto.pdf
- cloudflare/circl：https://github.com/cloudflare/circl ・ Qiskit：https://quantum.cloud.ibm.com/docs
