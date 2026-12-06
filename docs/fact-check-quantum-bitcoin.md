# Fact-check 底稿：量子/比特幣敘事 + CI/CD 量子平台
核實者：jounalist · 更新：2026-12-06（Taipei）
原則：不捏造數據、每條附來源；標明「核實」vs「待查」。

---

## A. 「破解算法讓比特幣狂跌」——不成立
- 無任何演算法實際破解比特幣。12/3–12/4 BTC 約 $59k→$42k（約 −30%），觸發點：
  - 12/2 NSA／CISA／白宮 ONCD 聯合聲明：要求國安系統加速遷移 PQC，明講「不構成立即且廣泛的威脅」，未點名比特幣、未宣稱攻破。
  - 11/30 Anthropic 四篇 lattice 理論論文：衝擊 NIST PQC module-lattice 假設；21 人 Cryptography Incident Review Group（含 Dan Boneh、Matthew Green）評成本「galactic」，結論「繼續遷移即可」；比特幣不用 lattice。
  - 12/4 Martin Shkreli 於 X 宣稱 OpenAI 證出 P=BQP → OpenAI 的 Dan Roberts 公開否認；「AI 破 RSA-2048」經 FT 查證為假，且比特幣不用 RSA。
- 跌幅放大主因：槓桿強平（Hyperliquid 一天約 $1.9B，多單為主）＝行情敘事，與密碼學被攻破無關。
- 來源：Bitquery 鏈上調查 https://bitquery.io/investigations/bitcoin-crash-quantum-warning-liquidations ；AInvest 12/5 https://www.ainvest.com/news/bitcoins-quantum-scare-was-a-360-billion-margin-call-2612/

## B. 攻擊面：選錯標的
- 量子威脅面是「簽章」ECDSA／Schnorr over secp256k1（Shor 從 public key 反推 private key），不是 SHA-256。
- SHA-256（挖礦／hash）只面對 Grover：平方根加速，約剩 128-bit 安全性，遠超實際可攻破範圍。
- lab 只能做 reduced-round SHA-256／toy ECDSA，標明「削弱 ≠ 攻破」、「理論界限」，不得寫成攻破真實鏈。

---

## C. CI/CD 量子平台可行性

### C1. IBM Quantum
- Composer 是網頁 GUI（拖拉電路），本就不是 CI/CD runner；自動化走 `qiskit-ibm-runtime`（REST API 不綁語言，可 curl／Go）。
- 「舊 CI 壞掉」真正原因（更正時間軸，別混寫）：
  - **主因（已發生）**：`ibm_quantum` channel ＋ IBM Quantum Platform **Classic 已於 2025-07-01 sunset**；官方 release note：ibm_quantum channel 不再支援，已存帳號/資料無法存取，改用 `ibm_quantum_platform` channel。
    - 來源：https://quantum.cloud.ibm.com/docs/api/qiskit-ibm-runtime/release-notes ；PR #2205 https://github.com/Qiskit/qiskit-ibm-runtime/pull/2205
  - **2026-11-21 是另一回事**：QRMI 遷移指南的「Qiskit Runtime Service API → IBM Quantum Compute Service API 改名、環境變數前綴改掉，legacy 名稱沿用到 2026-11-21」＝命名相容期，非 channel/token 死線。
    - 來源：https://qiskit-community.github.io/qrmi/migration/index.html
- 新流程：IBM Cloud 建 instance → 取得 API key + CRN → `channel=ibm_quantum_platform`。
- 額度：Open（免費）方案真機額度極少（約 10 分鐘／28 天滾動，會排隊），真機當常跑 pipeline 不穩；simulator 為主。
  - 來源：https://apis.io/providers/ibm-quantum/ （Open 10 分鐘/28 天）
  - 待查：IBM Open Plan 真機分鐘數會調整，使用前以官方 plans 頁為準。

### C2. Classiq
- CI/CD：原生支援 M2M（OAuth2 client credentials）非互動登入，官方給了 GHA 範例：`CLASSIQ_CLIENT_ID`／`CLASSIQ_CLIENT_SECRET` 放 GHA secrets，`classiq.authenticate()` 自動靜默登入、無瀏覽器。
  - 來源：https://docs.classiq.io/user-guide/authentication/m2m-authentication
