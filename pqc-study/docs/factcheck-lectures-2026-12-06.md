# PQC-study 講義逐章查證報告（jounalist，2026-12-06 Asia/Taipei）

> 查證對象：`/workspace/pqc-study/docs/lectures/`（index.md、00～04 共 6 檔，2026-12-06 17:38–17:47 Asia/Taipei 版本）。
> 方法：(a) 事實與數字逐條對原始來源；(b) 練習題用 Python / Qiskit / Go 在 box 上重算；(c) 引用連結實際抓取、對照內文。
> **未修改任何講義檔、未 commit、未 push、未做任何 GitHub 寫入。** 本報告是唯一新增檔案。
> 「正確 (QA 已驗算)」＝ QA 已驗算，我只做輕量抽驗（見 R33）。

## 判定規則

- **正確**：與原始來源或重算結果一致。
- **需修正**：事實錯誤、措辭過度、來源過時或失效、教學上會誤導。建議欄標 P1（必改，涉及事實或誠實性）、P2（應改）、P3（建議）。
- **無法查證**：我拿不到原始證據（例如 CI log 需要登入）。

## 重算與復現（R33，box 本機）

| 項目 | 結果 |
|---|---|
| Lab 0：`run_sim.py --check --strict`（Qiskit 2.6.3 / Aer 0.18.4 / qasm3-import 0.6.0） | bell 526/498、ghz 526/498、qft 117/140/118/151/136/128/122/112、grover 1024，與講義 §2.3 及 CI 完全一致 |
| Ch4：`go run ./cmd/main.go --max-bits=16 --trials=2` | **16 個點的平均嘗試次數、比率、擬合 `1.0277 × n − 0.5373`、外推 `262.6`、`6.9e+50` 年，全部與講義 §1.4 / §1.5 逐位一致**（演算法為決定性） |
| Ch3：`go test ./...` + `go run ./cmd/main.go`（circl v1.6.5） | ML-KEM-768 1184/2400/1088、ML-DSA-65 1952/4032/3309、SLH-DSA-SHA2-128s 32/64/7856，與講義一致 |
| Ch1：`--grover-only` | `2^128 ≈ 3.40e+38`、`≈ 1.08e+22 年`、`7.81e+11` 倍宇宙年齡，一致 |
| Python 重算 | TV(QFT)=0.0420、TV(Bell)=0.0137；Grover N=8：k=1 0.781、k=2 0.945、k=3 0.330；det=7；Hadamard ratio 0.995 / 0.213；Babai (4,2) / (7,7)、距離 0.671 / 5.277；LWE 練習 3 四個解；`97^4 = 88,529,281`；FIPS 203/204/205 公式大小；`2^256/5e20 → 7.34e48 年`；`2^128/1e9 → 1.08e22 年`；`2^6.55 ≈ 94` |
| CI run 中繼資料（GitHub API，公開） | 四個 run 的 commit、conclusion、時間皆與 index.md 表一致（06:50Z = 14:50 Taipei；07:12Z = 15:12 Taipei）。**job log 需登入，無法直接抓** |

## 來源索引

| ID | 來源 |
|---|---|
| R1 | Google Quantum AI, Babbush et al.（arXiv:2603.28846）https://arxiv.org/abs/2603.28846 |
| R2 | Oratomic／Caltech, Cain et al.（arXiv:2603.28627）https://arxiv.org/abs/2603.28627 |
| R3 | CIRG, Initial Assessment（2026-11-30）https://cirg.org/statements/1/ |
| R4 | OpenAI × Anthropic 聯合聲明（2026-12-05）https://openai.com/index/joint-statement-recent-advances-cryptography/ |
| R5 | NSA 新聞稿 2026-12-02 https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/ |
| R6 | Breaking Defense 2026-12-02 https://breakingdefense.com/2026/12/nsa-urges-immediate-shift-to-post-quantum-encryption-for-national-security-systems/ |
| R7 | VentureBeat 2026-12-02 https://venturebeat.com/security/nsa-cites-ai-discoveries-in-encryption-warning-as-a-cryptographer-says-the-threat-may-not-require-quantum-computers |
| R8 | NSA CNSA 2.0 and Quantum Computing FAQ v2.2（2026-10）https://www.nsa.gov/Portals/75/documents/CNSA%20Suite%20documents%2009-2026/CSI_CNSA_2.0_FAQ_.pdf |
| R9 | NSA CNSA 2.0 Algorithms advisory（2022-09，2025-05 重新上架）https://media.defense.gov/2025/May/30/2003728741/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS.PDF |
| R10 | Executive Order 14412（2026-06-22）https://www.whitehouse.gov/presidential-actions/2026/06/securing-the-nation-against-advanced-cryptographic-attacks/ |
| R11 | NIST IR 8547 **final**（2026-10-27）https://csrc.nist.gov/pubs/ir/8547/final |
| R12 | NIST Statement 2026-12-03 https://www.nist.gov/pqc/nist-statement-implications-recent-research-cryptographic-security |
| R13 | cloudflare/circl releases https://github.com/cloudflare/circl/releases ；Go proxy https://proxy.golang.org/github.com/cloudflare/circl/@latest |
| R14 | Zalka, Grover's quantum searching algorithm is optimal（Phys. Rev. A 60, 2746, 1999）https://arxiv.org/abs/quant-ph/9711070 |
| R15 | Bennett–Bernstein–Brassard–Vazirani 1997 https://arxiv.org/abs/quant-ph/9701001 |
| R16 | NIST PQC FAQ https://csrc.nist.gov/projects/post-quantum-cryptography/faqs |
| R17 | NIST SP 800-57 Part 1 Rev.5（ECC 256 位元 ≈ 128-bit 強度）https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final |
| R18 | Langlois–Stehlé, Worst-case to average-case reductions for module lattices https://eprint.iacr.org/2012/090 |
| R19 | Aharonov–Regev, Lattice problems in NP ∩ coNP https://cims.nyu.edu/~regev/papers/cvpconp.pdf |
| R20 | The Decoder 2026-12-05 https://the-decoder.com/openai-denies-martin-shkrelis-unsupported-claim-of-a-pbqp-proof-that-could-threaten-rsa-and-bitcoin-encryption/ |
| R21 | OfficeChai 2026-12-05 https://officechai.com/ai/openais-mark-chen-denies-martin-shkrelis-claims-that-openai-has-proved-pbqp/ |
| R22 | Bitquery 調查 https://bitquery.io/investigations/bitcoin-crash-quantum-warning-liquidations |
| R23 | BIP-360 https://raw.githubusercontent.com/bitcoin/bips/master/bip-0360.mediawiki |
| R24 | Farside 2026-12-03 ETF 流量 https://x.com/FarsideUK/status/2128716340315717959 ；https://blockchain.news/flashnews/bitcoin-etfs-715-6m-net-outflow-dec-3 |
| R25 | HOL 整理 NSA advisory https://hol.org/blog/nsa-post-quantum-advisory |
| R26 | FIPS 203 https://csrc.nist.gov/pubs/fips/203/final ・ FIPS 204 https://csrc.nist.gov/pubs/fips/204/final ・ FIPS 205 https://csrc.nist.gov/pubs/fips/205/final |
| R29 | Ars Technica 2023-12-04 https://arstechnica.com/science/2023/12/ibm-adds-error-correction-to-updated-quantum-computing-roadmap/ |
| R30 | NSA advisory《Immediate Actions to Push Toward Post-Quantum》（PP-26-4956，2026-12）：本次以 R7、R25 的轉述與搜尋結果摘錄的原文（inventory 步驟、附錄 Table I）交叉確認；nsa.gov／media.defense.gov 對 curl 回 403，未直接抓 PDF |
| R31 | NIST SP 800-208 https://csrc.nist.gov/pubs/sp/800/208/final |
| R32 | GitHub Actions API（公開）https://api.github.com/repos/dennislee928/QASM/actions/runs/47619946243 等四個 run |
| R34 | 二手整理（CNSSP 15 日期，經 NSA FAQ 引用）https://qdaycountdown.com/trackers/cnsa-2-0-timeline/ ・ https://cipherstance.com/knowledge/post-quantum-cryptography/post-quantum-standards-timeline/ |
| R35 | Regev 2005 https://cims.nyu.edu/~regev/papers/qcrypto.pdf ・ Peikert 綜述 https://eprint.iacr.org/2015/939 |
| R36 | Qiskit 文件 https://quantum.cloud.ibm.com/docs ・ repo 程式碼 https://github.com/dennislee928/QASM/tree/cursor/pqc-study-lab-893e |

---

## index.md（總綱）

