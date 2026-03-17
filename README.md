# FinanceKit 3.0 | 頂級私人財富管理與專業規畫系統

FinanceKit 3.0 是一款專為理財顧問（Financial Advisor）與高淨值客戶量身打造的資產規劃與稅務分析系統。本系統擺脫傳統計算機的簡陋感，轉向以「資料驅動」與「決策輔助」為核心的顧問體驗。

## 🌟 核心價值 (Core Values)
*   **專業顧問視角**：將複雜的財務公式轉化為直觀的決策建議，協助客戶理解「時間價值」與「稅務成本」。
*   **跨裝置無縫體驗**：基於 React + Tailwind CSS 開發，無論是在 iPad、Android 平板或手機，皆能提供流暢、優雅的互動介面。
*   **精密運算引擎**：後端採用 Python FastAPI，實作台灣現行稅法（房地合一、遺產贈與、所得稅）與精準的 TVM (Time Value of Money) 運算。

## 🚀 模組概覽 (Modules)
*   **資產增長模擬 (Wealth Growth)**：支援單筆投入與定期定額的終值 (FV) 試算，視覺化複利效果。
*   **稅務優化引擎 (Tax Optimization)**：
    *   房地合一稅 2.0 即時試算與持有策略建議。
    *   遺產與贈與稅額預估與免稅額規劃。
*   **保險商品檢視 (Policy Review)**：外接保險商品庫，進行保障缺口分析（開發中）。
*   **多客戶管理系統 (Client CRM)**：支援多客戶檔案存儲，保留每一次規劃的歷史紀錄（開發中）。

## 🛠 技術架構 (Tech Stack)
*   **Frontend**: React 18, TypeScript, Tailwind CSS, Lucide Icons, Recharts.
*   **Backend**: Python 3.13, FastAPI, SQLAlchemy, Pydantic.
*   **Environment**: Vite, Uvicorn, Python Venv.

## 📦 安裝與啟動
### 後端 (Backend)
```bash
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python -m app.main
```

### 前端 (Frontend)
```bash
cd frontend
npm install
npm run dev
```

---
© 2026 FinanceKit Studio - Designed for Professional Financial Advisors.