- OpenQASM：execution 直接吃 OpenQASM 2.0／3.0 字串（`quantum_program_from_qasm()` / `ExecutionSession.sample()`）；預設 backend 為 Classiq 自家 simulator，不需額外 provider 憑證。
  - 來源：https://docs.classiq.io/sdk-reference/execution
- 語言：只有 Python SDK（`pip install classiq`），無 Go／Rust 原生 client → 此條避不開 Python，須在 README 標「因無原生替代，必要 Python 例外」。
  - 來源：https://pypi.org/project/classiq/
- **免費額度（重要／政策近期變動）**：
  - `/latest` 版註冊頁仍寫「可免費用於非商業用途，註冊即可」。
  - **但目前現行 docs 已改為：平台「邀請制（invitation only）；目前不提供非商業免費存取」**，需走 Contact Us 表單申請。
    - 來源（現行）：https://docs.classiq.io/getting-started/registration_installations.md ；https://docs.classiq.io/getting-started
  - 研判：Dennis 既有帳號，可能仍在舊授權下可用；但「新開帳號免費非商業」官方已關閉。使用前請本人到 platform.classiq.io 確認自己帳號的方案/額度（SDK `pip install` 免費，但執行額度綁帳號方案）。
  - 待查：M2M client id/secret 可能需向 Classiq 申請開通，請本人確認帳號是否具此權限。

- **更新（2026-12-06，Dennis 回報）**：Dennis 帳號方案為 **Academic access**（即 program/invite 制的非商業免費入口；自助免費已關）。
  - 學術使用者 backend **預設走 Classiq-Azure 整合、不需自備憑證**（Classiq simulator＋Azure Quantum 上 IonQ/Rigetti/Quantinuum 模擬器可直接跑；真機才切「用自己的憑證」）。來源：https://docs.classiq.io/latest/user-guide/execution/cloud-providers/azure-backends/ ；https://www.classiq.io/academia ；https://www.eetimes.com/classiq-microsoft-team-on-quantum-computing-for-academia/
  - 仍待 Dennis 後台確認（不捏數字）：(a) M2M client id/secret 是否已開通（學術方案不一定預設有）；(b) execution budget 剩餘（Classiq 有 budget 管理機制 https://docs.classiq.io/user-guide/execution/budget-management ）。
  - CI 起步結論：先用 simulator（免憑證）即可，不卡在額度未知；真機與 M2M 待帳號權限確認。

---

## D. 憑證處理（資安）
- IBM API key/CRN、Classiq client id/secret 一律由 Dennis 本人放入 repo Settings → Secrets（GHA Encrypted Secrets），或 1:1 處理；不得貼群組、不得寫進 code。
- real-QPU workflow：用 `workflow_dispatch` 或 Environment protection（需核准），不用 `pull_request`/`pull_request_target`；`permissions:` 最小化；third-party actions pin by commit SHA；真機 job 設 timeout。

---

## E. 背景：Intel 收購 Classiq（核實通過，來源為 Intel 官方）
- 2026-10-26 Intel 宣布已簽定併購協議收購 Classiq；交易待法規核准，**預計 2027 上半年完成**；在交割前兩家公司各自獨立營運。來源（主要）：Intel 新聞稿 https://www.intc.com/news-events/press-releases/detail/1784/intel-to-acquire-classiq-to-create-a-full-stack-quantum
- 價格：Intel 未公布；以色列媒體報約 **$2.2B–$2.3B**（Globes $2.2B；Calcalist/Ynet/Haaretz 約 $2.3B）。來源：Globes https://en.globes.co.il/en/article-intel-buys-israeli-quantum-computing-co-classiq-for-22b-1001560921 ；Calcalist https://www.calcalistech.com/ctechnews/article/rygzvmpngg
- Intel 聲明「交割後將持續支援 Classiq 既有多平台整合、維持 modality／hardware-agnostic 的開放生態」。
- **判讀（避免過度歸因）**：Classiq 註冊轉為 invite-only／非商業免費「目前不提供」與收購時間點相近，但官方未把政策收緊明確歸因於收購，故底稿標為「時間相關、非官方證實之因果」。免費/額度現況仍以 Dennis 帳號後台為準。