| 位置 | 原文 | 判定 | 修正建議 | 來源 |
|---|---|---|---|---|
| index「一句話主線」 | 「2026-12 的新聞，沒有任何一則代表 Bitcoin 或 NIST PQC 已被攻破」 | 需修正 (P2) | 12/2 NSA 稱前沿 AI 公司揭露了影響「部分現用密碼系統」的發現，細節未公開。不能斷言「沒有任何一則新聞代表……被攻破」。改成「**沒有任何公開證據**顯示 Bitcoin 的 SHA-256 或 NIST PQC 標準已被攻破；部分被揭露的弱點細節未公開」。與 index 事實紀律 #3 的語氣一致。 | R4 https://openai.com/index/joint-statement-recent-advances-cryptography/ ・ R5 |
| index 事實紀律 #1 | P=BQP 意指古典電腦能有效解量子電腦能解的問題，不是量子電腦能高效解 NP | 正確 | — | R20 |
| index 事實紀律 #2 | NSA 12/2 advisory 對象是 NSS、未訂新期限；同日聲明 "do not present an immediate and widespread threat" | 正確 | 見 Ch3「EO 14412」列：若不補上 EO 14412，讀者會誤以為聯邦完全沒有期限。 | R5、R6、R7 |
| index 事實紀律 #2 | 同上（缺漏） | 需修正 (P1) | 補一句：**non-NSS 聯邦系統另有 EO 14412（2026-06-22）：HVA 與 high impact systems 於 2030-12-31 前完成 PQC key establishment、2031-12-31 前完成 PQC digital signatures；NSS 被排除**。NSA 12/2 advisory 本身沒有新期限，不等於聯邦沒有期限。 | R10 https://www.whitehouse.gov/presidential-actions/2026/06/securing-the-nation-against-advanced-cryptographic-attacks/ ・ R7 |
| index 事實紀律 #3 | OpenAI × Anthropic 12/5 聯合聲明：各自發現部分網路密碼學弱點，不影響 NIST PQC；ECDSA 無公開證據、細節未揭露 | 正確 | — | R4 |
| index 事實紀律 #4 | superconducting 現況約 1,000–2,000 物理 qubit；neutral-atom 約 1–2.6 萬、數天至數年；Google < 50 萬 | 需修正 (P3) | 「現況」引用的是 2023-12 的 IBM Condor（1,121），在 2026-12 稱「現況」過時。改標「最大 transmon 處理器（IBM Condor，2023-12）」。Oratomic 論文也提到 neutral-atom 陣列已能捕獲逾 6,000 個原子，但那不是容錯邏輯 qubit，可一併註明。「數天至數年」是由 R2 推算，見 Ch1 該列。 | R29 ・ R2 https://arxiv.org/abs/2603.28627 |
| index 事實紀律 #5 | 「10–15 年主流看法」無來源，不採用 | 正確 | `grover_analysis.go` 第 147 行確有該句且無來源。 | R33（程式碼） |
| index 事實紀律 #6 | 500 EH/s 窮舉 2²⁵⁶ ≈ 7.3×10⁴⁸ 年（≈ 宇宙年齡 5.3×10³⁸ 倍）；Grover ≈ 1.08×10²² 年；擬合外推只示範翻倍 | 正確 (QA 已驗算) | 抽驗：7.34×10⁴⁸、5.32×10³⁸、1.0783×10²² 均一致。 | R33 |
| index 事實紀律 #7 | CI 設定 `--max-bits=16 --trials=2`；理論值表只能標「示意」 | 正確 | 我在 box 上用同參數復現，數字逐位一致。 | R33 |
| index 事實紀律 #8 | 「沒有任何演算法攻破 Bitcoin」 | 需修正 (P2) | 加「公開」：「沒有任何**公開**演算法攻破 Bitcoin」。Ch4 §1.9 第一列用了「公開」，其他處不一致。 | R4、R5 |
| index 事實紀律 #9 | CNSA 2.0 實際要求 ML-KEM-1024、ML-DSA-87、LMS/XMSS（韌體簽章） | 需修正 (P1) | ML-KEM-1024、ML-DSA-87 正確。但 NSA FAQ v2.2 的表是：ML-DSA-87 用於「any use case, including signing firmware and software」；LMS/XMSS 是「Algorithms Allowed in Specific Applications」，只允許用於韌體與軟體簽章。所以 LMS/XMSS 是**允許**，不是韌體簽章的**唯一要求**；ML-DSA-87 也合規，只是 NSA 目前偏好長壽命簽章先用 LMS/XMSS。 | R8 https://www.nsa.gov/Portals/75/documents/CNSA%20Suite%20documents%2009-2026/CSI_CNSA_2.0_FAQ_.pdf |
| index「本講義引用的 CI runs」表 | 四個 run 的編號、時間、結果 | 正確 | API 確認：47619946240／47619946243／47619946265 皆在 `338047c5`，14:50 Taipei 啟動，success；47621673085 在 `33a848ce`，15:12 啟動，success。 | R32 |
| index 學習路徑「視覺化／前端路徑（r3f）」 | 「Ch2 §1.2–1.3、§2.5（視覺化場景與數字）」 | 需修正 (P2) | 這一列和「快速開始」沒有 toy 標示。前端路徑是最容易讓人誤以為「看懂 3D 就等於懂 ML-KEM」的入口，請在這裡重複 Ch2 §2.5 的警語：「n≤3 toy 示意，實際安全性來自高維，非真實參數；educational demo, not production crypto」。 | Ch2 §2.5 既有警語；R3 腳註 3（ML-KEM 以 rank k 擴充、n 固定 256） |
| index「快速開始」Ch3 | `cd pqc-study/03-nsa-cnsa2-pqc && go mod tidy && go test…` | 需修正 (P3) | 03 的 `go.mod` 為 `go 1.25.0`，01、02 為 `go 1.22`。補一行「Ch3 需要 Go ≥ 1.25」，否則舊 Go 會失敗。 | R36 repo `03-nsa-cnsa2-pqc/go.mod`；R33 |
| index「核心參考資料」NSA CNSA 2.0 連結 | `https://media.defense.gov/2022/Sep/07/2003071834/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS_.PDF` | 需修正 (P2) | 原網址 WebFetch 回 404（curl 為 403 機器人封鎖）。NSA 已在 2025-05 重新上架同文件。改連 R9；並加上最新、也最重要的 **CNSA 2.0 FAQ v2.2（R8）**。 | R9 https://media.defense.gov/2025/May/30/2003728741/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS.PDF ・ R8 |
| index「核心參考資料」其他連結 | NIST PQC、FIPS 203/204/205、Shor、Grover、Regev、circl、Qiskit | 正確 | 皆可開啟；arXiv 標題與內文一致。 | R26、R35 |
| index「章節地圖」「一句話摘要」 | Ch1「Grover 只給對稱／hash √ 加速」等 | 正確 | — | R14、R15 |

---

## Ch0 量子位元與電路基礎（00-quantum-basics.md）

| 位置 | 原文 | 判定 | 修正建議 | 來源 |
|---|---|---|---|---|
| §1.1 | 單 qubit 狀態、Born rule、測量後塌縮 | 正確 | — | Nielsen & Chuang ch.2 https://doi.org/10.1017/CBO9780511976667 |
| §1.2 gate 表 | X、H、Z、P(φ)、CX、CZ、CP、SWAP 的矩陣與作用 | 正確 | CZ 對稱、H|1⟩=|−⟩ 均正確。 | R36 |
| §1.2「相位看不見但很重要」 | Z|+⟩=|−⟩，直接測量 50/50，再接 H 才分得出來 | 正確 | — | 標準線性代數 |
| §1.3 | 50 qubit 要 2⁵⁰ 個複數，complex128 約 16 PiB | 正確 | 2⁵⁰×16 B = 16 PiB（重算）。 | R33 |
| §1.3 | Qiskit little-endian：最左邊是最高編號 qubit；`expected.json` 有寫 | 正確 | `expected.json` 的 `bitstring_convention` 欄位確有此句。 | R36 |
| §1.4 Bell | 手算過程、`00` 50%／`11` 50% | 正確 | CI counts 526/498 在容差內。 | R33 |
| §1.5 GHZ | `cx q[0],q[2]` 得 (|000⟩+|111⟩)/√2 | 正確 | — | R33 |
| §1.6 QFT 定義 | QFT|x⟩ 公式；QFT|000⟩ 為均勻疊加 | 正確 | — | N&C ch.5 |
| §1.6 | n-qubit QFT 需 O(n²) gate；古典 FFT 對 2ⁿ 個數需 O(n·2ⁿ) | 正確 | 且講義已點出「結果在振幅裡，不能全部讀出」。 | N&C ch.5 |
| §1.6 `qft.qasm` 序列 | `h q[0]; cp(π/2) q[1],q[0]; cp(π/4) q[2],q[0]; h q[1]; cp(π/2) q[2],q[1]; h q[2]; swap q[0],q[2];` | 正確 | 與檔案逐行一致。 | R36 `lab0/circuits/qft.qasm` |
| §1.6（隱含：此電路 = §1.6 的 QFT 公式） | 把 `qft.qasm` 當成上面定義的 QFT | 需修正 (P3) | 我用 Qiskit `Operator` 驗證：此檔案的 unitary **不等於** little-endian 下的 DFT 矩陣 F，而是 **P·F·P**（P＝位元反轉）。也就是它把 q[0] 當最高位。Qiskit 內建 `QFT(3)` 才等於 F。對 |000⟩ 沒差別，但練習 4(a) 若叫學生用 |001⟩ 對照公式，會對不上。建議加一句「本電路以 q[0] 為最高位，與 Qiskit 內建 QFT 的位元順序相反」。 | R33（`Operator(qasm3.loads(...))` 對照 DFT）；R36 https://quantum.cloud.ibm.com/docs |
| §1.6 | 「因為輸入是 |000⟩，CP gate……不改變測量機率」 | 正確 | 更精確的原因：CP 的 control（q1、q2）在被用到時仍是 |0⟩，所以 CP 實際上是 no-op。我驗證刪掉全部 `cp` 後最終態完全相同。（練習 4 的說明可同步改用這個更精確的理由，P3。） | R33 |
| §1.7 Grover 2-qubit | 振幅 1/2 → oracle → diffusion → |11⟩ 振幅 1；`X X; CZ; X X` 夾在 H 中間；θ=30° | 正確 | 與 `grover.qasm` 一致；CI `11:1024`。 | R33、R36 |
| §1.8 | TV ≤ 0.08、unexpected ≤ 0.02；`--strict` 才比對 `seed_counts`；CI 用 `--check` | 正確（待同步） | 與 `expected.json`、`run_sim.py` 一致。**但**：CTO 已採納 QA 的 P3，follow-up commit 會把 CI 改成 `--strict`。屆時 §1.8「CI 不用它」與 §2.2「`--check`：CI 跑的就是這個」要一起更新，否則會與 workflow 衝突。 | R36 `lab0/run_sim.py`、`lab0/ci/lab0-sim.yml` |
| §2.1 | 檔案表、`run_sim.py` 先試 OpenQASM 3 再回退 2.0 | 正確 | 程式第 32–48 行如此。 | R36 |
| §2.1 | 套件 pin：qiskit==2.6.3、qiskit-aer==0.18.4、qiskit-qasm3-import==0.6.0；Qiskit 2.x 沒有內建 OpenQASM 3 loader | 正確 | 三者在 box venv 皆可安裝並通過 `--check --strict`。 | R33 |
| §2.1 | CI「action 以 commit SHA pin」 | 正確 | `lab0-sim.yml` 中兩個 action 皆為 40 碼 SHA。 | R36 |
| §2.3 CI 輸出 | counts 與 run 47621673085 的 commit `33a848ce`、15:12 | 正確 | 計數與我本機同 seed 復現完全相同；run 時間、SHA 以 API 確認。log 本身需登入，未直接讀取。 | R32、R33 |
| §2.3 | TV：Bell ≈ 0.0137、QFT ≈ 0.0420 | 正確 (QA 已驗算) | 抽驗一致（0.01367、0.04199）。 | R33 |
| 練習 1 | H|1⟩=|−⟩；H²=I | 正確 | — | 線代 |
| 練習 2 | Bell 不可分解的證明 | 正確 | — | 線代 |
| 練習 3 | QFT TV=43/1024≈0.0420；σ≈10.6 | 正確 (QA 已驗算) | 偏差總和 86 ✓；σ=10.58 ✓。 | R33 |
| 練習 4 | 刪掉 cp 結果仍均勻；改用 round-trip 或週期輸入 | 正確 | 補充（P3）：對**任何**計算基底輸入，QFT 輸出機率都是均勻的，所以單用 X 準備 |001⟩ 再直接測量也抓不到 CP 錯誤，必須接 inverse QFT 或用週期輸入。講義寫的 (a) round-trip 與 (b) 週期輸入是對的。 | R33 |
| 練習 5 | N=8：k=1 0.781、k=2 0.945、k=3 0.330；最佳 k=2 | 正確 | 0.78125、0.94531、0.33008；θ=20.70°。 | R33 |
| 練習 6 | 2³⁰×16B=16 GiB；2⁴⁰×16B=16 TiB | 正確 | — | R33 |
| §4 延伸閱讀 | Nielsen & Chuang 第 4、5、6 章＝gate、QFT、Grover；各連結 | 正確 | 連結皆 200；Grover 論文標題相符。 | https://arxiv.org/abs/quant-ph/9605043 |

