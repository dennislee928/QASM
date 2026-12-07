# QASM — PQC Teaching Lab Frontend

後量子密碼學 (Post-Quantum Cryptography, PQC) 教學示範前端，使用 Next.js + TypeScript + react-three-fiber 建構。

## ⚠️ 重要聲明

**Educational demo, not production crypto / 教學示範，非正式加密實作**

n≤3 為 toy 示意，實際安全性來自高維，非真實參數。

## 功能

- **互動式格視覺化 (Lattice Visualization)**：展示 2D lattice 的 good basis 與 bad basis，理解為什麼 bad basis 讓 Closest Vector Problem (CVP) 變得困難
- **PQC 知識測驗**：基於 `pqc-study/docs/lectures/` 講義內容的多選題測驗

## 技術棧

- [Next.js 15](https://nextjs.org/) (App Router)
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
│   ├── layout.tsx      # Root layout
│   ├── page.tsx        # 主頁面
│   └── globals.css     # 全域樣式
├── components/
│   ├── LatticeScene.tsx  # react-three-fiber 格視覺化
│   └── Quiz.tsx          # 測驗元件
├── public/
│   └── lattice-fixtures.json  # 格資料 (由 Go generator 產生)
├── package.json
├── tsconfig.json
├── next.config.ts
└── README.md
```

## 相關連結

- 主 repo：https://github.com/dennislee928/QASM
- 講義：https://github.com/dennislee928/QASM/tree/main/pqc-study/docs/lectures
- Fixtures generator：https://github.com/dennislee928/QASM/tree/main/pqc-study/frontend-fixtures

## 授權

與主 repo 相同。
