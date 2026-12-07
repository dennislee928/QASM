# QASM — PQC Teaching Lab Frontend

後量子密碼學 (Post-Quantum Cryptography, PQC) 教學示範前端，使用 Next.js + TypeScript + react-three-fiber 建構。

## ⚠️ 重要聲明

**Educational demo, not production crypto / 教學示範，非正式加密實作**

n≤3 為 toy 示意，實際安全性來自高維，非真實參數。

## 功能

- **互動式格視覺化 (Lattice Visualization)**：2D / 3D 切換（3D 可旋轉，顯示 b1–b3 與平行六面體）；Good / Bad / 自訂 basis（可輸入向量，或用 unimodular U 生成同格 basis），即時顯示向量長度、夾角、|det|、Hadamard ratio、是否同一格，以及 Babai rounding 解 CVP 的命中率實驗與文字解讀
- **LWE 互動實驗**：可調 n、q、雜訊上限 E、樣本數 m、明文 bit、亂數種子（含預設組合），逐步顯示金鑰、加密、解密的中間值、Z_q 圓環上的決策區域、結果解讀，以及 Monte Carlo 錯誤率實驗（`lib/lwe.ts` 為 `01-lattice-lwe-lab/lwe.go` 的 TS 移植）
- **PQC 知識測驗**：基於 `pqc-study/docs/lectures/` 講義內容的多選題測驗
- **i18n**：繁體中文 / English 切換（右上角），記憶於 localStorage；字串在 `lib/i18n/dict.ts`，缺 key 會造成 TypeScript 錯誤

## 技術棧

- [Next.js 14](https://nextjs.org/) (App Router)
- [TypeScript](https://www.typescriptlang.org/)
- [react-three-fiber](https://docs.pmnd.rs/react-three-fiber/) (@react-three/fiber)
- [@react-three/drei](https://github.com/pmndrs/drei)

## 資料來源

- 格視覺化數據：`pqc-study/frontend-fixtures/fixtures/gen_fixtures.go` 產生的 `lattice-fixtures.json` (seed 42，可重現)
- 測驗題目：`pqc-study/docs/lectures/*.md` 講義 (經 fact-check 修正後版本)

## 本機開發

```bash
cd pqc-study/frontend
npm install
npm run dev
```

開啟 http://localhost:3000

## 建置

```bash
npm run build
```

## Vercel 部署

1. 在 Vercel 建立新專案，連結此 GitHub repo
2. **設定 Root Directory 為 `pqc-study/frontend`**
3. Framework Preset: Next.js
4. 其他設定保持預設
5. 部署

### 設定截圖說明

```
Project Settings > General > Root Directory
└── pqc-study/frontend
```

**無需設定任何環境變數 (Environment Variables)**。此應用為純靜態，所有資料皆來自已提交的 `public/lattice-fixtures.json`。

## 專案結構

```
pqc-study/frontend/
├── app/
│   ├── layout.tsx        # Root layout（I18nProvider）
│   ├── page.tsx          # 主頁面
│   └── globals.css       # 全域樣式
├── components/
│   ├── LatticeLab.tsx    # basis 模式切換、自訂 basis、說明
│   ├── LatticeScene.tsx  # react-three-fiber 格視覺化
│   ├── BasisStats.tsx    # basis 數值 + Babai 實驗
│   ├── LwePlayground.tsx # LWE 參數實驗
│   ├── LangToggle.tsx    # 中文 / EN 切換
│   └── Quiz.tsx          # 雙語測驗
├── lib/
│   ├── lwe.ts            # toy LWE（seeded PRNG，可重現）
│   ├── lattice.ts        # det、Hadamard ratio、Babai、CVP
│   └── i18n/             # dict.ts + I18nProvider.tsx
├── public/
│   └── lattice-fixtures.json  # 格資料 (由 Go generator 產生)
└── README.md
```

## 相關連結

- 主 repo：https://github.com/dennislee928/QASM
- 講義：https://github.com/dennislee928/QASM/tree/main/pqc-study/docs/lectures
- Fixtures generator：https://github.com/dennislee928/QASM/tree/main/pqc-study/frontend-fixtures

## 授權

與主 repo 相同。