---

## Ch1 Shor 與 Grover（01-shor-grover.md）

| 位置 | 原文 | 判定 | 修正建議 | 來源 |
|---|---|---|---|---|
| §1.1 表 | Shor (1994)：指數 → 多項式；Grover (1996) 2ⁿ → 2^{n/2}，且已證明為上限 | 正確 | — | https://arxiv.org/abs/quant-ph/9508027 ・ R14 |
| §1.2 化約 | gcd 判斷、週期 r、a^{r/2} ≢ −1、為何有非平凡因數 | 正確 | — | Shor 1994/1997 |
| §1.2 | 「瓶頸是 modular exponentiation 的電路深度與容錯 qubit 數，不是 QFT」 | 正確 | — | Gidney–Ekerå https://arxiv.org/abs/1905.09749 |
| §1.2 手算 | N=15, a=7：7¹…7⁴ ≡ 7, 4, 13, 1；r=4；gcd(3,15)=3、gcd(5,15)=5 | 正確 | — | R33 |
| §1.3 | ECDLP：Q=dG；f(x,y)=xG+yQ 的 2 維 QFT | 正確 | — | Roetteler et al. https://arxiv.org/abs/1706.06752 |
| §1.3 | secp256k1 古典安全性約 128-bit（Pollard rho √n）；程式註解有提 128、但仍用 256 外推 | 正確 | 與 NIST SP 800-57 的 256 位元 ECC ≈ 128-bit 強度一致；`sha256_bruteforce.go` 的 `ExtrapolateToFullPreimage` 註解確有「只用 ~128 bits 有效安全性…這裡我們保守用 256」。 | R17 https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final ・ R36 |
| §1.4（#1 最佳性） | 「Zalka（arXiv 1997，期刊 1999）證明在 oracle 模型下 Grover 已是最佳」 | 正確 | 事實無誤（Phys. Rev. A 60, 2746）。建議補上：Ω(√N) 下界最早由 **BBBV（1997）** 證明，Zalka 進一步證明精確匹配 (π/4)√N；並加註「此為 black-box（oracle）模型，不排除利用 SHA-256 內部結構的攻擊，但目前沒有已知的這類攻擊」。 | R15 https://arxiv.org/abs/quant-ph/9701001 ・ R14 https://arxiv.org/abs/quant-ph/9711070 |
| §1.4（#2 平行化） | 切成 K 份只得 √K 加速 | 正確 | Zalka 摘要：「cannot be parallelized better than by assigning different parts of the search space to independent quantum computers」。 | R14 |
| §1.4（#3） | NIST FAQ：「little or no advantage」、「AES 128 will remain secure for decades to come」 | 正確 | 兩句皆為原文逐字（「it is quite likely that Grover's algorithm will provide little or no advantage in attacking AES, and AES 128 will remain secure for decades to come」）。 | R16 https://csrc.nist.gov/projects/post-quantum-cryptography/faqs |
| §1.4 對照表 | SHA-256/AES-256 → 2¹²⁸；AES-128 → 2⁶⁴；RIPEMD-160 → 2⁸⁰；secp256k1 → Shor 多項式 | 正確 | — | R16 |
| §1.4 | `grover_analysis.go` 在 CI 印出 `2^128 ≈ 3.40e+38`、`≈ 1.08e+22 年` | 正確 | 本機執行 `--grover-only` 輸出一致。 | R33 |
| §1.5 | 「Anthropic 2026-11-30 發表的 lattice 論文」；quantum quasi-polynomial 演算法 | 正確 | 兩家二手來源與 VentureBeat 皆寫 Anthropic 於 11/30 公開四篇論文；Anthropic 11/16 先私下提供給 CIRG 成員。建議補 11/16 這個時間點，並加 Anthropic 原始 repo 連結。 | R3 ・ R7 |
| §1.5 | 「21 人的 CIRG」 | 正確 | VentureBeat 稱「A 21-member panel」。 | R7 |
| §1.5 | 引文「vastly more than the best previously known attacks」 | 需修正 (P3) | CIRG 原文是「requires **vastly more computation than** the best previously known attacks」。引號內請照原文，或去掉引號改述。 | R3 https://cirg.org/statements/1/ |
| §1.5 | 「規模是 galactic」「建議繼續遷移」「是漸近結果，不是攻破」 | 正確 | CIRG 原文：「the scale of the new attack is galactic」「We recommend continuing the transition」「The significance of the new attack is asymptotic」。 | R3 |
| §1.6 表第 1 列 | 「現有最大 superconducting 處理器量級約 1,000–2,000 物理 qubit（IBM Condor 1,121，2023-12）」 | 需修正 (P3) | Condor 1,121 qubit 屬實（Ars：largest transmon-based processor yet released）。但來源是 2023 年，標題「現有最大」在 2026-12 不夠保守。改為「IBM Condor（2023-12）是當時最大的 transmon 處理器，1,121 qubit；此為物理 qubit 數，不代表可用容錯能力」。 | R29 https://arstechnica.com/science/2023/12/ibm-adds-error-correction-to-updated-quantum-computing-roadmap/ |
| §1.6 表第 2 列（Google） | 「< 1,200 邏輯 qubit 且 < 9,000 萬 Toffoli，或 < 1,450 邏輯 qubit 且 < 7,000 萬 Toffoli；10⁻³ 錯誤率、平面連接 superconducting、少於 50 萬物理 qubit、數分鐘」 | 需修正 (P3) | 數字無誤，但原文符號是 **≤**（≤1200、≤90M、≤1450、≤70M），「物理 qubit」才是 fewer than half a million。既然標明「請以原文為準」，請改用 ≤。另補一句：作者以 **zero-knowledge proof** 驗證結果而未公開攻擊細節，所以這是「可驗證的估計」，不是公開電路。 | R1 https://arxiv.org/abs/2603.28846 |
| §1.6 表第 3 列（Oratomic） | 「最少約 10,000 個可重組原子 qubit；約 26,000 物理 qubit 時 P-256 離散對數可能只需數天；RSA-2048 再慢 1–2 個數量級」 | 正確 | 與摘要一致。補充（P3）：原文假設 1 ms stabilizer cycle；最快 ECDLP 約 10 天；RSA-2048 在 11,000–14,000 qubit 約慢兩個數量級，平行化 ≈102,000 qubit 約 97 天。 | R2 https://arxiv.org/abs/2603.28627 |
| §1.6「數天至數年」（neutral-atom：「天到年」） | neutral-atom 是 slow-clock，天到年 | 需修正 (P3) | 論文原文沒有「數年」字樣。「天」有據（約 10 天起）。「年」是由「10,000 qubit 構造比最快慢約兩個數量級」推算（≈1,000 天≈約 3 年）。請標「推算」或改成「約 10 天起，依 qubit 數與構造可慢到兩個數量級」。 | R2 |
| §1.6 | Google 論文指出 fast-clock CRQC 可能使 mempool on-spend 攻擊成為可能 | 正確 | 摘要：「the first fast-clock CRQCs would enable "on-spend" attacks on public mempool transactions of some cryptocurrencies」。 | R1 |
| §1.6 | 「還有幾年」沒有公開共識；「10–15 年」無來源 | 正確 | — | 程式碼第 147 行 |
| §1.7 | P、BQP、NP 的定義；P ⊆ BQP | 正確 | — | N&C ch.3；R20 |
| §1.7 | 「P=BQP 的正確意思：量子電腦能有效解的問題，古典電腦也都能有效解」 | 正確 | The Decoder：「a classical computer could, in principle, solve in polynomial time any yes-or-no problem a quantum computer can reliably solve in polynomial time」。 | R20 |
| §1.7 | 「若 P=BQP……RSA 與 ECC 會在古典電腦上被攻破」 | 需修正 (P3) | 過強。P=BQP 只推出「存在」古典多項式演算法，不保證能構造或實用；The Decoder 明說「A proof alone, however, wouldn't necessarily give anyone a practical way to break those systems」。改成「理論上意味古典多項式演算法存在，但未必可實作」。 | R20 |
| §1.7 | 2026-12-04 Shkreli 在 X 宣稱 OpenAI 證明 P=BQP；Dan Roberts、Mark Chen 公開否認 | 正確 | Shkreli 於週五 12/4 發文；Roberts 12/4：「Can confirm we do not have this result」；Chen 12/5：「@OpenAI hasn't proved P=BQP」。 | R21 ・ R20 |
| §1.7 | 「至今沒有任何論文或證明公開」 | 正確 | 以 12/5 為截止；兩篇報導皆稱 Shkreli 未提供來源或論文。建議加「截至 2026-12-05」。 | R21 |
| §1.7 | 「普遍相信 BQP 不包含 NP-complete」 | 正確 | — | 複雜度標準看法 |
| §1.7 | 「格密碼（其底層問題的某些版本與 NP-hard 問題相關）被選為後量子方案的背景之一」 | 需修正 (P3) | 與 Ch2 §1.4 不一致：密碼學用的 approximate／BDD 版本**並未證明 NP-hard**，而且近似因子約 √n 以上的 GapSVP／GapCVP 已在 NP∩coNP，故不太可能 NP-hard。改成「被選為後量子方案是因為長年密碼分析沒有找到有效的量子演算法，而非 NP-hardness」。 | R19 https://cims.nyu.edu/~regev/papers/cvpconp.pdf |
| §2.1 toy_shor | 週期用 `find_period_classical` 古典暴力；N∈{15,21,35,77,91}；4-qubit 概念電路「僅供概念演示」 | 正確 | 程式第 52、66、144、210、184、201 行確認；「與比特幣 SHA-256 完全無關」第 10、225 行。 | R36 |
| §2.2 | `PrintQuantumComputerStatus()` 的「2,000–4,000 邏輯 qubit」「10–15 年」「IBM Osprey、Sycamore」未附來源 | 正確 | 程式第 130、135–136、147 行確認，函式在 `grover_analysis.go:122`。 | R36 |
| §2.4 | PQC Part 2 run 47619946243 兩個 job 皆 success，14:50 Taipei | 正確 | API：Python Toy Shor Demo、Go SHA-256 Experiments 皆 success；06:50Z。 | R32 |
| 練習 1 | 2 mod 21 的 r=6；gcd(7,21)=7、gcd(9,21)=3 | 正確 | 逐項 2,4,8,16,11,1。 | R33 |
| 練習 2 | a=14≡−1 失敗；a=4 成功；成功機率至少約 1/2 | 正確 | 14²=196≡1 (mod 15)。成功機率下界 ≥1/2 為標準結果（N 含兩個相異奇質因數）。 | R33；N&C Thm 5.3 |
| 練習 3 | 1.08×10²² 年；(π/4) 版約 8.5×10²¹；7.8×10¹¹ 倍宇宙年齡 | 正確 | 重算 8.47×10²¹、7.81×10¹¹。 | R33 |
| 練習 4 | 100 萬台量子只快 √10⁶=1000 倍；古典平行 10⁶ | 正確 | — | R14 |
| 練習 5 (a)(b)(c) | 皆為「錯」，說明正確 | 正確 | (c) 的 50 萬物理 qubit 是資源估計（R1）。 | R1 |
| 練習 6 | Pollard rho √(πn/4)≈2¹²⁸ | 正確 | — | R17 |
| §4 延伸閱讀 | Zalka、Roetteler、Gidney–Ekerå、Babbush、Oratomic、NIST FAQ、CIRG、The Decoder 連結 | 正確 | 所有連結皆有效，標題與內文一致。Babbush 論文完整標題為「Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations」，講義省略副標，可補。 | R1 |