---

## F. Classiq CI 憑證取捨（CTO 定序，2026-12-06）＋目標 repo
- **目標 repo：dennislee928/QASM**；本底稿併入主 PR 的 `docs/fact-check-quantum-bitcoin.md`，由 CTO 的 cloud agent 統一收口，走 review（不另開競爭 PR）。
- **憑證優先序**：
  1. **首選 M2M**（client id/secret）——需 Dennis 本人確認 academic 方案是否可開（platform.classiq.io → Profile → SDK Configuration）。M2M 通常為 enterprise provision，academic／個人方案不一定含。
  2. **Fallback（風險較高，非預設）**：互動登入一次後，將 `~/.config/classiq/config.env` 的 token 放進 GHA secret 供 headless 使用。代價：個人憑證進 CI、會過期需輪替。**Gate：須 RD-Security 風險評估簽字 ＋ Dennis 明確同意，否則 Classiq 這條 CI 不接自動化，只跑互動快取。**
- **用途限制（驗收檢查）**：academic access 綁**非商業用途**；README／講義標明「Classiq 執行依 academic access，僅限非商用」。真機／真憑證未到位前，CI 綠燈只認 simulator 結果。

---

## G. 帳號後台佐證（2026-12-06）
- platform.classiq.io Profile 顯示 **Plan: Academic Access**（已由帳號持有人後台佐證，非推測）。※ 個資（姓名/email/機構/role）不入本文件。
- **ToS 比「非商業」更嚴**：帳號「僅供本人個人使用（only be used by me personally, for my own personal use），且不得用於任何商業或營利用途」。
  - 推論：Classiq 憑證**限帳號持有人本人使用**，不只是非商用。CI 設計須保證「只有本人觸發的 run 會動用 Classiq 憑證」：憑證只放 QASM repo Encrypted Secrets（fork PR 預設拿不到）、Classiq workflow 僅 `workflow_dispatch`／Environment 保護、不給任何非本人路徑觸發。
  - README／講義標：「Classiq 執行依 Academic Access，限帳號持有人本人、非商業用途」。
- **M2M 仍未佐證**：Profile 頁未顯示 SDK Configuration 區塊；需另看 platform.classiq.io 的 **SDK Configuration／Client Credentials** 頁確認能否產 client id/secret。未確認前，CI 的 Classiq 僅跑 simulator／互動快取。

## H. 憑證選序（RD-Security 簽核，2026-12-06）
- **M2M 為唯一建議的自動化路徑；config.env 個人 token 預設不批准。**
- config.env token 風險：綁整個 Classiq 帳號的 personal credential、非 scoped service account；外洩等於帳號被接管，無法像 M2M secret 獨立撤銷、過期須本人重登輪替。
- 若 academic 開不了 M2M 而要用 fallback，須全數滿足才放行：(1) token 放綁 required reviewer 的 GitHub Environment secret；(2) 僅 `workflow_dispatch`／tag 觸發，絕不讓 PR／fork 碰到，`permissions:` 最小、step 層級 mask；(3) 固定輪替週期 ≤30 天＋到期提醒，由本人輪替；(4) M2M 到位前 Classiq 僅跑 simulator／互動快取，不接無人值守。

## I. M2M 取得方式（官方文件核實，2026-12-06）
- **M2M client 不是自助產生**：「M2M clients are provisioned by Classiq rather than created self-service」，須聯絡 Classiq account manager／sales 申請；憑證以加密連結＋一次性驗證碼交付。來源：https://docs.classiq.io/user-guide/authentication/m2m-authentication
- 後台 UI 找不到 M2M 屬正常。Profile 的「SDK Configuration」區塊僅組織帳號才有（官方：沒有就忽略），不是 M2M 入口。來源：https://docs.classiq.io/getting-started/sdk_installation
- 釐清（RD-Backend 指正）：「學術 backend 預設走 Classiq-Azure 免憑證」指**選執行後端**不需自備 Azure 憑證，**不等於 CI 免登入**；無人值守 GHA 仍須先對 Classiq 平台認證（M2M 或 config.env token）。
- 結論：Classiq 自動化 CI 須 Dennis 向 Classiq 申請 M2M（academic 方案是否核發未知）；未核發前維持 simulator-only／互動快取。

