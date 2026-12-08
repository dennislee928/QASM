# 04 — Open Quantum 真機實驗（evidence-only）

用 GitHub Actions 把教學電路送上真實量子電腦（預設 Rigetti Cepheus-1-108Q），
把結果、檢定與「結果代表什麼」一起存成 evidence。不是 CI 的 pass/fail gate。

## 電路：每一個都回答一個具體問題

| circuit | 問題 | 怎麼判斷 | 理想值 | 純雜訊 | CNOT |
|---|---|---|---|---|---|
| `chsh`（8 qubits） | 裝置的糾纏是真的嗎？還是古典模型也能解釋？ | CHSH 值 S > 2（單尾 z 檢定） | S = 2.83 | S ≈ 0 | 4 |
| `bv_secret` | 一次查詢能學到整個 5-bit 秘密嗎？（連到 LWE） | P(輸出 = s) > 1/32，且逐位多數決 = s | 100% | 3.1% | 3 |
| `grover3` | 8 選 1 搜尋，2 次迭代能把答案放大多少？雜訊吃掉多少？ | P(\|110⟩) > 1/8，且是最常出現的結果 | 94.5% | 12.5% | 24 |
| `shor15` | Shor 的找階步驟能把 15 分解成 3 × 5 嗎？ | 產生因數的 shots 比例 > 25% | 50% | 25% | ~24 |
| `bell` / `ghz` / `qft` / `grover_small` | 暖身（舊電路） | 只有通用的「不是純雜訊」檢定 | | | 1–3 |

**為什麼不再用 `bell` 當主角：** 只在 Z 基底量測的 Bell 態只會給 00/11，
但「丟一枚硬幣再抄成兩個位元」的古典系統也給一樣的直方圖，所以它什麼都證明不了。
`chsh` 在旋轉過的基底量測四組 Bell pair，只有真正的糾纏能讓 S 超過 2。

### 各電路在教什麼

- **`chsh`**：四組 |Φ⁺⟩ 在同一個 shot 內各用一組 CHSH 設定量測（Alice 0 / π/2，Bob ±π/4）。
  E = P(相同) − P(不同)，S = E₀₀ + E₀₁ + E₁₀ − E₁₁。局域隱變數模型 |S| ≤ 2，量子最大 2√2。
  S / 2.83 大約就是閘與讀取雜訊之後剩下的糾纏可見度。不是無漏洞 Bell 測試（同一顆晶片、讀取有誤差）。
- **`bv_secret`**（s = `10110`）：oracle 算 f(x) = s·x mod 2，phase kickback 後每條輸入線讀出 s 的一個位元。
  古典要 5 次查詢；這裡每個 shot 就是一次查詢。**和 LWE 的關係**：這是「沒有雜訊」的內積學習；
  加上雜訊就是 LPN / LWE（ML-KEM 的難題），而且攻擊者只有古典樣本、沒有這種疊加查詢，所以捷徑不存在。
  可以對照前端 LWE 實驗把 E 設成 0。
- **`grover3`**：標記 |110⟩，2 次迭代（最佳）。1 次 78.1%、2 次 94.5%、3 次掉到 33%（轉過頭）。
  實測與 94.5% 的差距就是 24 個 CNOT 的雜訊代價。對 SHA-256 需要約 2¹²⁸ 次迭代，所以雜湊不是量子弱點。
- **`shor15`**（a = 7）：7 mod 15 的階 r = 4，計數暫存器理想上只讀到 y ∈ {0, 2, 4, 6}。
  y = 2、6 → 連分數得 r = 4 → gcd(7² ± 1, 15) = 3、5。**誠實揭露**：controlled-U¹ 依已知初始態 |1⟩
  編譯成 2 個 CNOT（小型 demo 常見的捷徑）；controlled-U²（×4 mod 15）是一般的 Fredkin 版本；U⁴ = I。

### 位元順序

Open Quantum 沒有文件說明輸出 bitstring 的位元順序。`bv_secret` / `grover3` / `shor15` 多一個恆為 |1⟩ 的
「順序標記」qubit，量測到最高位 classical bit；`analysis.py` 依資料判斷是 `qiskit`（c[n−1]…c[0]）還是
`reversed`，分析前自動轉正（記在 `analysis.bit_order`）。`chsh` 用鏡像讀出（pair k → c[k]、c[7−k]），
兩種順序結果相同，所以不需要標記，只用 8 個量子位元。

### 量子位元離線（`Qubit $8 is not offered`）

`$8` 是 OpenQASM 3 的**實體量子位元 8**，不是價格。Open Quantum 把電路的 q[i] 對應到實體 $i，
當天 calibration 沒提供的位元會在 preparation（免費，不扣 credits）被拒絕。
runner 的 **pre-flight** 在上傳前先讀當天 calibration：列出離線位元、必要時把電路移到可用位元，
結果寫進 job summary 與 evidence 的 `preflight`。所有教學電路都 ≤ 8 個量子位元，以降低撞到離線位元的機會。

## 怎麼讀結果

每次真跑的 evidence（以及自動開的 PR 說明）包含：

- `hypothesis`：送出前就固定的假設（不看資料再調），含 `lesson`（問題、方法、判準、為什麼重要）。
- `analysis`：通用檢定（輸出是否顯著不同於純雜訊）+ `lesson_result`：
  電路專屬的數值（S、恢復的秘密、成功率、每個 y 的分解結果…）、`verdict`、
  以及中英文的「結果解讀」`explanation.en` / `explanation.zh`。

## 執行

1. Actions → **openquantum-real-evidence** → Run workflow（ref = `main`）。
2. **先跑 `dry_run = 1`**（免費）：檢查當天 calibration、拿報價。run 頁面的 summary 會寫
   「Cheapest Public option: N credits … set `cap_credits = N`」。
3. 真跑：`dry_run = 0`，`cap_credits` 填 summary 給的數字（**單位是 credits、整數、至少 1**，
   不是美元；256 shots 報價 1 credit，填 2 有餘裕）。`0.245` 是美元估價（$0.18 + 256 × $0.000255），
   填進 cap 會被直接拒絕並說明原因。

| 欄位 | 單位 | 範例 |
|---|---|---|
| `cap_credits` | credits（整數 ≥ 1） | `2` |
| `credit_usd` | 1 credit 值多少美元（選填，只擋超收） | 留空 |

證據會推到 `evidence/openquantum-run<id>-<attempt>` 分支並嘗試開 PR。
若 repo 未開啟 *Settings → Actions → General → Allow GitHub Actions to create and approve pull requests*，
job 不會失敗，而是在 job summary 留一鍵開 PR 的連結。

## 改電路

電路由 `circuits/make_circuits.py` 產生（不要手改 `.qasm`）：

```bash
python circuits/make_circuits.py
python runner/mock_test.py        # 理想分佈、lesson 判讀、位元順序都有測試（需 openquantum-sdk）
```