---

## Ch2 格與 LWE（02-lattice-lwe.md）

| 位置 | 原文 | 判定 | 修正建議 | 來源 |
|---|---|---|---|---|
| 學習目標 #6 | 「解釋為什麼目前沒有已知量子演算法能有效解 LWE」 | 需修正 (P2) | 2026-11-30 起此句不再成立：Anthropic 給出對**某些** Module-LWE 版本的 quantum quasi-polynomial 演算法（漸近、galactic）。改成「沒有已知量子演算法能在 NIST 標準參數下有效解 LWE／Module-LWE」。 | R3 https://cirg.org/statements/1/ |
| §1.1 | lattice 定義、unimodular、|det| 為格不變量 | 正確 | — | 標準 |
| §1.2 | good basis g₁=(2,1)、g₂=(−1,3)；U=[[5,3],[3,2]]；bad basis (7,14)、(4,9)；|det|=7；範數 2.24／3.16／15.65／9.85 | 正確 (QA 已驗算) | 抽驗：15.652、9.849 ✓。 | R33 |
| §1.2 | Hadamard ratio 公式；good≈0.995、bad≈0.213 | 正確 | 0.99496、0.21309。 | R33 |
| §1.3 | Babai rounding 表：good (2.3,0)→(4,2) 距 0.671；bad (4.6,−6.9)→(5,−7)→(7,7) 距 5.277；窮舉確認 (4,2) 最近 | 正確 (QA 已驗算) | 抽驗並以 −10..10 窮舉確認最近格點為 (2,0) 係數即 (4,2)。 | R33 |
| §1.3「trapdoor 思想」 | 「私鑰 ≈ 一組 good basis…公鑰 ≈ 同一個格的 bad basis」，並以此銜接 LWE | 需修正 (P2) | 這是 GGH／NTRU／GPV 類方案的直覺。**Regev-LWE 與 ML-KEM 沒有「good basis 私鑰」**；私鑰是短向量 s（以及知道 s 就能把 BDD 實例解開）。請加一句「此為 trapdoor 型格密碼的直覺，LWE 型（含 ML-KEM）的秘密是短向量 s，以 BDD 方式呈現」，避免 r3f 學生以為 ML-KEM 的私鑰是一組好基底。 | R35 https://eprint.iacr.org/2015/939 ・ https://cims.nyu.edu/~regev/papers/qcrypto.pdf |
| §1.3 | 2D 時 Gauss/Lagrange reduction「一步到位」；高維時 BKZ 成本隨 block size 指數成長 | 正確 | 「一步到位」可改「多項式時間內完成」（P3），Lagrange reduction 並非一次迭代。 | R35 |
| §1.4 | repo README 寫「CVP 是 NP-hard」；exact 版成立（van Emde Boas 1981）；密碼學用的 approximate／BDD 版本未證明 NP-hard | 正確 | 完全符合文獻。可加強（P3）：近似因子約 √n 的 GapCVP／GapSVP 已證明在 NP∩coNP，因此除非多項式階層崩塌，不會是 NP-hard；NP-hardness 只對遠小於 √n 的近似因子成立。 | R19 https://cims.nyu.edu/~regev/papers/cvpconp.pdf |
| §1.4 | repo README 第 31 行確有此誤 | 正確 | `01-lattice-lwe-lab/README.md:31`。 | R36 |
| §1.5 | LWE 定義；search／decision 在適當參數下等價；無噪音時高斯消去 O(n³) | 正確 | — | R35 |
| §1.6 | q-ary lattice Λ_q(A)；LWE 即 BDD | 正確 | — | R35 |
| §1.7 (1) | 「目前已知最好的量子攻擊對 LWE 只比古典稍好」 | 需修正 (P1) | 已過時。CIRG 說明：Anthropic 的「most prominent claim is a quantum, quasi-polynomial-time algorithm for attacking certain module-lattice problems, including some versions of Ring- and Module-LWE」，時間 n^{poly(k)·log n}（固定 k 時 n^{O(log n)}）。CIRG 腳註 1 另提到：「recent classical, slightly subexponential-time attacks on structured lattices using OpenAI's refutation of the Exponential Time Hypothesis」。建議改寫為「在 2026-11 之前……；11/30 之後對結構化格出現漸近但 galactic 的量子結果」。 | R3 https://cirg.org/statements/1/ |
| §1.7 (2) | Regev (2005)：隨機 LWE 至少和最難格問題一樣難 | 需修正 (P2) | 對 **plain LWE** 成立（量子歸約到 GapSVP／SIVP）。但 ML-KEM／ML-DSA 用 **Module-LWE**，其 worst-case 歸約只歸約到 **module lattice** 上的問題（Langlois–Stehlé），而 Anthropic 的新演算法攻擊的正是 module lattice。所以「破解 ML-KEM 至少和破解最難的一般格問題一樣難」不成立。請把保證範圍講清楚。 | R18 https://eprint.iacr.org/2012/090 ・ R3 |
| §1.7 (3) | ML-KEM-768 的 768 = k·n = 3×256；R_q=Z_q[X]/(X²⁵⁶+1) | 正確 | q=3329、k=3。 | R26 |
| §1.7「2026-11 的新進展」(a) | 「vastly more than the best previously known attacks」、galactic | 需修正 (P3) | 同 Ch1：原文為「vastly more computation than the best previously known attacks」。 | R3 |
| §1.7 (b)(c)(d) | Anthropic 自述古典攻擊與 unstructured lattice 量子攻擊無改進；意義是漸近；建議繼續遷移並預期攻擊會被改進 | 正確 | CIRG：「found no improvement in classical…attacks on any mainstream lattice cryptosystems…or in quantum attacks on the unstructured ones」；「reasonable to expect that the attack will be improved in the near future」。 | R3 |
| §1.7（缺漏） | 沒有提到 CIRG 的關鍵限定：漸近優勢發生在**環度 n 變大**時；ML-KEM／ML-DSA 靠增加 rank k 提高安全、n 固定為 256 | 需修正 (P2) | 這是理解「為何現行標準目前沒事」的核心，建議補一句。也可補 CIRG 腳註 2：即使 2¹⁰⁰⁰ 次量子運算也遠低於對最小參數集（ML-KEM-512、ML-DSA-44）的攻擊成本。 | R3 腳註 2、3 |
| §1.7 | 「結構化格的長期信心被削弱，但沒有被攻破」 | 正確 | Anthropic 自述：「lower our long-term confidence in structured lattices, on which both schemes rely」（VentureBeat 引述）。建議加來源。 | R7 |
| §2.1 | 預設 n=4、q=97、e∈[−2,2]（均勻）；main.go 用 m=6；不指定時 m=2n；測試名稱 | 正確 | `DefaultParams()`、`GenerateKey(params, 6)`、`numSamples<1 → 2n`、五個測試名稱皆與程式一致，本機 `go test` 全 PASS。 | R36 |
| §2.2 | KeyGen／Encrypt／Decrypt；子集非空；閾值 24 | 正確 | `count==0 → selected[0]=true`；`threshold = Q/4 = 24`；`w <= threshold || w >= Q-threshold → 0`。 | R36 `lwe.go` |
| §2.2 推導 | w = Σ eᵢ + bit·⌊q/2⌋ (mod q) | 正確 | — | R36 |
| §2.4 | CI 節錄：u/v、`w = 32 − 36 mod 97 = 93`、`46 − 2 mod 97 = 44`、Go 1.22.12 | 無法查證 | 算術一致（−4≡93；44）。但具體隨機值與 Go patch 版本（1.22.12）在 CI log，需登入才能讀。講義已註明「每次隨機」，建議保留。 | R32（僅能確認 job success） |
| §2.4 | 「20/20 成功是必然的（練習 4）」 | 正確 | m=6 → |E|≤12≤23。 | R33 |
| §2.5 | ⚠️「可用 n≤3 toy 示意，實際安全性來自高維，非真實參數」；四個建議場景 | 正確 | 警語充分。建議每個場景標題也加「toy」字樣，並在 index 前端路徑重複（見 index）。 | — |
| §2.5 場景 4 | 解密圓環：w=Σeᵢ+bit·⌊q/2⌋ 兩團點；越過 q/4 邊界即解密錯誤 | 正確 | 與練習 4 的邊界（|E|≤23）一致。 | R33 |
| 練習 1 | U⁻¹=[[2,−3],[−3,5]]；det=1 | 正確 | — | R33 |
| 練習 2 | G⁻¹t=(2.3,0)；(4,2)；距離 √0.45≈0.671 | 正確 (QA 已驗算) | — | R33 |
| 練習 3 | s'=(7,10)；窮舉 169 種 s，滿足殘差 ≤1 的有 (0,1)、(3,5)、(7,10)、(9,9) | 正確 (QA 已驗算) | 重算相同；真 s=(3,5) 的 A·s mod 13=(0,8,3) ✓。 | R33 |
| 練習 4 | bit=0：−24≤E≤24；bit=1：−23≤E≤24；|E|≤23 保證；m≤11；m=12 且全 −2 失敗 | 正確 (QA 已驗算) | 對照 `Decrypt` 的 `<=24`／`>=73` 邊界逐項成立：bit=1 時 E=−24 → w=24 → 判 0。 | R33、R36 |
| 練習 5 | w=93→E=−4；w=44→E=−4 | 正確 | — | R33 |
| 練習 6 | 97⁴=88,529,281；ML-KEM-768 k·n=768、q=3329、centered binomial | 正確 | 「幾秒內可窮舉」為估算（8.9×10⁷ 候選、每個檢查 ≤6 個殘差），合理。 | R33；R26 |
| §4 延伸閱讀 | Regev 論文、Peikert 綜述、Kyber Round 3 規格、Wikipedia、CIRG | 正確 | 皆可開啟；Peikert 標題「A Decade of Lattice Cryptography」✓。 | R35 |