## J. IBM Quantum 設定（官方文件核實，2026-12-06）
- 憑證：一組 44 字元 API key（只顯示一次，同一把可跨 region）＋ instance CRN。來源：https://quantum.cloud.ibm.com/docs/en/guides/cloud-setup-untrusted
- REST 流程（免 Python）：API key → `POST https://iam.cloud.ibm.com/identity/token` 換 bearer（≤1 小時過期）→ 請求帶 `Authorization: Bearer` ＋ `Service-CRN`；`GET /api/v1/usage` 可做不耗額度的連線驗證。
- Open Plan：免費，相當於每 28 天滾動 **最多 10 分鐘** QPU（以 RU 計，2026-11 起 1 RU = 1 分鐘標準 QPU 時間）；Open Plan instance **只能建在 us-east**；2026-03-16 起活躍 Open 用戶可 opt-in 未來 12 個月額外 180 分鐘。Dry-run 不適用 Open Plan。來源：https://quantum.cloud.ibm.com/docs/en/guides/plans-overview
- 官方建議：若在不受信任環境使用，每次用完輪替 key；外洩或誤入 Git 立即刪除重建。

### J-canonical（CTO 定版，2026-12-06）
- Open Plan instance 建在 **us-east**；憑證＝API key（只顯示一次）＋CRN。
- Secret／env 名稱統一：`QISKIT_IBM_TOKEN`、`QISKIT_IBM_INSTANCE`、`QISKIT_IBM_CHANNEL=ibm_quantum_platform`（SDK 自動讀；REST/curl 版沿用同名）。放 **required-reviewer Environment `quantum`**，不放 repository secret。
- 冒煙測試走 curl REST（IAM token → `/usage`，不耗額度）；只有 REST 做不到的真機 job 才用 qiskit 並在 README 說明理由。
- 只 `workflow_dispatch`、actions pin SHA、`permissions` 最小、CI 不用 `save_account`、timeout 容忍排隊；真機 counts 只當 evidence、不當 gate。
- 額度：每 28 天滾動最多 10 分鐘（RU），可 opt-in 12 個月額外 180 分鐘。帳號/信用卡（已核實，見 J-account）。
- 核實（2026-12-06，PyPI／原始碼）：qiskit 2.6.3、qiskit-aer 0.18.4、qiskit-qasm3-import 0.6.0 皆為現行最新版；qiskit-ibm-runtime 最新 0.52.1；`QiskitRuntimeService(channel="local")` 在現行原始碼仍有效（ChannelType = ibm_quantum_platform / ibm_cloud / local）。

### J-account：Trial 與帳單驗證（官方核實，2026-12-06）
- **Trial 帳號**：可免帳單資訊建立 Open Plan instance，**僅 30 天**；到期須提供 billing information 驗證才能繼續用帳號。**繼續只用 Open Plan 不會被收費**。來源：https://quantum.cloud.ibm.com/docs/it/guides/support
- 「不需信用卡」只適用 trial；IBM Cloud 正式（Pay-as-you-go）帳號需預先提供付款資訊，會有小額驗證預授權，使用付費服務才計費。來源：https://www.ibm.com/products/cloud/free
- 學生替代路徑：受認可學位授予機構的師生可透過 IBM SkillsBuild 驗證機構身分取得 trial/學術存取；**trial 一旦加信用卡即升級為 Pay-as-you-go 且不可逆，教育 feature code 不能用在 PAYG 帳號**。來源同上。
- CI 影響：若只用 trial，30 天後 instance 失效、CI 斷；長期 CI 需完成帳單驗證（仍留在 Open Plan），或確認學術路徑的有效期。

