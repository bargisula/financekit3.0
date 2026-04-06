# FinanceKit 3.0 Institutional

> **台灣理專專業規劃系統｜Professional Financial Planning Platform for Taiwan Advisors**

[![Built with React](https://img.shields.io/badge/Frontend-React%2018%20%2B%20TypeScript-61DAFB?logo=react)](https://react.dev)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20%2B%20Python-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 這是什麼？

FinanceKit 3.0 是專為台灣財務顧問（FA）設計的全方位客戶規劃工具。
不是試算表、不是 PDF 模板——是一套整合了**客戶 CRM、財務診斷、保障缺口分析、退休金試算、教育規劃、七層建議報告**的專業平台。

> *讓每一位理專都能在 30 分鐘內，給出有邏輯、有數字、有溫度的財務建議。*

---

## 核心功能

### 客戶管理中心
- 建立客戶檔案，儲存財務快照
- 所有試算結果自動綁定客戶，不再找不到上次的數據

### 財務分析核心
- 資產負債淨值計算
- 流動性比率、儲蓄率、財務自由度診斷
- 收支盈餘月度追蹤

### 保險缺口分析（四層防護）

| 層級 | 類型 | 計算方式 |
|------|------|---------|
| 第一 | 意外險 | 身故 + 失能缺口 |
| 第二 | 醫療險 | 實支實付 + 癌症一次金缺口 |
| 第三 | 失能險 | 收入替代率缺口（月 × 年） |
| 第四 | 壽險 | 家庭責任總額缺口 |

### 退休金規劃
- 勞保老年年金估算（公式：月投保薪資 × 年資 × 1.55%）
- 勞退新制累積試算（含月提繳工資分級、2% 保證收益）
- 退休金缺口 + 每月需存金額
- 所得替代率視覺化

### 子女教育規劃
- 多子女同時規劃，各自獨立設定
- 教育通膨調整
- 每月需存金額計算，結果存入客戶 DB

### 資產增值規劃
- 多資產類型（股票、ETF、債券、不動產、現金）
- 各資產獨立設定投報率與每月加碼
- 終值折線圖 + 資產結構長條圖

### 七層客戶規劃報告

依照固定優先邏輯生成有根據的理專建議，不再是「缺口 100 萬 → 補壽險 100 萬」的零價值建議：

```
優先級 1  緊急備用金      → 地基，先於一切
優先級 2  意外險保障      → CP 值最高，優先覆蓋
優先級 3  失能保障        → 壯年最高風險，最常被忽略
優先級 4  醫療保障        → 自費醫療趨勢不可逆
優先級 5  壽險保障        → 有撫養責任者才適用
優先級 6  子女教育        → 保障完整後再規劃
優先級 7  退休規劃        → 越早越好，複利是最大資產
```

每層顯示：**目前 / 應有 / 缺口**，無資料顯示「—」。
理專可補充個人意見欄，儲存至客戶備注。

---

## 技術架構

```
frontend/            React 18 + TypeScript + Vite (port 3001)
  ├── src/pages/     各功能頁面（7 個工具頁 + 1 個報告頁）
  ├── src/api/       calcApi.ts（統一 API 呼叫層）
  └── src/context/   ClientContext（全域客戶狀態）

backend/             Python 3.11 + FastAPI + SQLAlchemy (port 8080)
  ├── app/routers/   REST API（clients / planners / reports / tools）
  ├── app/core/      計算核心（retirement / insurance / education / tax）
  └── app/models/    SQLite ORM（Client + ClientEducationGoal）
```

**UI 設計語言**：Bloomberg Terminal 的資料密度 × Stripe Dashboard 的精緻感
**色系**：深海軍藍（sidebar）× 白色主區域 × Royal Blue 強調色

---

## 快速啟動

### 需求
- Python 3.11+
- Node.js 18+

### 安裝

```bash
git clone https://github.com/your-username/financekit3.git
cd financekit3

# 後端
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8080

# 前端（另開終端機）
cd frontend
npm install
npm run dev                  # http://localhost:3001
```

Windows 可直接執行根目錄的 `start_financekit.bat`。

---

## 適合誰使用

| 對象 | 用途 |
|------|------|
| 銀行理財專員 | 客戶面談前快速準備規劃建議 |
| 保險業務員 | 保障缺口數字化，建議更有說服力 |
| 獨立財務顧問（IFA）| 完整客戶規劃紀錄，一站管理 |
| 財務規劃學習者 | 理解台灣勞保/勞退制度實際運算邏輯 |

---

## 資料安全

- 所有客戶資料儲存在**本機 SQLite**，不上傳任何雲端
- `.gitignore` 已明確排除 `*.db` 檔案，客戶資料不會進入版本控制
- 建議正式部署時加入 JWT 登入驗證（見 `IMPROVEMENT_PLAN.md` DEPLOY-01）

---

## 開發路線圖

- [x] 七層報告邏輯 + 目前/應有/缺口三欄顯示
- [x] 退休/保險/教育/TVM/資產/稅務試算存入客戶 DB
- [x] 多資產終值試算（多類型 + 折線圖）
- [x] 勞保老年年金 + 勞退新制估算
- [ ] 現金流時間軸（月度預測至退休）
- [ ] 保單整理模組（現有保單 → 自動對應缺口）
- [ ] JWT 登入驗證（多理專協作）
- [ ] 匯出客戶報告 HTML

---

## License

MIT License — 歡迎 fork 與二次開發，請保留原作者聲明。

---

<p align="center">
  Built for Taiwan Financial Advisors<br>
  <sub>FinanceKit 3.0 Institutional · 2026</sub>
</p>