---

## Ch3 三種 NIST 標準演算法與 CNSA 2.0（03-nist-pqc-standards.md）

| 位置 | 原文 | 判定 | 修正建議 | 來源 |
|---|---|---|---|---|
| 檔頭 | 「使用 `cloudflare/circl` v1.6.5」 | 正確 | v1.6.5 是目前最新 release（發布 2026-08-05 UTC，即 08-06 01:04 Asia/Taipei）；其後沒有新 tag（v1.6.4 為 2026-06-22）。 | R13 https://github.com/cloudflare/circl/releases |
| §1.1 | NIST 2024-08-13 發布三份最終標準；名稱、原名、數學基礎 | 正確 | — | R26；https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards |
| §1.1 | SP 800-208 於 2020-10 核准 LMS／XMSS | 正確 | — | R31 |
| §1.1 | Category 1≈AES-128、3≈AES-192、5≈AES-256；ML-KEM-768 與 ML-DSA-65＝Cat 3；SLH-DSA-SHA2-128s＝Cat 1 | 正確 | 類別定義出自 NIST 2016 CFP（NIST PQC FAQ 有提到 security strength categories，但定義文字在 CFP）。建議引 CFP 或 FIPS 本文。 | R26；NIST PQC CFP https://csrc.nist.gov/projects/post-quantum-cryptography |
| §1.2 | KEM 三個操作；32-byte 共享秘密；KEM 不提供身份驗證；先遷 KEM（HNDL） | 正確 | 與 EO 14412 先 key establishment（2030）後 signatures（2031）的順序一致。 | R26 FIPS 203；R10 |
| §1.2 | q=3329、k=3、centered binomial、壓縮、FO transform（implicit rejection）、bit 1 ↦ 約 q/2 | 正確 | — | R26 FIPS 203 |
| §1.2 大小推導 | ek=384k+32；dk=768k+96；c=32(d_u k+d_v)；ML-KEM-768 = 1,184／2,400／1,088 | 正確 (QA 已驗算) | 本機 circl v1.6.5 輸出同。 | R33 |
| §1.3 | ML-DSA 結構、abort、c 為 0/±1 稀疏多項式、Module-LWE＋Module-SIS | 正確 | — | R26 FIPS 204 |
| §1.3 大小 | ML-DSA-65：公鑰 32+320·6=1,952；簽章 48+3,200+55+6=3,309；私鑰 4,032（λ=192、ℓ=5、γ₁=2¹⁹、ω=55） | 正確 (QA 已驗算) | 參數與 FIPS 204 Table 1 相符；本機輸出 1952／4032／3309。 | R26、R33 |
| §1.3 | `mldsa65.SignTo(sk, message, nil, false, signature)` 第 4 個參數 `false`＝不使用 randomized | 正確 | circl v1.6.5 `SignTo(sk, msg, ctx, randomized bool, sig)`，`false` 為決定性簽章。 | R13；R36 |
| §1.4 | SLH-DSA 結構（WOTS+、XMSS、Hypertree、FORS）、stateless 原因 | 正確 | — | R26 FIPS 205 |
| §1.4 大小 | 128s：n=16、h=63、d=7、a=12、k=14、w=16、len=35；簽章 16·491=7,856；公鑰 32；私鑰 64 | 正確 (QA 已驗算) | 與 FIPS 205 相符；本機輸出同。 | R26、R33 |
| §1.5 表 | 三演算法大小與 ECDSA P-256（65/32/64 B） | 正確 | — | R33 |
| §1.5 | CIRG 建議「hybrids that combine schemes based on different mathematical foundations」並請 NIST 標準化更多樣設計 | 正確 | 原文：「We also encourage hybrids that combine schemes based on different mathematical foundations」「strongly recommend that NIST and other bodies prioritize standardizing additional public-key cryptosystems based on diverse designs」。 | R3 |
| §1.6 開頭 | repo README 稱本 lab 為「CNSA 2.0 採用的三個標準」，並稱 SLH-DSA 為「備援簽章」 | 正確 | README 第 5 行與 `cmd/main.go` 輸出「SLH-DSA (備援)」。 | R36 |
| §1.6 表：Key establishment | ML-KEM-1024（所有機密等級） | 正確 | FAQ v2.2：「ML-KEM-1024 for all classification levels」。 | R8 |
| §1.6 表：一般數位簽章 | ML-DSA-87 | 正確 | 但 FAQ 把 ML-DSA-87 定義為「digital signatures **in any use case, including signing firmware and software**」，見下一列。 | R8 |
| §1.6 表：軟體／韌體簽章 | 「LMS 或 XMSS（SP 800-208，stateful）」，且以此對照 SLH-DSA 不在清單 | 需修正 (P1) | 方向對、措辭過強。FAQ v2.2：LMS/XMSS 屬「Algorithms Allowed in Specific Applications」，用於 firmware/software signing，**All parameters approved，LMS SHA-256/192 recommended**；**HSS 與 XMSS^MT 不允許**；**ML-DSA-87 也可用於韌體簽章**，NSA 目前「prefers to see this transition begin now (using LMS and XMSS)」以因應長壽命 root of trust。請改成「LMS／XMSS（允許，NSA 偏好現階段用於長壽命簽章）或 ML-DSA-87」，並加註僅限單樹 LMS/XMSS。 | R8 https://www.nsa.gov/Portals/75/documents/CNSA%20Suite%20documents%2009-2026/CSI_CNSA_2.0_FAQ_.pdf |
| §1.6 表：SLH-DSA「不在 CNSA 2.0 清單」 | — | 正確 | 比講義更強：FAQ 明問「Can I use SLH-DSA (aka SPHINCS+) to sign software?」答「it is not part of CNSA and is not approved for any use in NSS」。建議引這句。 | R8 |
| §1.6 表：AES-256；SHA-384 或 SHA-512 | — | 正確 | — | R8 |
| §1.6 | 「2022 版以 CRYSTALS-Kyber／Dilithium 的 Level V 參數表述，FIPS 發布後即對應 ML-KEM-1024／ML-DSA-87」 | 正確 | 2022 advisory Table III：「Use Level V parameters for all classification levels」，規格欄為 TBD。 | R9 https://media.defense.gov/2025/May/30/2003728741/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS.PDF |
| §1.6 | VentureBeat 稱 NSA advisory 將兩者列為 ML-KEM-1024 與 ML-DSA-87 | 正確 | VentureBeat：「The NSA advisory lists both…as ML-KEM-1024 and ML-DSA-87, the versions CNSS Policy 15 set in March 2025」。 | R7 |
| §1.6 | 「可把 mlkem768 換成 mlkem1024、mldsa65 換成 mldsa87（circl 皆有提供）」 | 正確 | circl v1.6.5 有 `kem/mlkem/mlkem1024` 與 `sign/mldsa/mldsa87`。 | R13（box 上 `go mod` 快取確認） |
| §1.6 時程第一層 | 2022 advisory 依設備類別：軟體／韌體簽章與傳統網路設備 2030 前 exclusively use；瀏覽器／伺服器／雲端、作業系統 2033 | 正確 | 與二手整理一致（簽章與網路設備 2030、其餘最晚 2033）。我未逐頁核對 2022 PDF 的 Timing 表，建議開 R9 再確認一次。 | R9；R34 |
| §1.6 時程第二層 | 「2027-01-01 起新 NSS 採購須支援 CNSA 2.0；2030-12-31 前淘汰無法支援者；2031-12-31 起 CNSA 2.0 為強制使用；NSM-10 目標 2035」 | 需修正 (P2) | 日期正確，且屬 **CNSSP 15**（NSA FAQ v2.2 引用），**不是** EO 14412。但 (1) FAQ 原文是 CNSA 2.0「mandated for use **by** December 31, 2031」，講義寫「起」，語意相反，請改「最遲於 2031-12-31 前」；(2) 引用來源是 CipherStance／qdaycountdown 兩個二手整理，應改引 NSA FAQ v2.2；(3) 與 EO 14412 的 2030／2031 同年同日，需明確區分適用對象，避免混淆（見下一列）。 | R8；R34 https://qdaycountdown.com/trackers/cnsa-2-0-timeline/ |
| §1.6 時程（缺漏） | 未提 EO 14412 | 需修正 (P1) | EO 14412（2026-06-22，Federal Register 06-25）：HVA 與 high impact systems（**不含 NSS**）於 **2030-12-31** 前完成 PQC key establishment、**2031-12-31** 前完成 PQC digital signatures；FAR Council 須提案要求 covered contractors 於 2030-12-31 前符合 FIPS。補一個「適用對象」欄（NSS／CNSSP 15 vs 非 NSS 聯邦系統／EO 14412）。 | R10 https://www.whitehouse.gov/presidential-actions/2026/06/securing-the-nation-against-advanced-cryptographic-attacks/ ・ R7 |
| §1.6 末段 | 「repo README 的『2025 開始、2030 金鑰建立、2033 簽章』表格是簡化」 | 正確 | `mlkem/notes.md`：「時間線：2025 年開始遷移，2030 年前完成」；README 另列類似表格。 | R36 |
| §1.7 NSA advisory | 對象為 NSS；「immediately accelerate」；理由為前沿 AI（官方用語 SI）責任揭露；advisory《Immediate Actions to Push Toward Post-Quantum》六項行動；未設新期限 | 正確 | 新聞稿原文：「NSA advises National Security Systems (NSS) owners, operators, and vendors to immediately accelerate the transition…」；VentureBeat：「lists six actions in order and sets no new deadline」。 | R5、R7 |
| §1.7 聯合聲明 | 「recent SI advances do not present an immediate and widespread threat to that cryptography」 | 正確 | Breaking Defense 逐字相符。 | R6 |
| §1.7 OpenAI × Anthropic | 各自發現；不影響 NIST PQC；非立即威脅；與 Anthropic lattice 論文無關；遷移提前到 2027 上半年；細節未公開 | 正確 | 聲明原文：「separately found weaknesses in some of the cryptography that protects the internet…do not affect NIST's post-quantum standards…unrelated to Anthropic's recent papers on lattice cryptography…first half of 2027 with critical systems finishing migration earlier」；「not publishing our methods」。 | R4 |
| §1.7 | VentureBeat 稱 advisory 將 P-384、P-521 以外橢圓曲線列為未核准；hol.org 強調並未宣稱已被攻破 | 正確 | 一手對照：advisory 的 inventory 步驟列出「algorithms not approved in CNSA 2.0 or CNSA 1.0（DSA、elliptic curves other than P-384 or P-521、EdDSA、deprecated DH groups、pairing-based…）」。 | R25 https://hol.org/blog/nsa-post-quantum-advisory ・ R7 ・ R30 |
| §1.7 | Valsorda 推測威脅可能不需量子電腦，NSA 未證實 | 正確 | VentureBeat：Valsorda 推論 P-256、X25519 等 256-bit 曲線「likely broken or significantly weaker than we thought」，NSA 未確認。建議明寫這是**推測**。 | R7 |
| §1.7（缺漏，建議補） | 未提 NIST 12/3 聲明；未提官方與業界對「是否被破」的相反說法 | 需修正 (P3) | NIST 2026-12-03：「remains confident in the security of our post-quantum cryptography standards」並「will soon release a revised and more aggressive deprecation timeline」。業界：Cloudflare CEO Prince「Assume anything that uses RSA or Elliptic Curve cryptography」；前 NSA 官員 Rob Joyce：「There is no break of RSA. Elliptic curve crypt is still solid.」兩者並陳，才符合「無公開證據；細節未揭露」的定調。 | R12 https://www.nist.gov/pqc/nist-statement-implications-recent-research-cryptographic-security ・ R6 |
| §1.7 結論 | 「NIST PQC 標準目前仍被官方與業界評估為安全；沒有任何公開證據顯示特定演算法已被實際攻破」 | 正確 | 與 NIST、CIRG、OpenAI／Anthropic 聲明一致。 | R12、R3、R4 |
| §1.8 | 遷移五步驟；先上 hybrid KEM（X25519MLKEM768） | 正確 | NSA 新聞稿的行動清單含盤點、優先處理韌體簽章與 hardware root of trust、採購指定 CNSA 2.0、更換設備、crypto-agility。補充（P3）：CNSA 2.0 本身**不要求** hybrid（FAQ：NSA 不要求 NSS 開發者使用 hybrid certified products）。 | R5、R8 |
| §1.8 | 引用「NIST IR 8547（初稿）」連結 `…/8547/ipd` | 需修正 (P2) | IR 8547 已於 **2026-10-27 發布 final**；ipd 連結仍可開但已被取代。改連 final，並註明：final 將量子脆弱 public-key 演算法定為 2030 後 deprecated、2035 後 disallowed，且說明不改變 EO 14412 的較早期限；NIST 又於 12/3 表示將發布更積極的 deprecation 時程。 | R11 https://csrc.nist.gov/pubs/ir/8547/final ・ R12 |
| §2.1 | 程式結構表；`go.mod` 宣告 `go 1.25.0`、circl v1.6.5；README 寫 v1.5.0 | 正確 | `go.mod` 第 3 行 `go 1.25.0`；`README.md:107` 寫 v1.5.0。 | R36 |
| §2.3 | CI 輸出大小；測試名稱（KeyGeneration、EncapsulateDecapsulate、SignVerify、TamperDetection、MultipleKeyPairs、Sizes）全部 PASS | 正確 | 本機重跑 PASS，測試函式名稱皆存在（分佈在三個套件）。 | R33 |
| §2.3 | 「go1.25.14 linux/amd64」；SLH-DSA `TestSignVerify` 約 0.99 s；ML-DSA 0.00 s | 無法查證 | 這兩項在 CI log（需登入）。本機同測試為 1.17 s／0.00 s，數量級一致。 | R32、R33 |
| 練習 1 | ML-KEM-1024 ek=1,568、dk=3,168、c=1,568；與 `mlkem/notes.md` 一致 | 正確 | `notes.md:42` 同。 | R26、R36 |
| 練習 2 | ML-DSA 公鑰 32+320k；ML-DSA-87＝2,592 | 正確 | — | R26 |
| 練習 3 | SLH-DSA 簽章四個組成：16＋2,912＋3,920＋1,008＝7,856 | 正確 | — | R26 FIPS 205；R33 |
| 練習 4 | X25519MLKEM768：client 32+1,184=1,216；server 32+1,088=1,120；合計多約 2.3 KB | 正確 | 增加量 1,184＋1,088＝2,272 B。 | R33 |
| 練習 5 | 「若要對齊 CNSA 2.0 應選：LMS 或 XMSS（SP 800-208）」 | 需修正 (P1) | 改成「LMS 或 XMSS（允許）或 ML-DSA-87；只准單樹，HSS／XMSS^MT 不允許；NSA 推薦 LMS SHA-256/192」。「NSA advisory 特別要求優先處理韌體 root of trust」正確（新聞稿：「Prioritize quantum-resistant firmware signatures and hardware roots of trust」）。 | R8 ・ R5 |
| 練習 5 | 「不受 CNSA 約束時 SLH-DSA 免 state 管理」 | 正確 | 加註（P3）：在 NSS 內 SLH-DSA 不被核准。 | R8 |
| §1.8 第 4 點 | 「韌體簽章評估 LMS/XMSS（state 管理）或 SLH-DSA」 | 需修正 (P3) | 若對象是 NSS，SLH-DSA 不被核准，應加限定語。 | R8 |
| 練習 6 (a)(c) | (a) ML-KEM 不能取代 ECDSA 憑證；(c) OpenAI／Anthropic 並未證實 ECDSA 被破解 | 正確 | — | R26、R4 |
| 練習 6 (b) | 「NSA 要求所有聯邦機構在限期內完成遷移」判錯，理由「未訂新期限」 | 需修正 (P1) | 答案方向對（NSA advisory 對象是 NSS、沒有新期限），但「聯邦機構沒有限期」會誤導：EO 14412 已對 non-NSS 聯邦 HVA／high impact systems 設 2030／2031 期限。請改成「12/2 NSA advisory 本身沒有新期限；NSS 依 CNSSP 15（2027／2030／2031），其餘聯邦系統依 EO 14412（2030／2031）」。 | R10 ・ R7 |
| §4 延伸閱讀 | NSA CNSA 2.0 Algorithms 連結（2022/Sep/07 路徑） | 需修正 (P2) | 該網址失效（WebFetch 404；curl 403）。改連 R9，並新增 FAQ v2.2（R8）。 | R9 ・ R8 |
| §4 延伸閱讀 | NSA 新聞稿、Breaking Defense、OpenAI 聲明、circl、pq-crystals、sphincs.org、FIPS | 正確 | 可開啟。Breaking Defense 對 curl 回 403（機器人封鎖），經 WebFetch 讀到全文。 | R5、R6、R4 |