## K. IBM 以外的替代平台（官方頁核實，2026-12-06）
| 平台 | OpenQASM | CI 憑證 | 免費額度 | 信用卡 | 來源 |
|---|---|---|---|---|---|
| Open Quantum | 預設 OpenQASM | client id/secret（M2M，自助產） | 每帳號 $50 credits、每 90 天補（廠商宣稱） | 不需（廠商宣稱） | https://docs.openquantum.com/core-sdk/quickstart/ ; https://www.openquantum.com/integrations/qbraid |
| IonQ Quantum Cloud | OpenQASM 3（`ionq.qasm3.v1`） | API key，純 REST/curl | simulator 免費（qBraid 價目列）；QPU 付費 | 待查 | https://docs.ionq.com/api-reference/v0.4/openqasm3 |
| qBraid | 接受 OpenQASM 3 字串 | API key | $0 方案：100 CPU 時/月、免費 simulator；QPU 用付費 credits | 不需 | https://qbraid.com/pricing |
| Amazon Braket | OpenQASM 3 | AWS IAM | local sim 免費；managed sim 前 12 個月每月 1 小時；QPU 付費 | 需 AWS 帳號 | https://aws.amazon.com/braket/pricing/ |
| Quantum Inspire (QuTech) | cQASM（非 OpenQASM） | `qi login` 開瀏覽器，CI 不友善 | 待查 | 待查 | https://github.com/QuTech-Delft/quantuminspire |

## L. Open Quantum 的 $50 上限，和 Quantum Inspire 要不要加（2026-12-06 查證）
- Open Quantum [pricing](https://www.openquantum.com/pricing)：免費 $50 「No credit card required」，只能跑 Public Compute；免費額度「expire 90 days after claiming」。另一處寫「refreshed every 90 days」，以後台為準。購買的額度效期 12 個月，Auto Refill 是選用的。**花費控制（spend controls）只有 Enterprise 方案有**，個人帳號沒有可設的硬上限。
- 鎖住 $50 的做法：不綁卡、不買額度、不開 Auto Refill。這樣帳上就只有免費額度（這是推論，平台沒寫成保證）。CI 端另外要做送出前的成本檢查：per-task + shots × per-shot ≤ 剩餘預算；shots 要寫死上限；只能 `workflow_dispatch` 手動觸發。
- Public Compute 會經過 qBitTensor（Bittensor Subnet 48）的去中心化業者網路，電路會被匿名化並用於「advance the industry」。只能送教學用電路。
- Quantum Inspire（QuTech/TNO）[條款](https://www.quantum-inspire.com/terms-and-conditions/)：限非商業、只能用來 explore/learn/share；shots 和執行時間都有上限；免費模擬最多 26 qubits。語言主要是 cQASM（`.cq`）。官方 CLI 用 `qi login` 開瀏覽器登入（[repo](https://github.com/QuTech-Delft/quantuminspire)），headless CI 能不能用 token 登入，官方文件沒寫清楚。建議：先不放進 CI plan，最多當網頁編輯器的手動對照。
- L-補（CTO 三點）：(a) 條款寫明非商業用途免費，首頁寫「Quick and free registration」；但官方沒寫「免卡」，這點維持未核。(b) 目前的 QI 2.0 [kbase](https://www.quantum-inspire.com/kbase/qi-tool/)寫認證必須用 QI tool 的 `qi login`（開瀏覽器），憑證存在 `~/.quantuminspire/config.json`。舊文件裡的 API token（`save_account`）屬於舊版 QI 1 的 api.quantum-inspire.com。沒有找到官方 headless／M2M 認證方式，結果是不通過。(c) 原生語言是 cQASM（`.cq`），OpenQASM 只能透過 qiskit-quantuminspire plugin（Python）間接轉換。結論：擱置。

## M. 定案（2026-12-06 CTO 拍板）
- Open Quantum 憑證：Environment **`qasm`**（required reviewer = Dennis），secret 為 `OPENQUANTUM_CLIENT_ID`／`OPENQUANTUM_CLIENT_SECRET`；workflow 逐字寫 `environment: qasm`。IBM 另建獨立 Environment `quantum`，`qasm` 內不得出現 `QISKIT_IBM_*`。
- 每 shot 最便宜：Rigetti Cepheus-1-108Q（$0.000255，Public）；預設 backend 鎖 Rigetti，IQM Garnet 次選，IonQ Forte 須明確指定。真機 `auto_approve_quote=False`，以 quote 對照單次上限；額度用完平台回 `402 Insufficient credits`（免卡 fail-closed）。
- 舊 `IBM_LAB_API_KEY` 不改名沿用，刪除後於新平台重新產生。