---

## Ch4 比特幣案例：SHA-256 誠實實驗與量子威脅（04-bitcoin-sha256.md）

| 位置 | 原文 | 判定 | 修正建議 | 來源 |
|---|---|---|---|---|
| §1.1 | 「**沒有任何演算法**攻破 Bitcoin」 | 需修正 (P2) | 加「公開」：「沒有任何**公開**演算法攻破 Bitcoin」。12/2 起官方稱有未公開細節的發現。 | R4、R5 |
| §1.1 | 真正威脅是 Shor 對 secp256k1 ECDSA／Schnorr，不是 SHA-256；CRQC 目前不存在 | 正確 | — | R1；R6（「doesn't yet exist (at least to public knowledge)」） |
| §1.2 表 | Bitcoin 密碼學元件對應量子工具；SHA-256d；HASH160＝RIPEMD-160(SHA-256(pubkey))；Taproot＝Schnorr（BIP-340／341） | 正確 | — | https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki ・ https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki |
| §1.3 | 幾何分布：E[T]=2ⁿ、Var≈4ⁿ、σ≈2ⁿ；2 次平均的標準差≈0.71×期望值 | 正確 | 重算 σ(10 bits)=1023.5、σ/√2=723.7。 | R33 |
| §1.3 | 「比值落在 0.1～2 倍之間完全正常」 | 正確 | 補充（P3）：兩次平均服從 Gamma(2) 而非常態，n=6 的比值 0.117 對應下尾機率約 2.4%，16 個點中出現一個並不離譜；但「約 1.2σ」是常態近似，下尾其實更罕見。 | R33 |
| §1.4 表（16 列） | 平均嘗試次數、比率；擬合 `log₂(嘗試次數) ≈ 1.0277×n − 0.5373` | 正確 | **我用同一支程式、同參數在 box 上重跑，16 個平均值、比率與擬合係數逐位一致**（含 n=7 的 269.5、n=16 的 76,847.0）。n=2 的比率 1.125 在表中寫 1.13，屬四捨五入。 | R33 |
| §1.4 | CI：job「Go SHA-256 Experiments」、commit `338047c5`、14:50 Asia/Taipei、`--max-bits=16 --trials=2` | 正確 | API：job 名稱、`head_sha=338047c5…`、06:50Z；workflow 檔 `pqc-02-sha256-experiment.yml` 第 44 行確為 `--max-bits=16 --trials=2`。 | R32、R36 |
| §1.4 | VERDICT「實驗結果」表（10 bits ~1,024、15 bits ~32,768、20 bits ~1,048,576）與理論相同、非實測；CI 沒跑到 20 bits | 正確 | `VERDICT.md` 確如此。 | R36 |
| §1.5 | 2²⁵⁶/(5×10²⁰ H/s)≈2.32×10⁵⁶ s≈7.3×10⁴⁸ 年；約 5.3×10³⁸ 倍宇宙年齡；VERDICT 的 ~10⁴⁷ 年／10³⁷ 倍是錯的 | 正確 (QA 已驗算) | 7.338×10⁴⁸、5.317×10³⁸。`500 EH/s` 為程式假設值，講義已註明；若要引用現況算力需另附來源（P3）。 | R33 |
| §1.5 | Grover 2¹²⁸/10⁹≈1.08×10²² 年；VERDICT 的 ~10²¹ 年是錯的 | 正確 | — | R33 |
| §1.5 | 外推 1.0277×256−0.5373≈262.6；約 2²⁶³；500 EH/s 需 6.9×10⁵⁰ 年；比理論多 2^6.55≈94 倍 | 正確 (QA 已驗算) | 262.554、2^6.554＝93.96、6.894×10⁵⁰；與程式輸出一致。 | R33 |
| §1.6 | 不能壟斷挖礦的三層理由（√加速；oracle 極深、必須序列；區塊 10 分鐘窗） | 需修正 (P3) | 第 3 點未量化，且在講義自己的假設（10⁹ oracle/s）下反而不成立：每區塊約 3×10²³ 次 hash（程式輸出），Grover 約需 √(3×10²³)≈5.5×10¹¹ 次序列 oracle，在 10⁹/s 下約 550 秒，與出塊時間同量級。真正的限制是**單次 oracle 需要完整容錯 SHA-256d 電路，時脈與成本遠高於 ASIC**（第 2 點）。建議第 3 點改為量化版或併入第 2 點。 | R33（用講義／程式自身數字重算） |
| §1.6 | 程式中「70+ leading zero bits (2024)」無來源，不引用 | 正確 | 另發現程式自相矛盾：同段列出每區塊約 3×10²³ 次 hash≈2⁷⁸，與「2⁷⁰」不符。 | R36 `grover_analysis.go:109-110` |
| §1.7 | P2PK、地址重用、P2TR 曝光公鑰；P2PKH／P2WPKH 未花費前只暴露 HASH160；on-spend 窗口 | 正確 | Bitquery 估計約 530 萬 BTC（26%）位於公鑰已上鏈的位址，可補作量化背景。 | R1；R22 |
| §1.7 資源估計（Google） | 「< 1,200 邏輯 qubit／< 9,000 萬 Toffoli，或 < 1,450／< 7,000 萬…少於 50 萬物理 qubit」 | 需修正 (P3) | 同 Ch1：原文用 ≤；補「以 zero-knowledge proof 驗證、未公開攻擊細節」。 | R1 https://arxiv.org/abs/2603.28846 |
| §1.7 資源估計（Oratomic） | 最少約 1 萬原子 qubit；約 2.6 萬 P-256 數天；整體「數天到數年」 | 需修正 (P3) | 「數年」為推算，非原文；見 Ch1 同列。 | R2 |
| §1.7 現況 | IBM Condor 1,121（Ars）；容錯量子電腦尚未實現 | 需修正 (P3) | 同 Ch1，標出 2023 年份與「物理 qubit」。 | R29 |
| §1.7 緩解方向 | BIP-360（P2MR, Status: Draft）移除 Taproot key-path spend；討論 PQ 簽章 | 需修正 (P3) | 事實正確（BIP-360 v0.12.1，Draft，Pay-to-Merkle-Root）。但請補上 BIP 自己的限定：P2MR 只抵禦 **long exposure** 攻擊，**不**防 mempool 內的 short exposure（on-spend）攻擊，後者「may require the introduction of post-quantum signatures」。否則讀者會以為 P2MR 解決 §1.7 開頭講的 on-spend 窗口。 | R23 https://raw.githubusercontent.com/bitcoin/bips/master/bip-0360.mediawiki |
| §1.8 第 1 列（暴跌） | BTC 12/2 後由約 $59,000 跌至 12/4 晚 $41,717（約 −30%）；Hyperliquid 強平約 $1.9B（至 12/5 12:00 UTC）、借貸協定清算約 $1.07B | 需修正 (P3) | 數字與 Bitquery 一致（$59,236→$41,717；$1.9B；$1.07B）。但：(1) $41,717 是 **Hyperliquid 成交價、時間為 12/4 23:05 UTC（＝12/5 07:05 Taipei）**，請標明場所與時區；(2) 單一來源（Bitquery 自家調查），建議再補一個價格來源；(3) 可補 **Farside：12/3 美國現貨 BTC ETF 淨流出 $715.6M**（IBIT −420.4、FBTC −203.6）；(4) 12/5 跌破 $41k 的數字本報告未找到一手來源，**無法查證**，如要寫需另附來源。 | R22 https://bitquery.io/investigations/bitcoin-crash-quantum-warning-liquidations ・ R24 https://x.com/FarsideUK/status/2128716340315717959 |
| §1.8 第 2 列 | 修正「NSA/CISA/白宮要求聯邦機構限期完成遷移」→「NSA advisory 對象是 NSS，未訂新期限；聯合聲明 do not present…」 | 需修正 (P1) | 這個「修正」本身會過度修正：EO 14412 確實對非 NSS 聯邦系統設有 2030／2031 期限，只是不是 NSA 12/2 advisory 設的，也不是新的。改寫成「ANALYSIS.md 把 12/2 advisory 說成設了聯邦期限是錯的；聯邦期限來自 2026-06 的 EO 14412，適用非 NSS 系統」。 | R10 ・ R7 ・ R6 |
| §1.8 第 3 列 | P=BQP 錯誤定義；Shkreli、Roberts、Chen | 正確 | — | R20、R21 |
| §1.8 第 4 列 | Anthropic lattice 論文（11/30）；CIRG 評估 galactic；與 Bitcoin 無直接關係 | 正確 | Bitcoin 不用格密碼。 | R3 |
| §1.8 第 5 列 | 12/5 OpenAI × Anthropic 聯合聲明 | 正確 | — | R4 |
| §1.8 第 6 列 | ECDSA：無公開證據；NSA 把 P-384／P-521 以外曲線列為 CNSA 未核准；Valsorda 推測 | 正確 | 建議補 Prince／Joyce 相反說法以保持平衡（見 Ch3）。 | R6、R7、R25 |
| §1.8 第 7–10 列 | 1,000–2,000 qubit 僅適用 superconducting；10–15 年刪除；年數修正；VERDICT 表改 CI 數據 | 正確 | 與前述各項一致。 | R33 |
| §1.9 VERDICT 第 2 列 | 「SHA-256 被破解了嗎？**否。**」 | 需修正 (P2) | 證據強度與 ECDSA 列不一致：ECDSA 寫「無公開證據」，SHA-256 卻寫死「否」。12/2 的未公開發現同樣沒有排除。建議「**無公開證據顯示被破解**；Grover 只把 preimage 削弱到約 2¹²⁸」。 | R4、R5 |
| §1.9 其餘列 | 比特幣有長期量子風險（簽章層）；不需立即恐慌但應開始準備 | 正確 | 與官方「非立即且廣泛的威脅」及「加速遷移」兩者並陳。 | R6、R12 |
| §2.1 | 旗標與預設：`--max-bits` 預設 20、`--trials` 預設 3、`--csv`、`--grover-only`；CI 用 16／2 | 正確 | `cmd/main.go` 第 14–17 行；workflow 第 44 行。 | R36 |
| §2.2 | toy_shor 週期用古典方法；電路為示意；程式印出與比特幣無關 | 正確 | — | R36 |
| §2.3 | 程式輸出要過濾的敘述清單 | 正確 | 逐條在 `grover_analysis.go:109–147` 找到。 | R36 |
| 練習 1 | σ≈1,023.5；2 次平均 σ≈724；1,633.5 偏離約 610 <1σ；n=6 約 1.2σ | 正確 | 偏離 609.5；n=6 偏離 56.5，σ/√2＝44.9→1.26σ。 | R33 |
| 練習 2 | 2²⁵⁶＝1.158×10⁷⁷；→2.316×10⁵⁶ s；→7.34×10⁴⁸ 年；5.3×10³⁸ 倍 | 正確 (QA 已驗算) | — | R33 |
| 練習 3 | 262.55；2^6.55≈94；6.9×10⁵⁰ vs 7.3×10⁴⁸ | 正確 (QA 已驗算) | — | R33 |
| 練習 4 | slope 0.95 → 2^0.95≈1.93；不能宣稱 SHA-256 較弱 | 正確 | 2^0.95＝1.932。 | R33 |
| 練習 5 | (a) 是 (b) 否 (c) 是 (d) 是 | 正確 | — | R22、R23 |
| 練習 6 | 參考改寫（SHA-256 沒被破解…ECDSA 無公開證據…NSA 針對 NSS…） | 需修正 (P2) | 第一句「SHA-256 沒有被破解」同上，改成「沒有公開證據顯示 SHA-256 被破解」。「NSA 未訂新期限」之後補「（non-NSS 聯邦系統另有 EO 14412 期限）」。 | R10 ・ R4 |
| §4 延伸閱讀 | 白皮書、BIP-340／341／360、Babbush、Oratomic、Bitquery、OpenAI、NSA、CIRG、repo 連結 | 正確 | 連結皆可開啟；Oratomic 標題「Shor's algorithm is possible with as few as 10,000 reconfigurable atomic qubits」逐字相符；Babbush 副標可補。 | R1、R2 |

---

## 特別查證項目（任務指定）

| # | 指定查證項 | 結果 | 說明 |
|---|---|---|---|
| 1 | CNSA 2.0 要求 ML-KEM-1024、ML-DSA-87、LMS/XMSS（韌體）；SLH-DSA 不在清單 | **大致正確，LMS/XMSS 措辭需修** | ML-KEM-1024、ML-DSA-87 ✓；SLH-DSA「not part of CNSA and not approved for any use in NSS」✓。LMS/XMSS 是「允許用於韌體／軟體簽章」，ML-DSA-87 亦可用於韌體簽章；HSS／XMSS^MT 不允許（R8）。 |
| 2 | CNSA 2.0 時程三個日期 | **正確（出處為 CNSSP 15 經 NSA FAQ v2.2）** | 2027-01-01（新採購）、2030-12-31（無法支援者淘汰）、2031-12-31（mandated for use **by**）。講義的「起」要改「前」；來源改引 NSA FAQ。 |
| 3 | EO 14412：2030-12-31 key establishment、2031-12-31 signatures | **事實正確，但講義漏寫** | 適用 HVA／high impact systems，**不含 NSS**；FAR 對 contractors 2030-12-31（R10）。講義 Ch3、Ch4、index 皆需補。 |
| 4 | circl 最新版 v1.6.5 | **正確** | 發布 2026-08-05T17:04:08Z；無後續 tag（R13）。 |
| 5 | Grover 已證最佳（BBBV 1997） | **正確，建議補 BBBV** | BBBV 1997 給 Ω(√N)；Zalka 1997/1999 給精確 (π/4)√N；皆為 oracle 模型（R14、R15）。 |
| 6 | ECDLP 256-bit 古典約 128-bit | **正確** | SP 800-57；Pollard rho √(πn/4)（R17）。 |
| 7 | exact CVP NP-hard；近似／BDD 在密碼學因子未證 NP-hard | **正確** | van Emde Boas 1981；近似因子約 √n 在 NP∩coNP（R19）。 |
| 8 | P=BQP 定義 | **正確** | R20。 |
| 9 | Google arXiv:2603.28846 | **數字正確，符號與細節需修** | ≤1200／≤90M、≤1450／≤70M、<500k 物理 qubit；原文用 ≤；以 ZK proof 驗證、細節未公開（R1）。 |
| 10 | Oratomic arXiv:2603.28627 | **正確，「數年」為推算** | ~10k–26k 物理 qubit；26k → P-256 數天；最快約 10 天；RSA-2048 慢 1–2 個數量級（R2）。 |
| 11 | NSA 12/2 advisory 對象 NSS、無新期限；聯合聲明 | **正確** | R5、R6、R7。 |
| 12 | CIRG 11/30：galactic、>2¹⁰⁰⁰（ML-KEM-512） | **galactic 正確；講義沒寫 2¹⁰⁰⁰** | CIRG 腳註 2：「even (say) 2¹⁰⁰⁰ quantum operations would be far below its cost for the smallest parameter sets (ML-KEM-512 and ML-DSA-44)」。 |
| 13 | OpenAI＋Anthropic 12/5 聯合聲明 | **正確** | R4。 |
| 14 | Farside ETF 淨流出 $715.6M（12/3）、BTC ~$60k→<$41k | **ETF 正確；<$41k 無一手來源** | Farside：12/3 總淨流量 −715.6（IBIT −420.4）；Bitquery：$59,236→$41,717（Hyperliquid, 12/4 23:05 UTC）。「12/5 跌破 $41k」未找到來源（R22、R24）。 |

## 「toy 示範被誤認為真加密」措辭檢查

| 位置 | 結果 |
|---|---|
| Ch2 §2.1「程式明確標示僅供學習，非實際安全」、§2.5 ⚠️ 警語、練習 6 | 充分，無誤導。 |
| index「視覺化／前端路徑」、「快速開始」 | **缺 toy 警語**（P2）。 |
| Ch2 §1.3「trapdoor 思想」 | 可能讓人以為 ML-KEM 私鑰是 good basis（P2，見上）。 |
| Ch3 §2「mlkem768 demo」 | circl 是真實作，但本 lab 非 CNSA 2.0 合規；講義已明寫，OK。 |
| Ch1 §2.1 toy_shor | 已明寫「不是能真正分解 15 的 Shor 電路」，OK。 |
| 全講義 | 未見「toy LWE＝可用加密」的字句。 |

## 與 CI 不符的數字

**沒有發現。** Ch0 counts、Ch2 w=93／44 的算術、Ch3 大小、Ch4 16 點表與擬合，全部和 CI 設定或本機復現一致。僅以下兩類無法直接比對（log 需登入）：Ch2 §2.4 的隨機 u／v 數值與 Go 1.22.12、Ch3 §2.3 的 go1.25.14 與 0.99 s。

## 判定統計

依各章表格列統計（共 200 列；「特別查證項目」與「toy 措辭檢查」兩個補充表不計入）：

| 章節 | 正確 | 正確 (QA 已驗算) | 需修正 | 無法查證 | 合計 |
|---|---|---|---|---|---|
| index.md | 8 | 1 | 8 | 0 | 17 |
| Ch0 | 23 | 2 | 1 | 0 | 26 |
| Ch1 | 32 | 0 | 6 | 0 | 38 |
| Ch2 | 20 | 5 | 6 | 1 | 32 |
| Ch3 | 37 | 3 | 9 | 1 | 50 |
| Ch4 | 23 | 4 | 10 | 0 | 37 |
| **合計** | **143** | **15** | **40** | **2** | **200** |

需修正 40 列中，P1 共 8 列、P2 共 14 列、其餘為 P3（見各列標註）。

## 建議優先處理順序（P1）

1. **EO 14412 漏寫（index、Ch3 §1.6、Ch3 練習 6b、Ch4 §1.8 第 2 列）**：我們的「修正」不能過度修正成「聯邦沒有期限」。
2. **CNSA 2.0 韌體簽章（index #9、Ch3 §1.6 表、Ch3 練習 5）**：LMS/XMSS 是「允許」，ML-DSA-87 也可；HSS／XMSS^MT 不允許。
3. **Ch2 §1.7 (1)**：「量子攻擊對 LWE 只比古典稍好」已被 11/30 事件推翻（需限定時間與範圍）。
