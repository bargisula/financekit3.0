# FinanceKit 3.0 — 改善規劃清單

> 文件建立日期：2026-04-03
> 規劃：Claude Code（AI Architect）
> 執行：Gemini（程式實作）
> 版本：v6.0（2026-04-04 更新：第六輪，新增 CONTENT-10/11/12，新增 FEAT-04 資產趨勢，新增 REPORT-01 理專建議報告邏輯）

---

## 目錄

1. [優先度說明](#優先度說明)
2. [第零階段：環境修正](#第零階段環境修正)
3. [第一階段：修正現有破洞](#第一階段修正現有破洞)
4. [第一點五階段：審查發現的問題](#第一點五階段第三輪審查發現的新問題)
5. [第二階段：視覺設計專業化](#第二階段視覺設計專業化)
6. [第三階段：UI 一致性與體驗修正](#第三階段ui-一致性與體驗修正)
7. [第四階段：前端響應式（手機支援）](#第四階段前端響應式手機支援)
8. [第五階段：內容計算補強](#第五階段內容計算補強)
9. [第五點五階段：資產趨勢與規劃報告](#第五點五階段資產趨勢追蹤與規劃報告)
10. [第六階段：部署準備](#第六階段部署準備)
11. [第七階段：進階功能](#第七階段進階功能)
12. [技術架構備忘](#技術架構備忘)
13. [設計規範參考](#設計規範參考)

---

## 優先度說明

| 標記 | 意義 |
|------|------|
| 🔴 **CRITICAL** | 功能壞掉，立即修正 |
| 🟡 **HIGH** | 影響使用者體驗，應盡快完成 |
| 🟢 **MEDIUM** | 增強功能，有餘力再處理 |
| ⚪ **LOW** | 未來規劃 |
| ✅ **DONE** | 已完成 |

---

## 第零階段：環境修正

### ENV-01 — 新增 `postcss.config.js` ✅ DONE

### ENV-02 — 修正 `start_financekit.bat` ✅ DONE

---

## 第一階段：修正現有破洞

### BUG-01 — Tax API 路由未接通 ✅ DONE

`backend/app/routers/tax.py` 已正確引入 `calculate_tax_optimization` 並建立 POST endpoint。

---

### BUG-02 — 前端 API 錯誤處理 ⚠️ 部分完成

**已完成部分**
- `calcApi.ts` 加入 Axios response interceptor，錯誤時呼叫 `toast.error(message)`
- `react-hot-toast` 已安裝並加入 `package.json`

**尚未完成（見 NEW-02）**
- `App.tsx` 缺少 `<Toaster />` 元件，toast 不會實際顯示在畫面上

---

### BUG-03 — FinancialDashboard 資料同步 ✅ DONE

客戶資料預填、執行診斷後 PATCH 回後端，均已實作。

---

### BUG-04 — 稅務計算機「遺產與贈與」分頁為空 ✅ DONE

已加入清楚的「傳承稅務模組規劃中」佔位畫面，含 2024 年免稅額說明。

---

### BUG-05 — `src/app/` 目錄是死碼 🟡 HIGH

**尚未完成**

**需要做的事**
- 確認 `frontend/src/app/` 下所有檔案沒有被任何地方 import
- 刪除整個 `frontend/src/app/` 目錄
- 執行 `npm run build` 確認無報錯

---

### BUG-06 — 診斷分數為硬編碼 ✅ DONE

`FinancialDashboard.tsx` 已改為根據 `metrics` 動態計算 `dynamicScores`。

---

### BUG-07 — 手機側邊欄 overlay ✅ DONE

`App.tsx` 已加入 backdrop + slide-in 動畫，點選選單後自動關閉。

---

## 第一點五階段：第三、四輪審查發現的問題

> v3.0 新增（2026-04-04）：第三輪審查問題
> v4.0 新增（2026-04-04）：第四輪審查問題，標記已完成項目

---

### NEW-01 — `calcApi.ts` 所有 API 呼叫 URL 重複 ✅ DONE

### NEW-02 — `App.tsx` 缺少 `<Toaster />` Provider ✅ DONE

`<Toaster />` 已放置於 `App.tsx` 第 202 行，位置正確。

### NEW-03 — `YearData` 介面缺少 `annual_spending` ✅ DONE

`calcApi.ts` 的 `YearData` interface 已加入 `annual_spending: number`。

### NEW-04 — `TaxCalculator.tsx` 殘留舊色系 class ✅ DONE

Tab switcher、Select、Button 均已改用新色系（`bg-surface-100`、`bg-royal-600` 等）。

---

### NEW-05 — `FinancialDashboard.tsx` 輸入欄位合併邏輯 🟡 HIGH（尚未修正）

**問題描述**
`calcApi.ts` 的 Axios instance 在第 6-8 行已設定 `baseURL: 'http://localhost:8080'`：
```ts
const api = axios.create({
  baseURL: API_BASE_URL,
});
```

但所有 API 方法仍帶入完整 URL：
```ts
api.post(`${API_BASE_URL}/tools/calculate/fv`, data)
// 實際送出：http://localhost:8080http://localhost:8080/tools/calculate/fv
```

**影響範圍**
全站所有功能（TVM、財務分析、退休規劃、教育、保險、稅務、CRM）全部打到錯誤 URL，API 完全失敗。

**需要做的事**
將 `calcApi` 物件內所有方法的 URL 改為只寫路徑，移除開頭的 `${API_BASE_URL}`：

```ts
// 錯誤（現在）
calculateFv: (data) => api.post(`${API_BASE_URL}/tools/calculate/fv`, data),

// 正確（修正後）
calculateFv: (data) => api.post('/tools/calculate/fv', data),
```

受影響的方法（全部）：`calculateFv`、`calculatePv`、`calculatePmt`、`analyzeFinancials`、`getWealthProjection`、`analyzeRetirement`、`analyzeEducation`、`analyzeInsuranceGap`、`analyzeTax`、`listClients`、`createClient`、`getClient`、`updateClient`、`deleteClient`

**驗收標準**
打開退休規劃頁面，按「重新計算退休路徑」後，瀏覽器 Network tab 顯示請求打到 `http://localhost:8080/planners/retirement`（只有一個 host）。

---

### NEW-02 — `App.tsx` 缺少 `<Toaster />` Provider 🔴 CRITICAL

**問題描述**
`react-hot-toast` 的 `toast.error()` 需要在 React 樹的頂層放置 `<Toaster />` 元件才能渲染通知，否則即使 interceptor 有呼叫 `toast.error()`，畫面上完全不會出現任何提示。

**需要做的事**
在 `frontend/src/App.tsx` 中：

1. 加入 import：
```ts
import { Toaster } from 'react-hot-toast';
```

2. 在 `AppLayout` return 的最外層 `<div>` 內加入（放在最後）：
```tsx
<Toaster
  position="top-right"
  toastOptions={{
    duration: 4000,
    style: {
      borderRadius: '12px',
      fontSize: '13px',
      fontWeight: '600',
    },
  }}
/>
```

**驗收標準**
關閉後端後在前端按任何計算按鈕，右上角出現紅色錯誤通知「無法連接至伺服器，請檢查後端服務是否啟動」。

---

### NEW-03 — `calcApi.ts` 的 `YearData` 介面缺少 `annual_spending` 🔴 CRITICAL

**問題描述**
後端 `schemas.py` 的 `YearData` 已新增 `annual_spending: float = 0`，`retirement_planner.py` 也已在 timeline 中填入此值。但前端 `calcApi.ts` 的 TypeScript 介面沒有同步更新：

```ts
// 現在（缺少 annual_spending）
export interface YearData {
  year: number;
  age: number;
  total_assets: number;
  passive_income_monthly: number;
  is_retired: boolean;
}
```

`RetirementPlanner.tsx` 引用了 `d.annual_spending`（圖表第二條線的資料）和財務自由年齡計算，TypeScript 會報型別錯誤，`npm run build` 可能失敗。

**需要做的事**
在 `calcApi.ts` 的 `YearData` interface 新增一個欄位：
```ts
export interface YearData {
  year: number;
  age: number;
  total_assets: number;
  passive_income_monthly: number;
  annual_spending: number;   // ← 新增此行
  is_retired: boolean;
}
```

---

### NEW-04 — `TaxCalculator.tsx` 殘留舊色系 class 🟡 HIGH

**問題描述**
TaxCalculator 已大幅改寫，但部分元素仍使用舊的 Tailwind class，與全站新色系不一致。

**需要逐一修正的地方**

| 位置 | 現在 | 應改為 |
|------|------|------|
| Tab switcher 背景 | `bg-slate-200/50` | `bg-surface-100` |
| Select 下拉框背景 | `bg-slate-50` | `bg-surface-50` |
| Select 下拉框邊框 | `border-slate-200` | `border-surface-200` |
| Select focus 色 | `focus:border-blue-500` | `focus:border-royal-500` |
| Label 文字色 | `text-slate-400` | `text-surface-400` |
| 「執行分析」按鈕 | `bg-slate-900 hover:bg-slate-800` | `bg-royal-600 hover:bg-royal-700` |
| 大型結果卡片圓角 | `rounded-[40px]` | `rounded-3xl` |
| 稅率速查表背景 | `bg-slate-50 border-slate-100` | `bg-surface-50 border-surface-100` |
| 法規說明黑底卡片 | `bg-slate-900 rounded-[32px]` | `bg-navy-950 rounded-3xl` |

---

### NEW-05 — `FinancialDashboard.tsx` 輸入欄位合併邏輯錯誤 🟡 HIGH

**問題描述**
財務儀表板將多個資產欄位合併顯示在一個輸入框，但 onChange 只更新其中一個欄位，導致資料儲存不完整。

**受影響的欄位**

| 顯示標籤 | 顯示值 | onChange 只更新 | 遺漏的欄位 |
|------|------|------|------|
| 基金/債券 | `mutual_funds + bonds` | `mutual_funds` | `bonds` 永遠是 0 |
| 保險價值/退休帳戶 | `insurance_cash_value + retirement_accounts` | `insurance_cash_value` | `retirement_accounts` 永遠是 0 |

**建議修正方式**
拆成各自獨立的輸入框，或在 onChange 時按比例分配（不推薦）。最乾淨的做法是直接拆成兩個欄位：

```tsx
// 拆開「基金/債券」
<DenseInput label="基金投資" value={assets.mutual_funds} onChange={(v) => handleInputChange(setAssets, 'mutual_funds', v)} />
<DenseInput label="債券投資" value={assets.bonds} onChange={(v) => handleInputChange(setAssets, 'bonds', v)} />

// 拆開「保險價值/退休帳戶」
<DenseInput label="保險現金價值" value={assets.insurance_cash_value} onChange={(v) => handleInputChange(setAssets, 'insurance_cash_value', v)} />
<DenseInput label="退休金帳戶" value={assets.retirement_accounts} onChange={(v) => handleInputChange(setAssets, 'retirement_accounts', v)} />
```

---

### NEW-06 — `ResultCard` 的 `status` 顏色命名不統一 🟡 HIGH（尚未修正）

**問題描述**
`TaxCalculator.tsx` 的 `ResultCard` 使用舊命名 `status="info"`, `status="warning"`, `status="error"`，但 `RetirementPlanner.tsx` 和 `FinancialDashboard.tsx` 已改為新命名 `status="royal"`, `status="warn"`, `status="danger"`。`ResultCard` 子元件的 style map 只能支援一套，導致顏色顯示錯誤。

**需要做的事**

方法一（推薦）：更新 `TaxCalculator.tsx` 的 ResultCard 呼叫，改用新命名：
```tsx
// 舊
status="info"     → status="royal"
status="warning"  → status="warn"
status="error"    → status="danger"
```

方法二：在 ResultCard 的 style map 加入舊命名的別名支援（不推薦，產生技術債）。

---

---

### NEW-07 — `vite.config.ts` 的 `strictPort: true` 導致啟動失敗 🔴 CRITICAL

**問題描述**
截圖錯誤訊息：`Error: Port 3001 is already in use`

`vite.config.ts` 設定了 `strictPort: true`，代表 Port 3001 一旦被佔用（例如上一次的 Vite 進程沒有關閉，或 bat 被重複執行），新的 Vite 完全無法啟動，整個前端停擺。

**根本原因**
`start_financekit.bat` 用 `start ... cmd /k` 開啟新視窗執行 Vite，關閉 bat 視窗並不會終止那個 Vite 進程。下次再執行 bat，舊的 Vite 還佔著 3001，新的就報錯。

**需要做的事（二擇一）**

方法一（推薦）：移除 `vite.config.ts` 的 `strictPort`，讓 Vite 自動改用下一個可用 port
```ts
server: {
  port: 3001,
  // 移除 strictPort: true 這行
}
```

方法二：在 `start_financekit.bat` 啟動 Vite 之前，先強制釋放 3001 port
```bat
:: 釋放 3001 port（如果有進程佔用）
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":3001" ^| findstr "LISTENING"') do taskkill /F /PID %%a 2>nul
```

**驗收標準**
連續執行 bat 兩次，第二次不報錯，前端正常啟動。

---

### NEW-08 — 手機版側邊欄初始狀態錯誤 🟡 HIGH

**問題描述**
`App.tsx` 第 20 行：
```ts
const [isSidebarOpen, setIsSidebarOpen] = useState(true);
```
`isSidebarOpen` 初始值為 `true`，在手機版（< 1024px）載入時，backdrop（半透明遮罩）會立刻顯示在畫面上（因為 backdrop 的條件是 `{isSidebarOpen && ...}`），使用者一打開 app 就看到黑色半透明遮罩蓋住畫面。

**需要做的事**
將初始值改為根據螢幕寬度判斷：
```ts
const [isSidebarOpen, setIsSidebarOpen] = useState(
  typeof window !== 'undefined' ? window.innerWidth >= 1024 : true
);
```
這樣在桌面版（≥ 1024px）預設開啟，手機版預設關閉，不會立即顯示 backdrop。

**驗收標準**
用手機或縮小瀏覽器視窗到 < 1024px 重新整理，畫面乾淨載入，沒有黑色遮罩。

---

### NEW-09 — `App.tsx` Footer 仍殘留舊色系 class 🟢 MEDIUM

**問題描述**
`App.tsx` 第 164 行 footer 使用舊的 Tailwind class：
```tsx
<footer className="... border-slate-200 text-slate-400 ...">
  <a href="#" className="hover:text-slate-600 ...">
```
應改為新色系：`border-surface-200`、`text-surface-400`、`hover:text-surface-600`。

---

### BUG-10 — `FinancialDashboard.tsx` 語法錯誤，前端完全無法啟動 🔴 CRITICAL（最優先）

**錯誤訊息**
```
[plugin:vite:react-babel] FinancialDashboard.tsx: Unexpected token (519:0)
```

**根本原因**
Gemini 在新增 KPIBox 元件（DESIGN-03 左側色條）時，程式碼插入位置錯誤，造成兩個問題同時存在：

1. `export default FinancialDashboard;` 被插入在第 500 行（DenseInput 結束後），位置太早
2. 第 501 行出現孤立殘碼 `turn (` — 這是某個元件 `return (` 的 `re` 被截斷

**目前檔案結構（錯誤）**
```tsx
// ... DenseInput 元件
  );
};

export default FinancialDashboard;   // ← 第 500 行：位置錯誤

turn (                               // ← 第 501 行：殘碼，應為 return (
  <div className="p-6 rounded-2xl border ...">
    ...KPIBox 的 JSX...
  </div>
);
```

**需要做的事**

1. 找到第 500 行的 `export default FinancialDashboard;`，**刪除這一行**
2. 找到第 501 行的 `turn (`，**改為 `return (`**
3. 確認這段 JSX（`<div className="p-6 rounded-2xl...">`）被正確包在 KPIBox 元件函式內：
   ```tsx
   const KPIBox = ({ ... }: KPIBoxProps) => {
     // ... 邏輯 ...
     return (
       <div className="p-6 rounded-2xl ...">
         ...
       </div>
     );
   };
   ```
4. 確認 `export default FinancialDashboard;` 只出現在**檔案最末尾一次**

**不要修改其他任何地方。**

**驗收標準**
執行 `npm run dev`，瀏覽器不再出現紅色錯誤 overlay，FinancialDashboard 頁面正常載入。

---

### BUG-11 — 勞退新制未來薪資 off-by-one ✅ 已由 Claude 直接修正

**後端已修正**（`retirement_planner.py`）：
未來薪資從 `current_salary × (1+g)^j` 改為 `current_salary × (1+g)^(j-1)`，
確保第 1 年用現在薪資而非成長後的薪資。

---

### BUG-12 — 勞退試算輔助 UI 欄位說明不清，導致誤用 🟡 HIGH

**問題說明**

使用者容易將「現在月薪」理解為「入職起始薪資」，但實際上：
- 「現在月薪」= **目前這個月的薪資**（系統會往前回推歷史薪資，也往後推算未來薪資）
- 「已工作年資」= 過去已提撥的年數（例如已工作 10 年）
- **總計算年數 = 已工作年資 + 距退休年數**

若使用者輸入「已工作年資 10 年 + 距退休 30 年」= 共計算 40 年，
而勞動部試算表預設是從入職起算 30 年，因此數字不可直接比較。

**需要做的事（`RetirementPlanner.tsx` 的勞退試算面板）**

在面板標題下方加入說明文字：
```tsx
<p className="text-[10px] text-surface-400 leading-relaxed mb-3">
  ※「現在月薪」為目前薪資，系統將回推歷史提撥並推算未來提撥。
  總計算年數 = 已工作年資 + 距退休年數。
  若與勞動部試算比較，請設已工作年資為 0，距退休年數為預計總年資。
</p>
```

在「已工作年資」與「距退休年數」輸入框下方加入小計：
```tsx
<p className="text-[10px] text-royal-500 font-bold mt-1">
  合計試算年數：{laborInput.years_of_service + yearsToRetirement} 年
</p>
```

**驗收標準**
使用者看到說明文字後，知道如何設定參數與勞動部試算比較。

---

### BUG-08 — TVM 計算機利率未除以 100，導致計算結果爆炸 🔴 CRITICAL

**問題描述**
`TvmCalculator.tsx` 的輸入欄位 label 顯示「年化投報率 (%)」，使用者會輸入 `4` 代表 4%。
但前端直接將 `4` 送至後端，後端公式期望的是小數 `0.04`，實際計算等同 400% 利率。

**後果**：計算 1,000,000 元、年化 4%、10 年後，結果應為約 2,680,000，但實際回傳約 **95.2 億**。

**影響範圍**：`TvmCalculator.tsx` 的 FV、PV、PMT 三種計算模式全部受影響。

**需要做的事**

方法一（推薦）：送出前在前端除以 100
```ts
// TvmCalculator.tsx 的 handleCalculate 函式
const payload = {
  ...formData,
  rate: formData.rate / 100,   // ← 加入這行，使用者輸入 4 → 送出 0.04
};
const response = await calcApi.calculateFv(payload);
```

方法二：後端 schema 加入驗證器自動換算（不推薦，因為 schema 語意模糊）。

**驗收標準**
TVM 計算機輸入：PV = -1,000,000，rate = 4，nper = 10，PMT = 0
結果應顯示約 **1,480,244**（FV 模式，利率 4% 複利 10 年）。

---

### BUG-09 — `insurance_planner.py` 意外險未計入保障資源，缺口計算偏大 🔴 CRITICAL

**問題描述**
`backend/app/core/calculators/insurance_planner.py` 的 `total_resources` 計算遺漏了 `existing_accident_insurance`：

```python
# 現在（有誤）
total_resources = (
    data.existing_life_insurance +
    data.other_liquid_assets
    # existing_accident_insurance 被忽略了！
)
```

前端 `InsurancePlanner.tsx` 已有「現有意外險保障」輸入欄位，使用者填入後數值被後端無視，壽險缺口永遠偏大。

**需要做的事**
```python
# 修正後
total_resources = (
    data.existing_life_insurance +
    data.existing_accident_insurance +   # ← 加入此行
    data.other_liquid_assets
)
```

**驗收標準**
設定現有壽險 500 萬 + 現有意外險 200 萬，需求 1,000 萬 → 缺口應顯示 300 萬（而非 500 萬）。

---

### NEW-10 — `RWD-02`、`UI-03` 已完成 ✅ DONE

**手機底部導航（RWD-02）**：已在 `App.tsx` 第 173-200 行實作，包含客戶/財務/退休/保險/稅務五個 tab，以及「更多」按鈕開啟側邊欄。

**後續建議操作按鈕（UI-03）**：`FinancialDashboard.tsx` 的「前往退休缺口試算」按鈕已加入 `onClick={() => onNavigate?.('retirement')}`，`App.tsx` 也已正確傳入 `<FinancialDashboard onNavigate={setCurrentTab} />`。

---

## 第二階段：視覺設計專業化

### DESIGN-01 — 色彩系統 ✅ DONE

`tailwind.config.js` 已完整更新，包含 `navy`、`royal`、`success`、`warn`、`danger`、`surface` 六組色彩，以及 `Inter` 字體和自訂陰影。

---

### DESIGN-02 — 側邊欄視覺升級 ✅ DONE

`App.tsx` 已更新：
- 背景改為 `bg-navy-950`
- Logo 加入漸層背景和左側 accent 線
- 選中項改為 `bg-royal-600/15 text-royal-400 border-l-2 border-royal-500`
- hover 改為 `hover:bg-navy-800`

---

### DESIGN-03 — KPI 卡片重新設計 🟡 HIGH

**尚未完成**

**需要修改的檔案**：`frontend/src/pages/Client/FinancialDashboard.tsx` 的 `KPIBox` 元件

**設計規格**

```
外框：bg-white, border border-surface-200, rounded-2xl, shadow-card
hover：shadow-card-hover, border-surface-300

左側加 3px 彩色條紋（border-l-[3px]）對應狀態顏色：
- 淨資產值 → border-royal-500
- 月度儲蓄率 → 達標 border-success-500，未達標 border-warn-500
- 流動性比率 → 安全 border-success-500，不足 border-danger-500
- 財務自由度 → border-royal-500

數值：text-2xl font-black tracking-tight text-surface-900
趨勢標籤：小圓角 badge，顏色對應狀態
- 達標 → bg-success-50 text-success-600
- 警示 → bg-warn-50 text-warn-600
- 危險 → bg-danger-50 text-danger-600

移除現在右上角的 status text badge（"success", "warn" 文字標籤不夠專業）
```

---

### DESIGN-04 — 卡片圓角統一 🟢 MEDIUM

**需要做的事**
全站搜尋並替換：
- `rounded-[40px]` → `rounded-3xl`
- `rounded-[32px]` → `rounded-3xl`
- 確保主要卡片統一用 `rounded-2xl`，大型展示卡片用 `rounded-3xl`

---

### DESIGN-05 — 退休規劃圖表升級 ✅ DONE

`RetirementPlanner.tsx` 已加入：
- 第二條線（年度支出水位線）：`dataKey="annual_spending"` 紅色虛線
- 財務自由時點的 ReferenceLine
- 圖例說明（總資產 / 年度支出 / 退休時點）
- 自訂 Tooltip

---

### DESIGN-06 — 財務健康圓形評分儀 ✅ DONE

`FinancialDashboard.tsx` 已實作：
- SVG 圓形進度條（使用 stroke-dasharray）
- 動態總分與等級標籤（卓越/良好/普通/待優化）
- 兩個子指標 badge（資產增長 / 風險防護）

---

### DESIGN-07 — 數字格式化統一 ✅ DONE

`frontend/src/utils/format.ts` 已建立，包含 `formatCurrency`、`formatCurrencyShort`、`formatPercent`、`formatRatio` 四個函式。`RetirementPlanner.tsx` 和 `FinancialDashboard.tsx` 已改用。

**待確認**：`TaxCalculator.tsx` 的數字仍直接使用 `.toLocaleString()`，應改用 `formatCurrency`。

---

### DESIGN-08 — Header 精簡 🟢 MEDIUM

**需要做的事**
- 通知鈴移除紅點（或暫時移除整個按鈕）
- 手機版只保留 hamburger + 頁面標題 + 客戶名 badge

---

### DESIGN-09 — 空白狀態導引 ⚠️ 部分完成

`FinancialDashboard.tsx` 已加入 warn banner 提示，但各工具頁面（退休、保險、教育）尚未加入。

**剩餘工作**
在 `RetirementPlanner.tsx`、`InsurancePlanner.tsx`、`EducationPlanner.tsx` 頂部加入：
```tsx
{!selectedClient && (
  <div className="bg-warn-50 border border-warn-200 rounded-2xl p-4 flex items-center gap-3 text-warn-800 text-xs font-bold">
    <Info size={16} className="text-warn-500" />
    尚未選擇服務對象，目前顯示示範數據。請先從「客戶管理中心」選擇或新增客戶。
  </div>
)}
```

---

## 第三階段：UI 一致性與體驗修正

### UI-01 — TaxCalculator 設計語言 ✅ DONE（但見 NEW-04 殘留問題）

### UI-02 — 診斷分數動態計算 ✅ DONE

### UI-03 — 「後續建議操作」按鈕無功能 🟡 HIGH

**尚未完成**

**需要做的事**
`FinancialDashboard.tsx` 的「前往退休缺口試算」和「優化資產配置比例」按鈕需要導航功能。

最簡單的做法：在 `App.tsx` 建立一個 navigation context，或將 `setCurrentTab` 透過 prop 傳入 `FinancialDashboard`：

```tsx
// App.tsx
{currentTab === 'financials' && <FinancialDashboard onNavigate={setCurrentTab} />}

// FinancialDashboard.tsx
interface Props { onNavigate: (tab: string) => void }
// ...
<button onClick={() => onNavigate('retirement')}>前往退休缺口試算</button>
<button onClick={() => onNavigate('tvm')}>優化資產配置比例</button>
```

---

### UI-04 — 字體大小調整 🟢 MEDIUM

全站搜尋 `text-[8px]` 和 `text-[9px]`，逐一調整：
- `text-[8px]` → `text-[10px]`
- `text-[9px]` → `text-xs`（12px）

---

### UI-05 — 數字輸入千分位 ✅ DONE

`RetirementPlanner.tsx` 的 `handleInputChange` 已加入 `.replace(/,/g, '')` 處理。

---

### UI-06 — 空白狀態設計

見 **DESIGN-09**。

---

## 第四階段：前端響應式（手機支援）

### RWD-01 — 手機側邊欄 overlay ✅ DONE

### RWD-02 — 手機底部導航列 🟡 HIGH

**尚未完成**

在 `App.tsx` 的 `<main>` 結束後、`</ClientProvider>` 之前，加入底部導航（`lg:hidden`）：

```tsx
{/* Bottom Navigation - Mobile Only */}
<nav className="fixed bottom-0 left-0 right-0 z-30 lg:hidden bg-white border-t border-surface-200 flex">
  {[
    { id: 'clients', label: '客戶', icon: Users },
    { id: 'financials', label: '財務', icon: PieChart },
    { id: 'retirement', label: '退休', icon: Landmark },
    { id: 'insurance', label: '保險', icon: ShieldCheck },
    { id: 'tax', label: '稅務', icon: Receipt },
  ].map((item) => (
    <button
      key={item.id}
      onClick={() => setCurrentTab(item.id as any)}
      className={`flex-1 flex flex-col items-center justify-center py-3 gap-1 ${
        currentTab === item.id ? 'text-royal-600' : 'text-surface-400'
      }`}
    >
      <item.icon size={20} />
      <span className="text-[10px] font-bold">{item.label}</span>
    </button>
  ))}
</nav>
```

注意：`<main>` 需加 `pb-16 lg:pb-0` 以避免底部導航遮擋內容（已在 `App.tsx` 的 `pb-24 lg:pb-0` 中預留）。

---

### RWD-03 — 工具頁面手機佈局 🟡 HIGH

**需要做的事**
- 各工具頁面圖表高度：
  ```tsx
  className="h-[260px] sm:h-[350px] xl:h-[450px]"
  ```
- 操作按鈕在手機上全寬：加 `w-full sm:w-auto`
- `grid grid-cols-2` 的輸入組手機改單欄：`grid-cols-1 sm:grid-cols-2`

---

### RWD-04 — PWA 支援 ⚪ LOW

---

## 第五階段：內容計算補強

### CONTENT-01 — 房地合一稅自用住宅優惠 ✅ DONE

`TaxCalculator.tsx` 已加入 `isSelfUsed` 勾選框，持有滿 6 年時扣除 400 萬免稅額並套用 10% 優惠稅率。

---

### CONTENT-02 — 遺產稅與贈與稅計算 🟡 HIGH

**後端需要做的事**

在 `backend/app/core/calculators/tax_optimizer.py` 新增函式：

```python
def calculate_estate_tax(estate_value: float, dependents: int = 0, has_spouse: bool = False) -> dict:
    # 免稅額 13,333,333
    # 喪葬費 1,230,000
    # 配偶扣除 493,000（若有）
    # 直系血親 50,000 × 人數
    # 稅率：5000萬以下10%，5000萬-1億15%，1億以上20%

def calculate_gift_tax(gift_amount: float) -> dict:
    # 每年免稅額 2,440,000
    # 超過部分 10%
```

在 `backend/app/schemas.py` 新增：
```python
class EstateGiftRequest(BaseModel):
    estate_value: float = 0
    has_spouse: bool = False
    dependents: int = 0
    annual_gift: float = 0
    gift_years: int = 10   # 幾年贈與完

class EstateGiftResponse(BaseModel):
    estate_tax: float
    gift_tax_annual: float
    gift_tax_total: float
    comparison_saving: float   # 分年贈與 vs 一次繼承節省的稅
    suggestion: str
```

在 `backend/app/routers/tax.py` 新增 endpoint：
```python
@router.post("/estate-gift", response_model=EstateGiftResponse)
def get_estate_gift_tax(data: EstateGiftRequest): ...
```

**前端需要做的事**
- `calcApi.ts` 加入 `analyzeEstateGift()` 方法
- `TaxCalculator.tsx` 的 `gift_estate` tab 實作表單與結果展示
- 顯示「分 N 年贈與 vs 一次繼承」比較試算表

---

### CONTENT-03 — 綜所稅列舉扣除額 🟡 HIGH

**後端 `schemas.py` 的 `TaxReportRequest` 新增（均為可選）**：
```python
insurance_deduction: float = 0       # 人身保險費（上限 24,000/人）
medical_deduction: float = 0         # 醫療費（無上限）
donation_deduction: float = 0        # 捐贈（所得 20% 以內）
mortgage_interest: float = 0         # 自用住宅借款利息（上限 300,000）
rent_deduction: float = 0            # 房屋租金（上限 120,000）
```

**後端 `tax_optimizer.py` 修改**：
計算時比較「標準扣除額 vs 列舉扣除額總計」，自動選有利方式，並在 `suggestions` 中說明。

**前端 `TaxCalculator.tsx` 的「綜合稅務分析」tab**：
在現有輸入後加入可折疊的「列舉扣除額（選填）」區塊。

---

### CONTENT-04 — 退休被動收入標示修正 🟢 MEDIUM

**需要做的事**
- 圖表 tooltip 的「被動收入」標籤改為「本年資產理論孳息」
- 「核心診斷意見」加一句說明：「被動收入為估算值，實際金額隨每年資產餘額而變動」

---

### CONTENT-05 — 保險規劃加入失能/醫療缺口 🟢 MEDIUM

**後端 `schemas.py` 的 `InsuranceNeeds` 新增**：
```python
monthly_income: float = 0              # 月收入（失能替代率計算用）
disability_years: int = 5              # 預估失能年數
existing_disability_insurance: float = 0
hospital_daily_needed: int = 2000      # 建議住院日額
existing_hospital_daily: int = 0
```

前端 `InsurancePlanner.tsx` 加入三個 tab：壽險 / 失能 / 醫療。

---

### CONTENT-07 — 勞退新制試算輔助（自動填入退休規劃） 🟡 HIGH

> 討論背景：勞退新制（2005年後）為雇主每月提撥薪資 6%（員工可自提 0–6%）至個人帳戶，帳戶最低保障年化 2% 投報，退休時以累積總額透過年金公式計算每月給付。與勞保老年給付（投保薪資最高60個月平均×年資×1.55%）為兩套不同制度。

---

**後端 — 新增 Schema（`backend/app/schemas.py`）**

```python
class LaborPensionEstimate(BaseModel):
    current_monthly_salary: float       # 現在月薪（元）
    years_of_service: int               # 已工作年資（年）
    years_to_retirement: int            # 距退休還有幾年
    salary_growth_rate: float = 2.0     # 薪資年成長率（%，後端需 ÷100）
    employer_contribution_rate: float = 6.0   # 雇主提撥率（%）
    employee_contribution_rate: float = 0.0   # 自提率（%），0–6
    guaranteed_return: float = 2.0      # 帳戶最低保障年化投報（%）
    payout_years: int = 20              # 退休後預計領取年數（年金期數）
    annuity_return: float = 2.0         # 年金期間帳戶仍享有的投報率（%）

class LaborPensionResult(BaseModel):
    total_accumulated: float            # 退休時帳戶總額
    monthly_pension: float              # 每月可領金額（年金公式）
    past_contribution_value: float      # 過去年資貢獻的現值
    future_contribution_value: float    # 未來年資貢獻的終值
```

---

**後端 — 新增計算函式（`backend/app/core/calculators/retirement_planner.py`）**

```python
import math

def calculate_labor_pension_new(data: LaborPensionEstimate) -> LaborPensionResult:
    g = data.salary_growth_rate / 100
    r = data.guaranteed_return / 100
    contrib_rate = (data.employer_contribution_rate + data.employee_contribution_rate) / 100

    accumulated = 0.0

    # ① 反推過去年資：第 k 年前薪資 = 現在月薪 ÷ (1+g)^k
    #    該年度年貢獻 = 月薪 × 提撥率 × 12
    #    已在帳戶內累積 k 年（最低 2% 保障）
    for k in range(1, data.years_of_service + 1):
        past_salary = data.current_monthly_salary / math.pow(1 + g, k)
        annual_contribution = past_salary * contrib_rate * 12
        accumulated += annual_contribution * math.pow(1 + r, k)

    # ② 未來年資：第 j 年後薪資 = 現在月薪 × (1+g)^j
    #    退休前還有 (years_to_retirement - j) 年可滾利
    for j in range(1, data.years_to_retirement + 1):
        future_salary = data.current_monthly_salary * math.pow(1 + g, j)
        annual_contribution = future_salary * contrib_rate * 12
        remaining_years = data.years_to_retirement - j
        accumulated += annual_contribution * math.pow(1 + r, remaining_years)

    # ③ 年金公式換算月領金額
    #    PMT = T × (r_monthly) / (1 - (1 + r_monthly)^(-n))
    T = accumulated
    r_monthly = (data.annuity_return / 100) / 12
    n = data.payout_years * 12
    if r_monthly > 0:
        monthly_pension = T * r_monthly / (1 - math.pow(1 + r_monthly, -n))
    else:
        monthly_pension = T / n   # 無利率時直接均分

    return LaborPensionResult(
        total_accumulated=round(T, 0),
        monthly_pension=round(monthly_pension, 0),
        past_contribution_value=round(accumulated, 0),   # 可細化拆分
        future_contribution_value=0
    )
```

---

**後端 — 新增 API Endpoint（`backend/app/routers/planners.py`）**

```python
@router.post("/labor-pension/estimate", response_model=LaborPensionResult)
def estimate_labor_pension(data: LaborPensionEstimate):
    from app.core.calculators.retirement_planner import calculate_labor_pension_new
    return calculate_labor_pension_new(data)
```

---

**前端 — `calcApi.ts` 新增方法**

```ts
export interface LaborPensionEstimate {
  current_monthly_salary: number;
  years_of_service: number;
  years_to_retirement: number;
  salary_growth_rate: number;
  employer_contribution_rate: number;
  employee_contribution_rate: number;
  guaranteed_return: number;
  payout_years: number;
  annuity_return: number;
}

export interface LaborPensionResult {
  total_accumulated: number;
  monthly_pension: number;
  past_contribution_value: number;
  future_contribution_value: number;
}

// 加入 calcApi 物件：
estimateLaborPension: (data: LaborPensionEstimate) =>
  api.post<LaborPensionResult>('/planners/labor-pension/estimate', data),
```

---

**前端 — `RetirementPlanner.tsx` 新增折疊式輔助試算面板**

在輸入欄位「勞退每月收入」上方加入折疊面板，點擊標題展開：

```tsx
const [showLaborHelper, setShowLaborHelper] = useState(false);
const [laborInput, setLaborInput] = useState({
  current_monthly_salary: 60000,
  years_of_service: 10,
  // years_to_retirement 自動從 goal.target_retirement_age - currentAge 計算
  salary_growth_rate: 0.5,   // 預設保守值，台灣薪資長期成長偏低
  employer_contribution_rate: 6.0,
  employee_contribution_rate: 0.0,
  guaranteed_return: 2.0,
  payout_years: 20,
  annuity_return: 2.0,
});
const [laborResult, setLaborResult] = useState<LaborPensionResult | null>(null);

const handleLaborEstimate = async () => {
  const years_to_retirement = goal.target_retirement_age - (new Date().getFullYear() - /* birth_year */);
  const response = await calcApi.estimateLaborPension({
    ...laborInput,
    years_to_retirement,
  });
  setLaborResult(response.data);
};

const applyLaborPension = () => {
  if (laborResult) {
    setGoal(prev => ({ ...prev, labor_pension_monthly: laborResult.monthly_pension }));
  }
};
```

**UI 呈現**（折疊面板，位置在「勞退每月收入」輸入框正上方）：

```
┌─ 🧮 勞退新制試算輔助  [▼ 展開] ─────────────────────┐
│  現在月薪         已工作年資    薪資年成長率           │
│  [60,000 TWD]    [10 年]      [2.0 %]               │
│                                                      │
│  雇主提撥率        自提率       退休後領取年數          │
│  [6.0 %]         [0.0 %]     [20 年]                │
│                                                      │
│  * 距退休年數自動由「目標退休年齡 - 目前年齡」帶入        │
│                                                      │
│           [▶ 開始試算]                               │
│  ────────────────────────────────────────────────   │
│  退休時勞退帳戶總額：NT$ 4,523,780                    │
│  年金公式每月可領：  NT$  22,618                     │
│                                                      │
│           [✓ 套用至規劃]  ← 填入「勞退每月收入」       │
└──────────────────────────────────────────────────────┘
```

**重要注意事項**
- 勞退新制 2005/7/1 起施行，`years_of_service` 最多回推至 2005 年，超過部分屬舊制（另案處理，目前提示說明即可）
- 雇主提撥率法定最低 6%，介面預設 6%，但應允許調整以反映個別情況
- 自提率 0–6%（超過 6% 部分不享稅前抵扣優惠，但個人可自行增加）

---

### CONTENT-08 — 教育規劃支援多子女 🟡 HIGH

**現況問題**
`EducationPlanner.tsx` 只支援單一 `ChildEducationGoal` state，無法處理多個孩子各自不同的入學時點和費用。

**後端確認**
`backend/app/core/calculators/education_planner.py` 的 `analyzeEducation()` 目前接受單一 `ChildEducationGoal`，需確認是否需要改為接收陣列，或保持單一並讓前端迴圈呼叫。

建議方式：**保持後端單一計算，前端管理陣列並逐一呼叫，最後合併結果顯示「總月儲蓄需求」**。

---

**前端改動（`EducationPlanner.tsx`）**

```tsx
// 改為陣列 state
const [children, setChildren] = useState<ChildEducationGoal[]>([
  { child_name: "孩子 A", current_age: 3, start_college_age: 18, years_in_college: 4,
    annual_cost_today: 300000, education_inflation: 3.5, investment_return_rate: 6.0, current_savings: 100000 }
]);
const [analyses, setAnalyses] = useState<EducationAnalysis[]>([]);

// 新增孩子
const addChild = () => {
  const label = `孩子 ${String.fromCharCode(65 + children.length)}`;
  setChildren(prev => [...prev, { child_name: label, current_age: 0, start_college_age: 18,
    years_in_college: 4, annual_cost_today: 300000, education_inflation: 3.5,
    investment_return_rate: 6.0, current_savings: 0 }]);
};

// 移除孩子
const removeChild = (index: number) => {
  setChildren(prev => prev.filter((_, i) => i !== index));
};

// 計算：逐一呼叫 API，收集所有結果
const calculateAll = async () => {
  const results = await Promise.all(
    children.map(child => calcApi.analyzeEducation(child).then(r => r.data))
  );
  setAnalyses(results);
};
```

**UI 設計**
- 每個孩子一張卡片，右上角有「🗑 移除」按鈕（只有超過一個孩子時才顯示）
- 卡片標題顯示孩子姓名 + 距入學年數
- 最下方一個「＋ 新增孩子」按鈕（最多 5 人）
- 底部加「合計每月儲蓄需求」卡片，數值為所有孩子 `monthly_savings_needed` 加總

---

### CONTENT-09 — 保險規劃分為四大缺口類型，簡化現有保障輸入 🟡 HIGH

**現況問題**
1. `InsurancePlanner.tsx` 只計算「壽險（死亡）缺口」，沒有失能、醫療、意外缺口
2. 現有保障輸入為單一總額，無法反映「有壽險但沒失能險」的現實情況
3. `existing_accident_insurance` 已有欄位但後端未使用（見 BUG-09）

**設計方向：四個 Tab 各自獨立計算缺口**

| Tab | 中文 | 計算邏輯 |
|-----|------|---------|
| life | 壽險缺口 | 家庭責任總額 − 現有壽險 − 流動資產 |
| disability | 失能缺口 | 月收入 × 失能替代率 × 失能年數 × 12 − 現有失能險給付 |
| medical | 醫療缺口 | 預估住院費用 + 手術費 + 癌症治療費 − 現有醫療險 |
| accident | 意外缺口 | 意外失能/死亡需求 − 現有意外險 |

---

**後端 Schema 擴充（`backend/app/schemas.py`）**

在現有 `InsuranceNeeds` 之外，新增各類型的輸入：

```python
class DisabilityGapRequest(BaseModel):
    monthly_income: float = 60000        # 月收入
    disability_replace_rate: float = 70  # 失能所得替代率（%，目標）
    disability_years: int = 5            # 預估失能年數
    existing_disability_monthly: float = 0  # 現有失能險每月給付

class MedicalGapRequest(BaseModel):
    annual_medical_needed: float = 300000  # 預估年醫療費
    cancer_lump_needed: float = 1000000    # 癌症一次性需求
    existing_medical_annual: float = 0
    existing_cancer_lump: float = 0

class AccidentGapRequest(BaseModel):
    accident_death_needed: float = 3000000
    accident_disability_needed: float = 2000000
    existing_accident_death: float = 0
    existing_accident_disability: float = 0
```

---

**後端計算函式（`backend/app/core/calculators/insurance_planner.py`）**

新增三個函式（壽險已有，補齊其他三個）：

```python
def calculate_disability_gap(data: DisabilityGapRequest) -> dict:
    monthly_need = data.monthly_income * (data.disability_replace_rate / 100)
    total_need = monthly_need * 12 * data.disability_years
    gap = max(0, (monthly_need - data.existing_disability_monthly) * 12 * data.disability_years)
    return {"monthly_need": monthly_need, "total_need": total_need, "gap_monthly": max(0, monthly_need - data.existing_disability_monthly)}

def calculate_medical_gap(data: MedicalGapRequest) -> dict:
    annual_gap = max(0, data.annual_medical_needed - data.existing_medical_annual)
    cancer_gap = max(0, data.cancer_lump_needed - data.existing_cancer_lump)
    return {"annual_gap": annual_gap, "cancer_gap": cancer_gap}

def calculate_accident_gap(data: AccidentGapRequest) -> dict:
    death_gap = max(0, data.accident_death_needed - data.existing_accident_death)
    disability_gap = max(0, data.accident_disability_needed - data.existing_accident_disability)
    return {"death_gap": death_gap, "disability_gap": disability_gap}
```

---

**前端 UI 改動（`InsurancePlanner.tsx`）**

- 頁面頂部加 4 個 Tab：壽險缺口 / 失能缺口 / 醫療缺口 / 意外缺口
- 每個 Tab 有各自的輸入區 + 結果區（設計風格與現有壽險頁一致）
- **現有保障輸入原則：「按類型填金額，不需輸入每張保單」**
  - 壽險：現有壽險保額總計（只填一個數字）
  - 失能：現有失能險每月給付（只填月領金額）
  - 醫療：現有實支實付年度上限 + 重大傷病一次金
  - 意外：現有意外險死亡保額 + 失能保額
- 右側加「保障摘要儀表板」：四類缺口用顏色條一目了然（已足夠 = success，有缺口 = warn，嚴重不足 = danger）

---

### CONTENT-06 — 財務健康評分加入後端計算 🟢 MEDIUM

目前 `dynamicScores` 在前端 `useMemo` 中計算。可考慮移至後端 `financial_core.py`，讓 `FinancialMetrics` 回傳 `health_score` 欄位，前端直接顯示。

**注意**：目前 `dynamicScores.tax` 用 `debt_to_asset_ratio` 代替稅務指標，語意不對，欄位名稱應改為 `debt_health` 或修正為真正的稅務相關計算。

---

### CONTENT-10 — 勞保老年年金試算輔助（配合勞退新制） 🟡 HIGH

> 勞保老年給付與勞退新制為兩套獨立制度，共同構成台灣退休收入第一、二層。理專需要同時幫客戶試算兩者，才能得出完整的政府退休金來源。

**勞保老年年金公式（兩個公式取高）：**
```
公式一：平均月投保薪資 × 年資 × 0.775% + 3,000
公式二：平均月投保薪資 × 年資 × 1.55%
每月可領 = max(公式一, 公式二)
```

**限制說明：**
- 投保薪資上限 45,800 元（2024年，每年調整）
- 「最高60個月平均投保薪資」簡化為現在投保薪資，並加說明「實際以勞保局試算表為準」
- 最低開始請領年齡：65歲（逐步調整中）

---

**後端 Schema（`backend/app/schemas.py`）**

```python
class LaborInsuranceEstimate(BaseModel):
    monthly_insured_salary: float   # 月投保薪資（薪資單上可查，上限 45,800）
    total_insured_years: int        # 預計總投保年資（到退休）

class LaborInsuranceResult(BaseModel):
    formula1_monthly: float         # 公式一結果
    formula2_monthly: float         # 公式二結果
    monthly_pension: float          # 取高值（實際每月可領）
    note: str                       # 說明文字
```

**後端計算函式（`backend/app/core/calculators/retirement_planner.py`）**

```python
def calculate_labor_insurance_pension(data: LaborInsuranceEstimate) -> LaborInsuranceResult:
    MAX_INSURED_SALARY = 45800
    salary = min(data.monthly_insured_salary, MAX_INSURED_SALARY)
    years = data.total_insured_years

    formula1 = salary * years * 0.00775 + 3000
    formula2 = salary * years * 0.0155
    monthly = max(formula1, formula2)

    return LaborInsuranceResult(
        formula1_monthly=round(formula1, 0),
        formula2_monthly=round(formula2, 0),
        monthly_pension=round(monthly, 0),
        note="依最高60個月平均投保薪資簡化試算，實際金額以勞保局試算表為準。"
    )
```

**後端 Endpoint（`backend/app/routers/planners.py`）**

```python
@router.post("/labor-insurance/estimate", response_model=LaborInsuranceResult)
def estimate_labor_insurance(data: LaborInsuranceEstimate):
    from app.core.calculators.retirement_planner import calculate_labor_insurance_pension
    return calculate_labor_insurance_pension(data)
```

**前端 — `RetirementPlanner.tsx`**

在勞退新制試算面板旁（或同一折疊區塊內）加入第二個試算器「勞保老年年金試算」：

```
┌─ 🏛 勞保老年年金試算  [▼ 展開] ────────────────────┐
│  月投保薪資                  預計總投保年資           │
│  [45,800 TWD]               [30 年]                │
│                                                     │
│           [▶ 試算]                                  │
│  ──────────────────────────────────────────────    │
│  公式一：NT$ 24,405   公式二：NT$ 21,390            │
│  每月可領（取高）：NT$ 24,405                       │
│  ※ 實際金額以勞保局試算表為準                        │
│                                                     │
│           [✓ 套用至規劃]                            │
└─────────────────────────────────────────────────────┘
```

**驗收標準**
輸入：月投保薪資 45,800、年資 30 年
- 公式一：45,800 × 30 × 0.775% + 3,000 = **13,651**
- 公式二：45,800 × 30 × 1.55% = **21,297**
- 取高 → 每月可領 **21,297 元**

---

### CONTENT-11 — 多子女合併圖表 X 軸改為西元年度 🟡 HIGH

**現況問題**
`EducationPlanner.tsx` 的圖表 X 軸目前顯示「孩子年齡」，多孩子時各自年齡不同，無法合併為統一時間軸，看不出哪一年現金流壓力最大。

**改法：X 軸改為西元年，Y 軸為當年所有孩子合計需求**

```tsx
// 前端資料轉換邏輯
const currentYear = new Date().getFullYear();

// 每個孩子的試算結果都有逐年資料
// 將所有孩子的資料對齊到同一年度軸
const mergedByYear: Record<number, { savings: number; tuition: number }> = {};

analyses.forEach((analysis, idx) => {
  const child = children[idx];
  const yearsUntilCollege = child.start_college_age - child.current_age;

  analysis.yearly_data.forEach((row, i) => {
    const year = currentYear + i;
    if (!mergedByYear[year]) mergedByYear[year] = { savings: 0, tuition: 0 };
    mergedByYear[year].savings += row.monthly_savings_needed * 12;
    mergedByYear[year].tuition += row.tuition_cost ?? 0;
  });
});

// 轉為 Recharts 陣列格式
const chartData = Object.entries(mergedByYear)
  .sort(([a], [b]) => Number(a) - Number(b))
  .map(([year, data]) => ({ year: Number(year), ...data }));
```

**圖表設計**
- X 軸：西元年（2025、2026… 到最晚一個孩子畢業）
- 藍色柱：當年所有孩子合計**月儲蓄需求 × 12**（存錢期）
- 紅色柱：當年所有孩子合計**學費支出**（就讀期）
- Tooltip 顯示：哪個孩子今年幾歲、各自貢獻多少
- 底部加摘要：「現金流壓力最大年份：2035 年，合計需支出 NT$ 650,000」

---

### CONTENT-12 — 資產規劃模擬後預留資產配置欄位 🟢 MEDIUM

**目的**
退休規劃計算後，FA 可記錄客戶「建議資產配置」方向，作為下次複診的對照基準，日後可接資產配置分析功能。

**前端 — `RetirementPlanner.tsx` 結果區下方新增折疊區塊**

```tsx
// 資產配置備忘（選填，只儲存不計算）
const ASSET_TYPES = [
  { key: 'tw_etf',      label: '台股 ETF' },
  { key: 'us_etf',      label: '美股 ETF' },
  { key: 'fund',        label: '基金' },
  { key: 'bond',        label: '債券' },
  { key: 'cash',        label: '定存／現金' },
  { key: 'real_estate', label: '房地產' },
  { key: 'other',       label: '其他' },
];

const [assetAllocation, setAssetAllocation] = useState(
  Object.fromEntries(ASSET_TYPES.map(a => [a.key, 0]))
);
```

**UI 呈現**

```
┌─ 📋 資產配置備忘（選填）─────────────────────────────┐
│  台股 ETF    美股 ETF    基金       債券              │
│  [______]   [______]   [______]  [______]  TWD      │
│                                                      │
│  定存/現金   房地產      其他                         │
│  [______]   [______]   [______]  TWD                │
│                                                      │
│  合計：NT$ 0  （占退休目標 0%）                      │
│  ※ 此欄位為備忘用途，不影響試算結果。日後將開發配置分析。│
└──────────────────────────────────────────────────────┘
```

**後端 Schema 預留（`backend/app/schemas.py`）**

```python
class AssetAllocationNote(BaseModel):
    tw_etf: float = 0
    us_etf: float = 0
    fund: float = 0
    bond: float = 0
    cash: float = 0
    real_estate: float = 0
    other: float = 0
    # 儲存於 client 的 notes 欄位（JSON 字串），等資料庫擴充後再建獨立表
```

---

## 第四點五階段：子女教育儲存 + 資產增值規劃

> ⚠️ **給 Gemini 的執行須知**
> 本階段每個項目都有明確的「需要做的事」清單，請**只做清單內的事**，不要自行新增功能、不要改動未提及的檔案、不要新增未要求的欄位。如有疑問請停下來回報，不要猜測。

---

### EDU-SAVE-01 — 子女教育規劃資料存入後端 DB 🔴 HIGH

**問題**
目前 `EducationPlanner.tsx` 的子女陣列只存在 React state，離開頁面或重新整理就消失，回到只有一個孩子。

**只需要做以下事項，不要做其他的：**

---

**步驟 1：後端新增資料表（`backend/app/models.py`）**

新增一個 Model，不要修改其他 Model：

```python
class ClientEducationGoal(Base):
    __tablename__ = "client_education_goals"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    child_name = Column(String, default="孩子")
    current_age = Column(Integer, default=0)
    start_college_age = Column(Integer, default=18)
    years_in_college = Column(Integer, default=4)
    annual_cost_today = Column(Float, default=300000)
    education_inflation = Column(Float, default=3.5)
    investment_return_rate = Column(Float, default=6.0)
    current_savings = Column(Float, default=0)
    sort_order = Column(Integer, default=0)   # 顯示順序
```

在 `backend/app/database.py` 的 `Base.metadata.create_all(bind=engine)` 已存在，新 table 會自動建立，不需要額外操作。

---

**步驟 2：後端新增 Schema（`backend/app/schemas.py`）**

新增以下兩個 class，不要修改其他 class：

```python
class EducationGoalDB(BaseModel):
    id: Optional[int] = None
    child_name: str = "孩子"
    current_age: int = 0
    start_college_age: int = 18
    years_in_college: int = 4
    annual_cost_today: float = 300000
    education_inflation: float = 3.5
    investment_return_rate: float = 6.0
    current_savings: float = 0
    sort_order: int = 0

    class Config:
        from_attributes = True

class EducationGoalList(BaseModel):
    goals: List[EducationGoalDB]
```

---

**步驟 3：後端新增 Endpoints（`backend/app/routers/clients.py`）**

新增以下三個 endpoint，加在檔案最後，不要修改其他 endpoint：

```python
@router.get("/{client_id}/education-goals", response_model=List[EducationGoalDB])
def get_education_goals(client_id: int, db: Session = Depends(get_db)):
    goals = db.query(ClientEducationGoal)\
        .filter(ClientEducationGoal.client_id == client_id)\
        .order_by(ClientEducationGoal.sort_order)\
        .all()
    return goals

@router.put("/{client_id}/education-goals")
def save_education_goals(client_id: int, data: EducationGoalList, db: Session = Depends(get_db)):
    # 刪除該客戶所有現有子女資料，重新寫入
    db.query(ClientEducationGoal)\
        .filter(ClientEducationGoal.client_id == client_id)\
        .delete()
    for i, goal in enumerate(data.goals):
        db_goal = ClientEducationGoal(
            client_id=client_id,
            child_name=goal.child_name,
            current_age=goal.current_age,
            start_college_age=goal.start_college_age,
            years_in_college=goal.years_in_college,
            annual_cost_today=goal.annual_cost_today,
            education_inflation=goal.education_inflation,
            investment_return_rate=goal.investment_return_rate,
            current_savings=goal.current_savings,
            sort_order=i,
        )
        db.add(db_goal)
    db.commit()
    return {"status": "ok", "saved": len(data.goals)}
```

記得在檔案頂部 import：
```python
from app.models import ClientEducationGoal
from app.schemas import EducationGoalDB, EducationGoalList
```

---

**步驟 4：前端新增 API 方法（`frontend/src/api/calcApi.ts`）**

新增以下兩個方法到 `calcApi` 物件，不要修改其他方法：

```ts
export interface EducationGoalDB {
  id?: number;
  child_name: string;
  current_age: number;
  start_college_age: number;
  years_in_college: number;
  annual_cost_today: number;
  education_inflation: number;
  investment_return_rate: number;
  current_savings: number;
  sort_order: number;
}

// 加入 calcApi：
getEducationGoals: (clientId: number) =>
  api.get<EducationGoalDB[]>(`/clients/${clientId}/education-goals`),

saveEducationGoals: (clientId: number, goals: EducationGoalDB[]) =>
  api.put(`/clients/${clientId}/education-goals`, { goals }),
```

---

**步驟 5：前端修改 `EducationPlanner.tsx`**

只做以下修改，不要動其他邏輯：

1. 加入 `useClient` hook 取得 `selectedClient`
2. 加入 `useEffect`：當 `selectedClient` 變更時，從後端載入子女資料
3. 加入「儲存」按鈕，點擊時呼叫 `calcApi.saveEducationGoals()`
4. 儲存成功顯示 `toast.success('子女規劃已儲存')`，失敗顯示 `toast.error(...)`

```tsx
const { selectedClient } = useClient();

// 載入子女資料
useEffect(() => {
  if (selectedClient?.id) {
    calcApi.getEducationGoals(selectedClient.id)
      .then(res => {
        if (res.data.length > 0) {
          setChildren(res.data.map(g => ({
            child_name: g.child_name,
            current_age: g.current_age,
            start_college_age: g.start_college_age,
            years_in_college: g.years_in_college,
            annual_cost_today: g.annual_cost_today,
            education_inflation: g.education_inflation,
            investment_return_rate: g.investment_return_rate,
            current_savings: g.current_savings,
          })));
        }
      })
      .catch(() => {});  // 若無資料保留預設值
  }
}, [selectedClient?.id]);

// 儲存函式
const saveGoals = async () => {
  if (!selectedClient?.id) { toast.error('請先選擇客戶'); return; }
  try {
    await calcApi.saveEducationGoals(selectedClient.id,
      children.map((c, i) => ({ ...c, sort_order: i }))
    );
    toast.success('子女規劃已儲存');
  } catch {
    toast.error('儲存失敗，請稍後再試');
  }
};
```

儲存按鈕放在「新增孩子」按鈕旁邊：
```tsx
<button onClick={saveGoals}
  className="px-4 py-2 bg-royal-600 hover:bg-royal-700 text-white text-xs font-bold rounded-xl">
  儲存規劃
</button>
```

**驗收標準**
1. 新增孩子「YOYO」後按「儲存規劃」，重新整理頁面，YOYO 仍然存在
2. 切換到其他客戶，再切回來，子女資料正確對應各自的客戶

---

### ASSET-01 — 資產增值規劃（多資產類型終值試算）🟡 HIGH

**功能描述**
讓 FA 為客戶輸入各類資產的現值與預估年化投報率，系統計算各項資產的未來終值，並加總顯示整體財富成長預測。

**只需要做以下事項，不要做其他的：**

---

**步驟 1：後端新增 Schema（`backend/app/schemas.py`）**

新增以下 class，不要修改其他 class：

```python
class AssetItem(BaseModel):
    name: str                    # 資產名稱，例如「台積電 ETF」
    asset_type: str              # 類型：stock / bond / etf / fund / cash / real_estate / other
    current_value: float         # 現值（元）
    annual_return_rate: float    # 預估年化投報率（%，例如 6.0）
    monthly_addition: float = 0  # 每月定期加碼（元，可填 0）

class AssetProjectionRequest(BaseModel):
    assets: List[AssetItem]
    years: int = 20              # 試算年數

class AssetYearData(BaseModel):
    year: int                    # 第幾年
    total_value: float           # 該年總資產
    by_type: dict                # 各類型小計，例如 {"stock": 100萬, "bond": 50萬}

class AssetProjectionResponse(BaseModel):
    final_total: float           # 終值總計
    total_principal: float       # 總投入本金
    total_return: float          # 總獲利
    timeline: List[AssetYearData]
```

---

**步驟 2：後端新增計算函式（`backend/app/core/calculators/asset_projection.py`）新增檔案**

```python
import math
from app.schemas import AssetProjectionRequest, AssetProjectionResponse, AssetYearData

def calculate_asset_projection(data: AssetProjectionRequest) -> AssetProjectionResponse:
    timeline = []
    # 追蹤各資產每年餘額
    balances = [a.current_value for a in data.assets]
    total_principal = sum(a.current_value for a in data.assets)

    for yr in range(1, data.years + 1):
        year_values = []
        for i, asset in enumerate(data.assets):
            r = asset.annual_return_rate / 100
            # 本年成長：上年餘額 × (1+r) + 每月加碼 × 12 × (1+r/2)（簡化複利）
            new_balance = balances[i] * (1 + r) + asset.monthly_addition * 12 * (1 + r / 2)
            balances[i] = new_balance
            year_values.append((asset.asset_type, new_balance))
            total_principal += asset.monthly_addition * 12  # 累計本金（只在第一年後）

        total_value = sum(v for _, v in year_values)
        by_type: dict = {}
        for atype, val in year_values:
            by_type[atype] = by_type.get(atype, 0) + val

        timeline.append(AssetYearData(
            year=yr,
            total_value=round(total_value, 0),
            by_type={k: round(v, 0) for k, v in by_type.items()}
        ))

    final_total = balances[0] if len(balances) == 0 else sum(balances)
    # total_principal 已在迴圈中累計，但初始值已加，需扣除迴圈重複
    init_principal = sum(a.current_value for a in data.assets)
    added_principal = sum(a.monthly_addition * 12 * data.years for a in data.assets)
    total_principal = init_principal + added_principal

    return AssetProjectionResponse(
        final_total=round(final_total, 0),
        total_principal=round(total_principal, 0),
        total_return=round(final_total - total_principal, 0),
        timeline=timeline
    )
```

---

**步驟 3：後端新增 Endpoint（`backend/app/routers/tools.py`）**

在檔案最後新增一個 endpoint，不要修改其他 endpoint：

```python
@router.post("/asset-projection", response_model=AssetProjectionResponse)
def project_assets(data: AssetProjectionRequest):
    from app.core.calculators.asset_projection import calculate_asset_projection
    try:
        return calculate_asset_projection(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
```

記得在頂部加入 schema import：
```python
from app.schemas import ..., AssetProjectionRequest, AssetProjectionResponse
```

---

**步驟 4：前端新增 API 方法（`frontend/src/api/calcApi.ts`）**

新增以下 interface 和方法，不要修改其他：

```ts
export interface AssetItem {
  name: string;
  asset_type: 'stock' | 'bond' | 'etf' | 'fund' | 'cash' | 'real_estate' | 'other';
  current_value: number;
  annual_return_rate: number;
  monthly_addition: number;
}

export interface AssetYearData {
  year: number;
  total_value: number;
  by_type: Record<string, number>;
}

export interface AssetProjectionResponse {
  final_total: number;
  total_principal: number;
  total_return: number;
  timeline: AssetYearData[];
}

// 加入 calcApi：
projectAssets: (data: { assets: AssetItem[]; years: number }) =>
  api.post<AssetProjectionResponse>('/tools/asset-projection', data),
```

---

**步驟 5：前端新增頁面（`frontend/src/pages/Tools/AssetProjection.tsx`）新增檔案**

UI 設計規格（遵守現有設計語言，不要發明新樣式）：

**左側輸入區：**
```
┌─ 資產增值試算 ─────────────────────────────────────┐
│  試算年數：[20] 年                                  │
│                                                    │
│  ┌─ 資產 1 ─────────────────────────────────────┐ │
│  │  資產名稱    資產類型                          │ │
│  │  [台股ETF ]  [ETF ▼]                         │ │
│  │                                               │ │
│  │  現值（TWD）  年化投報率    每月加碼            │ │
│  │  [500,000]  [7.0 %]      [5,000 TWD]         │ │
│  └─────────────────────────────── [🗑] ──────────┘ │
│                                                    │
│  ┌─ 資產 2 ─────────────────────────────────────┐ │
│  │  ...                                          │ │
│  └───────────────────────────────────────────────┘ │
│                                                    │
│  [＋ 新增資產]          [▶ 開始試算]               │
└────────────────────────────────────────────────────┘
```

資產類型下拉選項（固定這些，不要自行增加）：
```ts
const ASSET_TYPES = [
  { value: 'stock',       label: '股票' },
  { value: 'etf',         label: 'ETF' },
  { value: 'fund',        label: '基金' },
  { value: 'bond',        label: '債券' },
  { value: 'cash',        label: '定存/現金' },
  { value: 'real_estate', label: '不動產' },
  { value: 'other',       label: '其他' },
];
```

**右側結果區：**
- 三個 KPI 卡片：終值總計 / 投入本金 / 預估獲利
- 折線圖（Recharts `LineChart`）：X 軸為年，Y 軸為總資產，使用現有 `formatCurrency` 格式化
- 圖表使用 `royal-600` 色系，與全站一致

**步驟 6：側邊欄新增入口（`frontend/src/App.tsx`）**

在側邊欄導航清單加入新頁面，放在 TVM 計算機下方：
```tsx
{ id: 'asset-projection', label: '資產增值規劃', icon: TrendingUp, desc: '多資產終值試算' }
```

並在主內容區加入對應的條件渲染：
```tsx
{currentTab === 'asset-projection' && <AssetProjection />}
```

**驗收標準**
1. 側邊欄出現「資產增值規劃」選項
2. 新增兩筆資產（股票 + ETF），填入現值與投報率，按「開始試算」，右側出現終值與折線圖
3. 終值計算正確：單筆 100 萬、7%、20 年（不加碼）= 約 386 萬
4. 每月加碼正確：100 萬 + 每月 5,000、7%、20 年 = 約 386 萬 + 額外複利成長

---



### FEAT-04 — 客戶資產增減趨勢圖 🟡 HIGH

**目的**
目前客戶資料只有當下快照，看不出資產是否長期成長。每次 FA 更新資料時自動存一筆歷史紀錄，累積後可呈現趨勢。

---

**後端 — 新增歷史紀錄資料表**

在 `backend/app/models.py` 新增 Model：

```python
class ClientAssetHistory(Base):
    __tablename__ = "client_asset_history"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"), nullable=False)
    recorded_at = Column(DateTime, default=datetime.utcnow)
    total_assets = Column(Float, default=0)
    liquid_assets = Column(Float, default=0)
    total_liabilities = Column(Float, default=0)
    net_worth = Column(Float, default=0)         # total_assets - total_liabilities
    notes = Column(String, nullable=True)        # FA 可手動加備註（換工作、買房等）
```

在 `backend/app/routers/clients.py` 的 **PATCH /clients/{id}** endpoint 更新完成後，自動插入一筆歷史記錄：

```python
# 在 update_client() 的最後加入
history = ClientAssetHistory(
    client_id=client_id,
    total_assets=updated_data.total_assets,
    liquid_assets=updated_data.liquid_assets,
    total_liabilities=updated_data.total_liabilities,
    net_worth=updated_data.total_assets - updated_data.total_liabilities,
)
db.add(history)
db.commit()
```

新增查詢 endpoint：

```python
@router.get("/{client_id}/asset-history")
def get_asset_history(client_id: int, db: Session = Depends(get_db)):
    history = db.query(ClientAssetHistory)\
        .filter(ClientAssetHistory.client_id == client_id)\
        .order_by(ClientAssetHistory.recorded_at.asc())\
        .all()
    return history
```

---

**前端 — `calcApi.ts` 新增方法**

```ts
export interface AssetHistoryPoint {
  id: number;
  recorded_at: string;   // ISO datetime
  total_assets: number;
  liquid_assets: number;
  net_worth: number;
  notes: string | null;
}

// 加入 calcApi：
getAssetHistory: (clientId: number) =>
  api.get<AssetHistoryPoint[]>(`/clients/${clientId}/asset-history`),
```

---

**前端 — `FinancialDashboard.tsx` 新增趨勢圖區塊**

放在 KPI 卡片下方，診斷區上方：

```tsx
// 雙圖表設計
// 上：折線圖（總資產 + 淨資產走勢）
// 下：長條圖（每次記錄的淨增減，正值藍色，負值紅色）

<ResponsiveContainer width="100%" height={200}>
  <ComposedChart data={historyData}>
    <XAxis
      dataKey="recorded_at"
      tickFormatter={(v) => format(new Date(v), 'yyyy/MM')}
    />
    <YAxis tickFormatter={(v) => `${(v/10000).toFixed(0)}萬`} />
    <Tooltip
      formatter={(v: number) => formatCurrency(v)}
      labelFormatter={(v) => format(new Date(v), 'yyyy年MM月dd日')}
    />
    <Line dataKey="total_assets" name="總資產" stroke="#3B6FF0" strokeWidth={2} dot={false} />
    <Line dataKey="net_worth"    name="淨資產" stroke="#10B981" strokeWidth={2} dot={false} strokeDasharray="5 5" />
    <Bar  dataKey="delta"        name="本期增減"
          fill="#3B6FF0"
          label={false}
          // 負值自動顯示紅色
          // 需要在資料轉換時計算 delta = 本期 net_worth - 上期 net_worth
    />
  </ComposedChart>
</ResponsiveContainer>
```

**圖表下方說明文字**
> ※ 每次更新客戶資料時自動記錄。資產增減可能來自投資損益、收支變化或資料修正，供長期趨勢參考。

**FA 可在每次記錄上加備註**（可選）：換工作、購屋、保單調整、年度財務體檢⋯

---

**驗收標準**
1. PATCH 客戶資料後，`client_asset_history` 自動新增一筆
2. `FinancialDashboard` 顯示折線圖，有兩條線（總資產 / 淨資產）
3. 底部長條圖顯示每期增減，負值顯示紅色

---

### REPORT-01 — 客戶規劃摘要報告（有邏輯的理專建議） 🟡 HIGH

**設計原則**

報告的核心價值不是「告訴客戶缺口是多少」，而是「解釋為什麼要按這個順序處理、用什麼工具最合適、現在不做的後果是什麼」。系統依照固定邏輯產生建議，FA 再補充個人意見，避免出現「缺口100萬 → 補壽險100萬」這種零價值建議。

---

**理專建議的標準優先順序（固定邏輯，不可跳過）**

```
優先級 1  緊急備用金      liquid_assets ÷ monthly_expenses ≥ 6 個月
優先級 2  意外險保障      意外死亡 + 意外失能缺口
優先級 3  失能保障        月收入替代率是否達 70%
優先級 4  醫療保障        癌症一次金 + 住院日額 + 手術費
優先級 5  壽險保障        家庭責任缺口（有撫養對象才適用）
優先級 6  子女教育        每月儲蓄缺口（保障完整後才顯示）
優先級 7  退休規劃        每月退休缺口（保障完整後才顯示）
（稅務規劃  視客戶情況個別討論，報告暫不納入）
```

**防呆規則（後端邏輯）**：
- 緊急備用金不足時，建議文字加警示：「建議先完成備用金，再進行後續投資或保障規劃」
- 任何保障缺口未填補時，不出現退休/教育的「投資配置」建議
- 不出現任何具體商品名稱（不說「南山人壽」、「元大台灣50」）
- 只說工具類型：定期壽險、失能扶助險、實支實付醫療險

---

**後端 — 報告產生器（`backend/app/core/report_generator.py`）新增檔案**

```python
from dataclasses import dataclass
from typing import List

@dataclass
class RecommendationItem:
    priority: int
    category: str           # "緊急備用金" / "意外險" / "失能" / "醫療" / "壽險" / "教育" / "退休"
    status: str             # "danger" / "warn" / "ok"
    gap_summary: str        # 一行數字摘要
    reason: str             # 為什麼這個優先：客觀理由
    suggestion: str         # 建議用什麼工具、大方向
    timing: str             # 建議何時處理

def generate_recommendations(client, metrics, gaps) -> List[RecommendationItem]:
    items = []
    priority = 1

    # 層 1：緊急備用金
    emergency_months = metrics.liquid_assets / metrics.monthly_expenses if metrics.monthly_expenses else 0
    if emergency_months < 6:
        items.append(RecommendationItem(
            priority=priority,
            category="緊急備用金",
            status="danger" if emergency_months < 3 else "warn",
            gap_summary=f"目前 {emergency_months:.1f} 個月，距建議 6 個月尚缺 {(6 - emergency_months) * metrics.monthly_expenses:,.0f} 元",
            reason="緊急備用金是所有財務規劃的地基。若發生突發狀況（失業、醫療、意外），無備用金將被迫賣出投資資產，可能在低點出場造成二次損失，並影響後續所有規劃的執行。",
            suggestion="建議存入流動性高的帳戶（活存、貨幣市場基金），確保 3 個工作日內可動用。達標前，其他投資與保障規劃同步推進但以此為最高優先。",
            timing="立即開始，建議 6–12 個月內完成"
        ))
        priority += 1

    # 層 2：意外險
    if gaps.get("accident_gap", 0) > 0:
        items.append(RecommendationItem(
            priority=priority,
            category="意外保障",
            status="warn",
            gap_summary=f"意外死亡缺口 {gaps['accident_death_gap']:,.0f} 元，意外失能缺口 {gaps['accident_disability_gap']:,.0f} 元",
            reason="意外險保費為所有險種最低，CP 值最高。意外造成的死亡或失能雖非最高機率事件，但後果嚴重且難以預測，應最優先以低成本工具覆蓋。",
            suggestion="建議以意外傷害險補足死亡保額，搭配意外失能附約覆蓋長期失能風險。",
            timing="保費低，建議本季內完成"
        ))
        priority += 1

    # 層 3：失能
    if gaps.get("disability_gap_monthly", 0) > 0:
        items.append(RecommendationItem(
            priority=priority,
            category="失能保障",
            status="danger",
            gap_summary=f"每月失能收入缺口 {gaps['disability_gap_monthly']:,.0f} 元",
            reason="統計顯示 45 歲前因病或意外造成長期失能的機率遠高於死亡。失能不僅中斷收入，更增加照護支出，是壯年期最易被低估的財務風險。",
            suggestion="建議以失能扶助險或失能照護險補足每月收入替代率至 70%。失能扶助險以失能等級給付，失能照護險需達重度失能，建議依預算優先考量失能扶助型。",
            timing="優先程度高，建議 3 個月內規劃"
        ))
        priority += 1

    # 層 4：醫療
    if gaps.get("medical_annual_gap", 0) > 0 or gaps.get("cancer_gap", 0) > 0:
        items.append(RecommendationItem(
            priority=priority,
            category="醫療保障",
            status="warn",
            gap_summary=f"年醫療費缺口 {gaps.get('medical_annual_gap', 0):,.0f} 元，癌症一次金缺口 {gaps.get('cancer_gap', 0):,.0f} 元",
            reason="健保給付持續縮減，自費項目增加。癌症為國人死因第一位，治療費用動輒百萬起，若無準備將大幅消耗既有資產或造成家庭負擔。",
            suggestion="建議以實支實付醫療險為主（核銷實際費用最有效），搭配癌症一次給付險覆蓋大額治療費。住院日額型為輔助，不應為主力。",
            timing="建議半年內完成，年齡越大保費越高"
        ))
        priority += 1

    # 層 5：壽險（有撫養對象才適用）
    if gaps.get("life_gap", 0) > 0 and client.has_dependents:
        items.append(RecommendationItem(
            priority=priority,
            category="壽險保障",
            status="warn",
            gap_summary=f"壽險缺口 {gaps['life_gap']:,.0f} 元",
            reason=f"您目前有撫養責任（{client.dependents_desc}），若主要收入者發生不幸，家庭財務將面臨嚴重衝擊。壽險缺口應優先覆蓋。",
            suggestion="建議以定期壽險補足缺口，同樣保額下保費約為終身壽險的 1/5，節省的保費可用於退休或子女教育準備。待房貸清償、子女成年後缺口自然縮小，可再行檢視。",
            timing="有撫養責任者建議優先處理"
        ))
        priority += 1

    # 層 6：子女教育（保障完整才出現）
    if gaps.get("education_monthly_gap", 0) > 0:
        items.append(RecommendationItem(
            priority=priority,
            category="子女教育",
            status="warn",
            gap_summary=f"每月教育金儲蓄缺口 {gaps['education_monthly_gap']:,.0f} 元",
            reason="教育金有明確時間壓力，距入學年數越短，每月需存越多。越早開始，投資複利效果越好。",
            suggestion="建議依距入學年數選擇儲蓄工具：5年以上可搭配股票型基金，3–5年改為平衡型，3年內以保守型為主。",
            timing=f"建議立即開始，距最近一位孩子入學約 {gaps.get('years_to_first_college', '?')} 年"
        ))
        priority += 1

    # 層 7：退休
    if gaps.get("retirement_monthly_gap", 0) > 0:
        items.append(RecommendationItem(
            priority=priority,
            category="退休規劃",
            status="warn" if gaps['years_to_retirement'] > 15 else "danger",
            gap_summary=f"每月退休缺口 {gaps['retirement_monthly_gap']:,.0f} 元，距退休 {gaps.get('years_to_retirement', '?')} 年",
            reason="退休規劃受惠於時間複利最大，越早開始所需月儲蓄越少。政府退休金（勞保＋勞退）通常僅能覆蓋基本生活，個人準備不可忽略。",
            suggestion="建議先確認勞保老年年金＋勞退新制的預估月領（已於退休規劃頁試算），再補足個人準備缺口。長期資金可考慮指數化投資策略。",
            timing="越早越好，時間是退休規劃最大的資產"
        ))

    return items
```

---

**後端 Endpoint（`backend/app/routers/planners.py`）**

```python
@router.get("/clients/{client_id}/report")
def generate_client_report(client_id: int, db: Session = Depends(get_db)):
    # 取得客戶資料、最新財務指標、所有缺口計算結果
    # 呼叫 report_generator.generate_recommendations()
    # 回傳結構化建議清單
    ...
```

---

**前端 — 新增 `ReportPage.tsx`（或在 `ClientManager` 內加 Tab）**

```
┌─ 客戶規劃摘要報告 ──────────────────────────────────┐
│  Alpha Huang  |  製作：Alpha Huang FA  |  2026-04-04 │
├─────────────────────────────────────────────────────┤
│  ▌ 客戶財務快照                                      │
│  淨資產 520萬  月收入 8萬  月支出 5萬  備用金 3.2個月 │
├─────────────────────────────────────────────────────┤
│  ▌ 七大項目健康狀況                                  │
│  1 緊急備用金  ████░░░░░░  3.2個月  🔴 不足          │
│  2 意外保障    ██████░░░░  60%      ⚠️ 部分          │
│  3 失能保障    ██░░░░░░░░  20%      🔴 嚴重不足      │
│  4 醫療保障    ████████░░  80%      ✅ 良好           │
│  5 壽險保障    █████░░░░░  50%      ⚠️ 部分          │
│  6 子女教育    ███░░░░░░░  30%      ⚠️ 不足          │
│  7 退休規劃    ████░░░░░░  40%      ⚠️ 不足          │
├─────────────────────────────────────────────────────┤
│  ▌ 優先行動建議                                      │
│                                                     │
│  1. 【立即】緊急備用金                               │
│     缺口：尚需 14萬                                  │
│     原因：備用金不足時，任何突發狀況都可能迫使賣出    │
│           投資資產，打亂整體規劃。                    │
│     建議：存入活存或貨幣基金，6-12個月完成。          │
│                                                     │
│  2. 【優先】失能保障嚴重不足                         │
│     缺口：每月 32,000 元                             │
│     原因：壯年失能機率高於死亡，失能同時中斷收入、    │
│           增加照護支出，影響最大。                    │
│     建議：失能扶助險補足至 70% 收入替代率。           │
│     時機：年齡增長保費遞增，建議 3 個月內規劃。       │
│                                                     │
│  ... （依序列出所有有缺口的項目）                    │
├─────────────────────────────────────────────────────┤
│  ▌ 理專補充意見  [FA 手動輸入欄]                    │
│  ┌─────────────────────────────────────────────┐   │
│  │                                             │   │
│  │  （在此輸入您的個人觀察與補充建議）          │   │
│  │                                             │   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│  下次建議複診：[6個月後 ▼]  [列印 / 儲存]           │
└─────────────────────────────────────────────────────┘
```

**驗收標準**
1. 建議順序固定：備用金 → 意外 → 失能 → 醫療 → 壽 → 教育 → 退休
2. 備用金不足時，建議文字含警示語，不建議「優先買保險」
3. 無撫養對象時，壽險建議不出現
4. 所有建議只說工具類型，不出現商品名稱
5. FA 補充意見欄可自由輸入，儲存至後端 client notes

---

### REPORT-01-FE — 客戶規劃報告前端頁面 ❌ 尚未實作（Gemini 請做這一段）

> **後端已完成，只缺前端頁面。** Gemini 請只做以下步驟，不要動後端。

**目前狀況（已完成的部分）**
- ✅ `backend/app/core/calculators/advisor_report.py` — `generate_report()` 已存在，回傳 `AdvisorReport`
- ✅ `backend/app/routers/reports.py` — `GET /reports/client/{client_id}` 端點已存在
- ✅ `frontend/src/api/calcApi.ts` — `getAdvisorReport(clientId: number)` 方法已存在
- ✅ `calcApi.ts` — `AdvisorReport` 與 `ReportSection` interface 已定義

**`AdvisorReport` 資料結構（前端已有，不需要改）**
```typescript
interface ReportSection {
  category: string;           // "financial" / "insurance" / "education" / "retirement"
  title: string;              // e.g. "第一層：緊急備用金水位"
  status: 'success' | 'warning' | 'danger';
  content: string;            // 一行數字說明
  suggestions: string[];      // 建議文字陣列
}

interface AdvisorReport {
  client_name: string;
  generated_at: string;       // ISO 日期字串
  overall_health_score: number; // 0-100
  summary: string;            // 總結文字
  sections: ReportSection[];  // 七層項目
}
```

---

**步驟一：新增 `frontend/src/pages/Tools/ReportPage.tsx`**

建立此檔案，完整實作以下畫面：

```tsx
import React, { useState, useEffect } from 'react';
import { calcApi, AdvisorReport } from '../../api/calcApi';
import { useClient } from '../../context/ClientContext';
import { FileText, CheckCircle2, AlertTriangle, XCircle, RefreshCw } from 'lucide-react';
import { toast } from 'react-hot-toast';

// 狀態圖示對應
const StatusIcon = ({ status }: { status: string }) => {
  if (status === 'success') return <CheckCircle2 size={16} className="text-emerald-500" />;
  if (status === 'danger')  return <XCircle size={16} className="text-red-500" />;
  return <AlertTriangle size={16} className="text-amber-500" />;
};

// 狀態顏色對應（用於進度條）
const statusColor = (status: string) => {
  if (status === 'success') return 'bg-emerald-500';
  if (status === 'danger')  return 'bg-red-500';
  return 'bg-amber-400';
};

const ReportPage: React.FC = () => {
  const { clientId, clientName } = useClient();
  const [report, setReport] = useState<AdvisorReport | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [faNote, setFaNote] = useState('');
  const [isSaving, setIsSaving] = useState(false);

  // 載入報告
  const fetchReport = async () => {
    if (!clientId) {
      toast.error('請先在客戶管理中心選擇客戶');
      return;
    }
    setIsLoading(true);
    try {
      const res = await calcApi.getAdvisorReport(clientId);
      setReport(res.data);
      // 載入客戶現有備注（如果有）
      const clientRes = await calcApi.getClient(clientId);
      setFaNote(clientRes.data.notes || '');
    } catch (e) {
      toast.error('無法產生報告，請確認客戶已填寫財務基本資料');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (clientId) fetchReport();
  }, [clientId]);

  // 儲存 FA 備注
  const saveNote = async () => {
    if (!clientId) return;
    setIsSaving(true);
    try {
      await calcApi.updateClient(clientId, { notes: faNote });
      toast.success('備注已儲存');
    } catch {
      toast.error('儲存失敗');
    } finally {
      setIsSaving(false);
    }
  };

  // 分數顏色
  const scoreColor = (score: number) => {
    if (score >= 85) return 'text-emerald-500';
    if (score >= 65) return 'text-amber-500';
    return 'text-red-500';
  };

  return (
    <div className="p-6 max-w-3xl mx-auto space-y-6">
      {/* 頁面標題 */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <FileText size={22} className="text-royal-500" />
          <div>
            <h1 className="text-lg font-bold text-surface-900">客戶規劃摘要報告</h1>
            <p className="text-xs text-surface-400">七層優先邏輯 · 理專建議總覽</p>
          </div>
        </div>
        <button
          onClick={fetchReport}
          disabled={isLoading}
          className="flex items-center gap-2 px-4 py-2 text-sm bg-royal-600 text-white rounded-lg hover:bg-royal-700 disabled:opacity-50"
        >
          <RefreshCw size={14} className={isLoading ? 'animate-spin' : ''} />
          {isLoading ? '產生中...' : '重新產生'}
        </button>
      </div>

      {/* 無客戶提示 */}
      {!clientId && (
        <div className="p-8 text-center text-surface-400 border border-dashed border-surface-200 rounded-xl">
          請先在「客戶管理中心」選擇一位客戶，再產生規劃報告。
        </div>
      )}

      {/* 報告內容 */}
      {report && (
        <>
          {/* 客戶資訊 + 總分 */}
          <div className="p-5 bg-surface-50 border border-surface-200 rounded-xl flex items-center justify-between">
            <div>
              <p className="text-xs text-surface-400 uppercase tracking-widest">客戶</p>
              <p className="text-xl font-bold text-surface-900">{report.client_name}</p>
              <p className="text-xs text-surface-400 mt-1">報告產生：{new Date(report.generated_at).toLocaleDateString('zh-TW')}</p>
            </div>
            <div className="text-center">
              <p className="text-xs text-surface-400 uppercase tracking-widest mb-1">財務健康分數</p>
              <p className={`text-5xl font-black ${scoreColor(report.overall_health_score)}`}>
                {report.overall_health_score}
              </p>
              <p className="text-xs text-surface-400">/ 100</p>
            </div>
          </div>

          {/* 總結 */}
          <div className="p-4 bg-royal-50 border border-royal-100 rounded-xl">
            <p className="text-sm text-royal-800">{report.summary}</p>
          </div>

          {/* 七層健康狀況 */}
          <div className="border border-surface-200 rounded-xl overflow-hidden">
            <div className="px-4 py-3 bg-surface-50 border-b border-surface-200">
              <h2 className="text-xs font-bold text-surface-500 uppercase tracking-widest">七大項目健康狀況</h2>
            </div>
            <div className="divide-y divide-surface-100">
              {report.sections.map((section, i) => (
                <div key={i} className="px-4 py-3 flex items-start gap-3">
                  <StatusIcon status={section.status} />
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-semibold text-surface-800">{section.title}</p>
                    <p className="text-xs text-surface-500 mt-0.5">{section.content}</p>
                  </div>
                  <span className={`text-xs px-2 py-0.5 rounded-full font-bold ${
                    section.status === 'success' ? 'bg-emerald-100 text-emerald-700' :
                    section.status === 'danger'  ? 'bg-red-100 text-red-700' :
                    'bg-amber-100 text-amber-700'
                  }`}>
                    {section.status === 'success' ? '良好' : section.status === 'danger' ? '需立即處理' : '待改善'}
                  </span>
                </div>
              ))}
            </div>
          </div>

          {/* 優先行動建議（只顯示 warning/danger） */}
          {report.sections.filter(s => s.status !== 'success').length > 0 && (
            <div className="border border-surface-200 rounded-xl overflow-hidden">
              <div className="px-4 py-3 bg-surface-50 border-b border-surface-200">
                <h2 className="text-xs font-bold text-surface-500 uppercase tracking-widest">優先行動建議</h2>
              </div>
              <div className="divide-y divide-surface-100">
                {report.sections
                  .filter(s => s.status !== 'success')
                  .map((section, i) => (
                    <div key={i} className="p-4 space-y-2">
                      <div className="flex items-center gap-2">
                        <StatusIcon status={section.status} />
                        <p className="text-sm font-bold text-surface-800">{section.title}</p>
                      </div>
                      <p className="text-xs text-surface-500 pl-6">{section.content}</p>
                      <ul className="pl-6 space-y-1">
                        {section.suggestions.map((s, j) => (
                          <li key={j} className="text-xs text-surface-600 flex gap-2">
                            <span className="text-royal-400 shrink-0">›</span>
                            <span>{s}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
              </div>
            </div>
          )}

          {/* FA 補充意見 */}
          <div className="border border-surface-200 rounded-xl overflow-hidden">
            <div className="px-4 py-3 bg-surface-50 border-b border-surface-200 flex items-center justify-between">
              <h2 className="text-xs font-bold text-surface-500 uppercase tracking-widest">理專補充意見</h2>
              <button
                onClick={saveNote}
                disabled={isSaving}
                className="text-xs px-3 py-1 bg-royal-600 text-white rounded-md hover:bg-royal-700 disabled:opacity-50"
              >
                {isSaving ? '儲存中...' : '儲存備注'}
              </button>
            </div>
            <div className="p-4">
              <textarea
                value={faNote}
                onChange={e => setFaNote(e.target.value)}
                placeholder="在此輸入您的個人觀察與補充建議（自動儲存至客戶備注欄位）..."
                className="w-full h-32 text-sm text-surface-700 bg-white border border-surface-200 rounded-lg p-3 resize-none focus:outline-none focus:border-royal-400"
              />
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default ReportPage;
```

---

**步驟二：修改 `frontend/src/App.tsx`**

1. 在 import 區段加入（約第 9 行，其他 import 下方）：
```tsx
import ReportPage from './pages/Tools/ReportPage'
```

2. 修改 `currentTab` 型別定義（約第 20 行），加入 `'report'`：
```tsx
const [currentTab, setCurrentTab] = useState<'clients' | 'financials' | 'insurance' | 'retirement' | 'education' | 'tvm' | 'asset-projection' | 'tax' | 'report'>('clients');
```

3. 在 `menuItems` 陣列（約第 26 行）加入新項目（放在 `asset-projection` 之後，`tax` 之前）：
```tsx
{ id: 'report', label: '客戶規劃報告', icon: FileText, desc: '七層優先邏輯 · 理專建議' },
```
注意：`FileText` 已從 lucide-react import，如果沒有請加入。

4. 在 `{currentTab === 'tax' && <TaxCalculator />}` 這行之後加入：
```tsx
{currentTab === 'report' && <ReportPage />}
```

5. 手機版底部導覽 `menuItems`（約第 181 行）也加入 `report`：
```tsx
{ id: 'report', label: '報告', icon: FileText },
```

---

**步驟三：確認 `backend/app/schemas.py` 有 `generated_at` 欄位**

打開 `backend/app/schemas.py`，找到 `AdvisorReport` class，確認它有 `generated_at` 欄位：
```python
class AdvisorReport(BaseModel):
    client_name: str
    generated_at: str = ""   # ← 確認有這行，沒有就加上
    overall_health_score: int
    summary: str
    sections: List[ReportSection]
```

打開 `backend/app/core/calculators/advisor_report.py`，在 `return AdvisorReport(...)` 裡確認有傳入 `generated_at`：
```python
return AdvisorReport(
    client_name=client_name,
    generated_at=datetime.now().isoformat(),   # ← 確認有這行，沒有就加上
    overall_health_score=avg_score,
    summary=summary,
    sections=sections
)
```

---

**驗收標準**
1. 側邊欄出現「客戶規劃報告」項目，可點擊進入
2. 選取有財務資料的客戶後，點「重新產生」，顯示七層健康狀況卡片
3. 有缺口的項目（warning/danger）在「優先行動建議」區塊顯示建議文字
4. FA 補充意見欄可輸入，點「儲存備注」後 toast 顯示成功
5. 無客戶選取時顯示提示文字，不崩潰

---

### REPORT-02 — 報告七層改為結構化數字顯示（目前/應有/缺口） 🔴 HIGH（Gemini 請做這一段）

> **現況問題**：報告每層只顯示「良好」或「待改善」標籤，沒有具體數字。
> 應改為每層顯示「目前 / 應有 / 缺口」三欄數字，無資料時顯示 `-`。

---

#### 步驟一：`backend/app/schemas.py` — 擴充 `ReportSection`

找到 `class ReportSection(BaseModel):`，在 `suggestions` 欄位**下方**加入四個可選欄位：

```python
class ReportSection(BaseModel):
    category: str
    title: str
    status: str
    content: str
    suggestions: List[str]
    # 新增以下四個欄位（可為 None 代表無資料，顯示 "-"）
    current_value:  Optional[float] = None   # 目前金額/數量
    required_value: Optional[float] = None   # 應有金額/數量
    gap_value:      Optional[float] = None   # 缺口（正數=不足，0=達標）
    unit:           str = "元"               # 單位，例如 "元" / "個月" / "元/月"
```

---

#### 步驟二：`backend/app/core/calculators/advisor_report.py` — 補上數字

**修改 `generate_report` 函式簽名**，新增兩個參數（在 `accident` 後面）：

```python
def generate_report(
    client_name: str,
    metrics: FinancialMetrics,
    retirement: Optional[RetirementAnalysis] = None,
    insurance: Optional[InsuranceGapAnalysis] = None,
    education_list: List[EducationAnalysis] = [],
    disability: Optional[Dict] = None,
    medical: Optional[Dict] = None,
    accident: Optional[Dict] = None,
    liquid_assets: float = 0,       # ← 新增
    monthly_expenses: float = 0,    # ← 新增
    current_retirement_savings: float = 0,  # ← 新增
) -> AdvisorReport:
```

**修改第一層（緊急備用金）的 `sections.append`**，加入數字欄位：

```python
required_emergency = monthly_expenses * 6
sections.append(ReportSection(
    category="financial",
    title="第一層：緊急備用金水位",
    status=emergency_status,
    content=f"目前流動性比率為 {metrics.liquidity_ratio:.1f}。理想值應大於 1.5 (即 6 個月支出)。",
    suggestions=emergency_suggestions or ["儲備水位安全，足以應對突發性的現金流中斷。"],
    current_value=round(liquid_assets, 0),
    required_value=round(required_emergency, 0),
    gap_value=round(max(0, required_emergency - liquid_assets), 0),
    unit="元",
))
```

**修改第五層（壽險）的 `sections.append`**（有 insurance 資料時）：

```python
sections.append(ReportSection(
    category="insurance",
    title="第五層：家庭責任與壽險保障",
    status=ins_status,
    content=f"目前家庭總責任額度 {insurance.total_needs:,.0f}，尚有 {insurance.gap:,.0f} 的壽險缺口。",
    suggestions=[...],   # 保持原本不動
    current_value=round(insurance.total_resources, 0),
    required_value=round(insurance.total_needs, 0),
    gap_value=round(max(0, insurance.gap), 0),
    unit="元",
))
```

**修改第六層（子女教育）的 `sections.append`**（有 education_list 時）：

```python
total_monthly_edu = sum(e.monthly_savings_needed for e in education_list)
total_current_edu = sum(getattr(e, 'current_savings', 0) for e in education_list)
sections.append(ReportSection(
    category="education",
    title="第六層：子女教育基金累積",
    status=edu_status,
    content=f"共計 {len(education_list)} 位子女規劃。每月需存入 {total_monthly_edu:,.0f}。",
    suggestions=[...],   # 保持原本不動
    current_value=round(total_current_edu, 0),
    required_value=None,   # 教育總目標金額複雜，此處不顯示
    gap_value=round(total_monthly_edu, 0),
    unit="元/月",
))
```

**修改第七層（退休）的 `sections.append`**（有 retirement 資料時）：

```python
sections.append(ReportSection(
    category="retirement",
    title="第七層：終身退休金與富足計畫",
    status=ret_status,
    content=f"退休金總需求 {retirement.required_fund_at_retirement:,.0f}。預估所得替代率為 {retirement.replacement_rate:.1f}%。",
    suggestions=[...],   # 保持原本不動
    current_value=round(current_retirement_savings, 0),
    required_value=round(retirement.required_fund_at_retirement, 0),
    gap_value=round(max(0, retirement.gap_total), 0),
    unit="元",
))
```

> 第二、三、四層（意外/醫療/失能）無資料時 current/required/gap 維持 None（前端顯示 `-`）

---

#### 步驟三：`backend/app/routers/reports.py` — 傳入新參數

在呼叫 `advisor_report.generate_report(...)` 之前，計算 `liquid_assets` 和 `monthly_expenses`：

```python
# 計算流動資產與月支出（用於報告第一層數字顯示）
assets_data    = financial_data.get("assets", {})
expenses_data  = financial_data.get("expenses", {})
income_data    = financial_data.get("income", {})

liquid_assets = (
    assets_data.get("cash_savings", 0) +
    assets_data.get("stocks", 0) * 0.8 +
    assets_data.get("mutual_funds", 0) * 0.9 +
    assets_data.get("bonds", 0) * 0.95
)
monthly_expenses = sum([
    expenses_data.get("housing", 0),
    expenses_data.get("food", 0),
    expenses_data.get("transportation", 0),
    expenses_data.get("entertainment", 0),
    expenses_data.get("insurance", 0),
    expenses_data.get("education", 0),
    expenses_data.get("healthcare", 0),
    expenses_data.get("other_expenses", 0),
])

# 退休現有準備金（從 retirement_plan 輸入參數取得）
current_retirement_savings = retirement_plan.get("current_savings", 0) if retirement_plan else 0
```

然後在 `return advisor_report.generate_report(...)` 加入這三個新參數：

```python
return advisor_report.generate_report(
    client_name=client.name,
    metrics=metrics,
    retirement=ret_analysis,
    insurance=ins_analysis,
    education_list=edu_analyses,
    liquid_assets=liquid_assets,
    monthly_expenses=monthly_expenses,
    current_retirement_savings=current_retirement_savings,
)
```

---

#### 步驟四：`frontend/src/pages/Tools/ReportPage.tsx` — 顯示三欄數字

在 `AdvisorReport` 和 `ReportSection` 的 interface（在 calcApi.ts）新增欄位：

打開 `frontend/src/api/calcApi.ts`，找到 `interface ReportSection`，加入：

```typescript
interface ReportSection {
  category: string;
  title: string;
  status: 'success' | 'warning' | 'danger';
  content: string;
  suggestions: string[];
  current_value?: number | null;   // ← 新增
  required_value?: number | null;  // ← 新增
  gap_value?: number | null;       // ← 新增
  unit?: string;                   // ← 新增
}
```

打開 `frontend/src/pages/Tools/ReportPage.tsx`，找到「七大項目健康狀況」的每一列顯示，**把現有的每行 `<div>` 改為以下結構**：

```tsx
{report.sections.map((section, i) => (
  <div key={i} className="px-4 py-3">
    {/* 第一行：標題 + 狀態標籤 */}
    <div className="flex items-center justify-between mb-2">
      <div className="flex items-center gap-2">
        <StatusIcon status={section.status} />
        <p className="text-sm font-semibold text-surface-800">{section.title}</p>
      </div>
      <span className={`text-xs px-2 py-0.5 rounded-full font-bold ${
        section.status === 'success' ? 'bg-emerald-100 text-emerald-700' :
        section.status === 'danger'  ? 'bg-red-100 text-red-700' :
        'bg-amber-100 text-amber-700'
      }`}>
        {section.status === 'success' ? '良好' : section.status === 'danger' ? '需立即處理' : '待改善'}
      </span>
    </div>

    {/* 第二行：目前 / 應有 / 缺口 三欄 */}
    <div className="grid grid-cols-3 gap-2 mt-1 mb-2 pl-6">
      {/* 目前 */}
      <div className="text-center p-2 bg-surface-50 rounded-lg">
        <p className="text-[10px] text-surface-400 uppercase tracking-widest mb-0.5">目前</p>
        <p className="text-sm font-bold text-surface-700">
          {section.current_value != null
            ? `${section.current_value.toLocaleString('zh-TW')} ${section.unit ?? '元'}`
            : '—'}
        </p>
      </div>
      {/* 應有 */}
      <div className="text-center p-2 bg-surface-50 rounded-lg">
        <p className="text-[10px] text-surface-400 uppercase tracking-widest mb-0.5">應有</p>
        <p className="text-sm font-bold text-surface-700">
          {section.required_value != null
            ? `${section.required_value.toLocaleString('zh-TW')} ${section.unit ?? '元'}`
            : '—'}
        </p>
      </div>
      {/* 缺口 */}
      <div className={`text-center p-2 rounded-lg ${
        section.gap_value != null && section.gap_value > 0
          ? 'bg-red-50'
          : 'bg-emerald-50'
      }`}>
        <p className="text-[10px] text-surface-400 uppercase tracking-widest mb-0.5">缺口</p>
        <p className={`text-sm font-bold ${
          section.gap_value != null && section.gap_value > 0
            ? 'text-red-600'
            : 'text-emerald-600'
        }`}>
          {section.gap_value != null
            ? (section.gap_value > 0
                ? `${section.gap_value.toLocaleString('zh-TW')} ${section.unit ?? '元'}`
                : '已達標')
            : '—'}
        </p>
      </div>
    </div>

    {/* 第三行：說明文字（content） */}
    <p className="text-xs text-surface-400 pl-6">{section.content}</p>
  </div>
))}
```

在每個 `<div key={i}>` 之間加分隔線（在 map 的外層 div 加 `divide-y divide-surface-100`）。

---

#### REPORT-02 注意事項

1. 步驟順序：先改後端（步驟一→二→三），再改前端（步驟四）
2. 第二/三/四層（意外/醫療/失能）沒有資料時，current/required/gap 都是 None，前端顯示 `—`
3. 第六層教育的「目前」顯示現有存款、「缺口」顯示每月需存金額（unit = "元/月"）
4. 不要刪掉 `content` 欄位，繼續顯示在第三行作為補充說明

---

### SAVE-01 — 退休規劃與保險規劃儲存至客戶檔案 🔴 HIGH（Gemini 請做這一段）

> **問題**：RetirementPlanner 和 InsurancePlanner 計算後結果只顯示在畫面，不存入 DB。
> 報告頁讀取 `client.retirement_plan` 和 `client.insurance_plan` 時是空的，第五層和第七層永遠顯示「尚未規劃」。

---

#### SAVE-01-A：`frontend/src/pages/Tools/RetirementPlanner.tsx`

**現有狀況（不要動這些）**
- `const { selectedClient } = useClient();` 已存在（第 19 行）
- `const [goal, setGoal] = useState<RetirementGoal>(...)` 已存在（第 20 行）
- `calcApi` 已 import

**需要做的事（三步）**

步驟一：在 import 區段確認有 `Save` icon，沒有就加入：
```tsx
import { ..., Save } from 'lucide-react';
```

步驟二：在 `handleCalculate` 函式定義的**上方**新增 `handleSave` 函式：
```tsx
const handleSave = async () => {
  if (!selectedClient) {
    toast.error('請先選擇客戶');
    return;
  }
  try {
    await calcApi.updateClient(selectedClient.id, { retirement_plan: goal });
    toast.success('退休規劃已儲存至客戶檔案');
  } catch {
    toast.error('儲存失敗');
  }
};
```

步驟三：在計算按鈕（`handleCalculate` 的 button）旁邊加儲存按鈕。找到類似以下的計算按鈕：
```tsx
<button onClick={handleCalculate} ...>
  開始試算
</button>
```
在它**後面**加：
```tsx
<button
  onClick={handleSave}
  disabled={!selectedClient}
  className="flex items-center gap-2 px-4 py-2 text-sm border border-surface-300 text-surface-600 rounded-lg hover:bg-surface-50 disabled:opacity-40"
>
  <Save size={14} />
  儲存至客戶檔案
</button>
```

**驗收標準**：按「儲存至客戶檔案」後 toast 顯示成功，再到「客戶規劃報告」重新產生，第七層退休規劃顯示實際計算數字而非「尚未規劃」。

---

#### SAVE-01-B：`frontend/src/pages/Tools/InsurancePlanner.tsx`

**現有狀況（不要動這些）**
- `const { selectedClient } = useClient();` 已存在（第 15 行）
- `const [lifeData, setLifeData] = useState<InsuranceNeeds>(...)` 已存在（第 20 行）
- `calcApi` 已 import

**需要做的事（三步）**

步驟一：確認有 `Save` icon，沒有就加：
```tsx
import { ..., Save } from 'lucide-react';
```

步驟二：新增 `handleSave` 函式（放在 handleCalculate 上方）：
```tsx
const handleSave = async () => {
  if (!selectedClient) {
    toast.error('請先選擇客戶');
    return;
  }
  try {
    await calcApi.updateClient(selectedClient.id, { insurance_plan: lifeData });
    toast.success('保險規劃已儲存至客戶檔案');
  } catch {
    toast.error('儲存失敗');
  }
};
```

步驟三：在壽險分析的計算按鈕旁加儲存按鈕（同 SAVE-01-A 步驟三的按鈕樣式）。

**驗收標準**：儲存後到「客戶規劃報告」重新產生，第五層壽險顯示實際缺口數字。

---

#### SAVE-01-C：同步儲存意外/醫療/失能三個保險資料（Gemini 請讀）

`InsurancePlanner.tsx` 的 `handleSave` 函式目前只存 `lifeData`（壽險）。
需要同時儲存另外三個保險類型的資料，讓報告第二/三/四層也能顯示真實數字。

**修改 `handleSave` 函式**，改成存入四種資料的組合物件：

```tsx
const handleSave = async () => {
  if (!selectedClient) { toast.error('請先選擇客戶'); return; }
  try {
    await calcApi.updateClient(selectedClient.id, {
      insurance_plan: {
        life:       lifeData,        // InsuranceNeeds
        disability: disabilityData,  // DisabilityGapRequest
        medical:    medicalData,     // MedicalGapRequest
        accident:   accidentData,    // AccidentGapRequest
      }
    });
    toast.success('保險規劃已儲存至客戶檔案');
  } catch { toast.error('儲存失敗'); }
};
```

---

#### 同步更新 `backend/app/routers/reports.py`

因為 `insurance_plan` 的結構改了（現在是 `{ life, disability, medical, accident }`），
需要更新 `get_client_advisor_report` 函式的解析邏輯。

找到現有的：
```python
insurance_plan = client.insurance_plan or {}
...
ins_analysis = None
if insurance_plan:
    try:
        ins_analysis = insurance_planner.calculate_insurance_gap(InsuranceNeeds(**insurance_plan))
    except:
        pass
```

改為：
```python
insurance_plan = client.insurance_plan or {}

# 壽險分析
ins_analysis = None
life_plan = insurance_plan.get("life", {}) if isinstance(insurance_plan, dict) and "life" in insurance_plan else insurance_plan
if life_plan:
    try:
        ins_analysis = insurance_planner.calculate_insurance_gap(InsuranceNeeds(**life_plan))
    except:
        pass

# 失能分析
disability_analysis = None
disability_plan = insurance_plan.get("disability", {}) if isinstance(insurance_plan, dict) else {}
if disability_plan:
    try:
        disability_analysis = insurance_planner.calculate_disability_gap(DisabilityGapRequest(**disability_plan))
    except:
        pass

# 醫療分析
medical_analysis = None
medical_plan = insurance_plan.get("medical", {}) if isinstance(insurance_plan, dict) else {}
if medical_plan:
    try:
        medical_analysis = insurance_planner.calculate_medical_gap(MedicalGapRequest(**medical_plan))
    except:
        pass

# 意外分析
accident_analysis = None
accident_plan = insurance_plan.get("accident", {}) if isinstance(insurance_plan, dict) else {}
if accident_plan:
    try:
        accident_analysis = insurance_planner.calculate_accident_gap(AccidentGapRequest(**accident_plan))
    except:
        pass
```

在 import 區段加入：
```python
from app.schemas import ..., DisabilityGapRequest, MedicalGapRequest, AccidentGapRequest
```

在 `return advisor_report.generate_report(...)` 加入新參數：
```python
return advisor_report.generate_report(
    client_name=client.name,
    metrics=metrics,
    retirement=ret_analysis,
    insurance=ins_analysis,
    education_list=edu_analyses,
    disability=disability_analysis,
    medical=medical_analysis,
    accident=accident_analysis,
    liquid_assets=liquid_assets,
    monthly_expenses=monthly_expenses,
    current_retirement_savings=current_retirement_savings,
)
```

---

#### 同步更新 `advisor_report.py` — 補上意外/醫療/失能的數字欄位

目前第二/三/四層的 `current_value/required_value/gap_value` 都是 `None`，有資料時補上：

**第二層（意外）有資料時**：
```python
current_value=round(accidentData.get('existing_accident_death', 0) + accidentData.get('existing_accident_disability', 0), 0),
required_value=round(accidentData.get('accident_death_needed', 0) + accidentData.get('accident_disability_needed', 0), 0),
gap_value=round(accident.get('death_gap', 0) + accident.get('disability_gap', 0), 0),
unit="元",
```
注意：`accidentData` 在這裡不可直接取用，改從 `accident` dict 計算，方法如下：
在 `generate_report` 函式簽名裡 `accident` 參數就是計算結果 dict，所以改為：
```python
# 意外險缺口 = 身故缺口 + 失能缺口
gap_value=round(accident.get('death_gap', 0) + accident.get('disability_gap', 0), 0),
current_value=None,   # 無法從結果反推現有保額，維持 —
required_value=None,
```

**第三層（醫療）有資料時**：
```python
current_value=None,
required_value=None,
gap_value=round(medical.get('annual_gap', 0), 0),
unit="元/年",
```

**第四層（失能）有資料時**：
```python
current_value=None,
required_value=None,
gap_value=round(disability.get('gap_monthly', 0), 0),
unit="元/月",
```

---

#### SAVE-01 注意事項（Gemini 請讀）

1. **只加儲存功能，不要動現有的計算邏輯**
2. `toast` 在這兩個檔案裡應該已有 import（`import { toast } from 'react-hot-toast'`），沒有就加上
3. 儲存的是**輸入參數**，不是計算結果，讓後端自己重算
4. `reports.py` 的解析邏輯需要向下相容：舊資料的 `insurance_plan` 可能是直接的 `InsuranceNeeds` 而不是 `{ life, disability, ... }`，已用 `"life" in insurance_plan` 判斷處理

---

### SAVE-02 — TVM / 資產增值 / 稅務 三頁加儲存功能 🟡 HIGH（Gemini 請做這一段）

> 這三個頁面目前沒有 `useClient`，也沒有存入 DB 的功能。
> 需要同時改後端 DB、後端 schema、前端 interface、三個前端頁面。

---

#### 步驟一：後端 `backend/app/models.py` — 新增三個 JSON 欄位

找到 `Client` class，在 `insurance_plan` 那行**下方**加入：

```python
# 儲存 TVM、資產增值、稅務試算參數
tvm_plan      = Column(JSON, nullable=True)
asset_plan    = Column(JSON, nullable=True)
tax_plan      = Column(JSON, nullable=True)
```

---

#### 步驟二：後端 `backend/app/schemas.py` — 更新 ClientUpdate 和 ClientResponse

找到 `class ClientUpdate(ClientBase):`，在 `insurance_plan` 後加入：
```python
tvm_plan:   Optional[Dict] = None
asset_plan: Optional[Dict] = None
tax_plan:   Optional[Dict] = None
```

找到 `class ClientResponse(ClientBase):`，在 `insurance_plan` 後加入：
```python
tvm_plan:   Optional[Dict] = None
asset_plan: Optional[Dict] = None
tax_plan:   Optional[Dict] = None
```

---

#### 步驟三：前端 `frontend/src/api/calcApi.ts` — 更新兩個 interface

找到 `export interface ClientUpdate`，在 `insurance_plan` 後加入：
```typescript
tvm_plan?: any;
asset_plan?: any;
tax_plan?: any;
```

找到 `export interface ClientResponse`，在 `insurance_plan` 後加入：
```typescript
tvm_plan?: any;
asset_plan?: any;
tax_plan?: any;
```

---

#### 步驟四：重建 SQLite 資料庫

> ⚠️ SQLite 不支援 ALTER TABLE ADD COLUMN 的自動遷移，需手動重建。
> **執行前請確認客戶資料可以重新輸入，或先備份 DB 檔案。**

在後端資料夾執行：
```bash
# 找到 DB 檔案（通常是 financekit.db 或 sqlite.db）
ls backend/*.db
# 刪除舊 DB
del backend\financekit.db   # Windows
# 重啟後端，SQLAlchemy 的 create_all() 會自動建立新 table
```

---

#### 步驟五：`frontend/src/pages/Tools/TvmCalculator.tsx`

**現有狀況**：`formData` 是 `TvmRequest` 型別，無 `useClient`

新增以下 import（在現有 import 下方）：
```tsx
import { useClient } from '../../context/ClientContext';
import { toast } from 'react-hot-toast';
import { Save } from 'lucide-react';
```

在 component 函式內（`useState` 宣告下方）加入：
```tsx
const { selectedClient } = useClient();

const handleSave = async () => {
  if (!selectedClient) { toast.error('請先選擇客戶'); return; }
  try {
    await calcApi.updateClient(selectedClient.id, { tvm_plan: formData });
    toast.success('TVM 試算已儲存至客戶檔案');
  } catch { toast.error('儲存失敗'); }
};
```

找到計算按鈕（`isLoading ? '計算中...' : '開始計算'` 或類似文字），在它**下方**加儲存按鈕：
```tsx
<button
  onClick={handleSave}
  disabled={!selectedClient}
  className="flex items-center gap-2 px-4 py-2 text-sm border border-surface-300 text-surface-600 rounded-lg hover:bg-surface-50 disabled:opacity-40"
>
  <Save size={14} />
  儲存至客戶檔案
</button>
```

---

#### 步驟六：`frontend/src/pages/Tools/AssetProjection.tsx`

**現有狀況**：`assets`（AssetItem[]）和 `years`（number）兩個 state，無 `useClient`

新增 import：
```tsx
import { useClient } from '../../context/ClientContext';
import { toast } from 'react-hot-toast';
import { Save } from 'lucide-react';
```

在 component 函式內（useState 下方）加入：
```tsx
const { selectedClient } = useClient();

const handleSave = async () => {
  if (!selectedClient) { toast.error('請先選擇客戶'); return; }
  try {
    await calcApi.updateClient(selectedClient.id, { asset_plan: { assets, years } });
    toast.success('資產規劃已儲存至客戶檔案');
  } catch { toast.error('儲存失敗'); }
};
```

找到計算按鈕，在它下方加儲存按鈕（同上方樣式，文字「儲存至客戶檔案」）。

---

#### 步驟七：`frontend/src/pages/Tools/TaxCalculator.tsx`

**現有狀況**：`generalData`（TaxReportRequest）是「綜所稅」的表單 state，無 `useClient`

新增 import：
```tsx
import { useClient } from '../../context/ClientContext';
import { Save } from 'lucide-react';
```
（`toast` 應該已 import，如果沒有就加 `import { toast } from 'react-hot-toast';`）

在 component 函式內（useState 下方）加入：
```tsx
const { selectedClient } = useClient();

const handleSave = async () => {
  if (!selectedClient) { toast.error('請先選擇客戶'); return; }
  try {
    await calcApi.updateClient(selectedClient.id, { tax_plan: generalData });
    toast.success('稅務試算已儲存至客戶檔案');
  } catch { toast.error('儲存失敗'); }
};
```

找到綜所稅計算按鈕，在它下方加儲存按鈕（同上方樣式）。

---

#### SAVE-02 注意事項（Gemini 請讀）

1. **步驟一到四必須先做完，步驟五到七才能正常存取新欄位**
2. 刪除 DB 前確認使用者了解資料會清空
3. 只加儲存，不動現有計算邏輯
4. 這三個工具的資料目前不影響七層報告（報告不讀 tvm/asset/tax_plan），純粹讓理專可以保留客戶的試算紀錄
5. `Save` icon 從 `lucide-react` 取得，和其他 icon 一起 import 即可

---

### DEPLOY-01 — JWT 登入驗證 🔴 CRITICAL（部署前必做）

**需要建立的檔案**：`backend/app/routers/auth.py`

```python
# POST /auth/login → 回傳 JWT token（8小時）
# POST /auth/refresh → 刷新 token
```

所有非公開 endpoint 加上 `Depends(get_current_user)` 依賴注入。

前端建立 `LoginPage.tsx`，`calcApi.ts` 加入 request interceptor 附加 `Authorization: Bearer <token>`。

---

### DEPLOY-02 — 資料庫換用 PostgreSQL 🔴 CRITICAL（部署前必做）

`backend/app/database.py` 改為：
```python
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./financekit.db")
```

`backend/requirements.txt` 加入 `psycopg2-binary>=2.9`。

建立 `backend/.env.example`：
```
DATABASE_URL=postgresql://user:password@localhost:5432/financekit
SECRET_KEY=your-jwt-secret-key-change-this
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-admin-password
```

---

### DEPLOY-03 — 前端 API URL 環境變數 🔴 CRITICAL（部署前必做）

`calcApi.ts` 的 baseURL 改為：
```ts
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080';
```

建立 `frontend/.env.example`：
```
VITE_API_BASE_URL=https://your-server-domain.com/api
```

---

### DEPLOY-04 — CORS 收緊 🟡 HIGH

```python
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3001").split(",")
```

---

### DEPLOY-05 — 部署設定檔 🟢 MEDIUM

建立：
- `deploy/nginx.conf`
- `deploy/docker-compose.yml`
- `deploy/README.md`

---

## 第七階段：進階功能

### FEAT-01 — 蒙地卡羅退休模擬 ⚪ LOW

### FEAT-02 — 多子女教育金合併試算 → 已升級至 CONTENT-08 🟡 HIGH

### FEAT-03 — 規劃報告 PDF 匯出 ⚪ LOW

---

## 技術架構備忘

### 目前技術棧

| 層 | 技術 | 版本 | Port |
|---|---|---|---|
| 前端框架 | React | 18.2.0 | — |
| 前端語言 | TypeScript | 5.2.2 | — |
| 前端建構 | Vite | 5.1.4 | 3001 |
| 前端樣式 | Tailwind CSS | 3.4.1 | — |
| 前端 HTTP | Axios | 1.6.7 | — |
| 前端圖表 | Recharts | 2.12.1 | — |
| 前端通知 | react-hot-toast | 2.6.0 | — |
| 後端框架 | FastAPI | 0.115.0+ | 8080 |
| 後端伺服器 | Uvicorn | 0.30.0+ | — |
| 後端 ORM | SQLAlchemy | 2.0.30+ | — |
| 後端驗證 | Pydantic | 2.1.0+ | — |
| 資料庫（現） | SQLite | — | — |
| 資料庫（目標） | PostgreSQL | — | 5432 |

### 關鍵檔案對應表

| 功能 | 前端檔案 | 後端路由 | 計算邏輯 |
|---|---|---|---|
| 財務分析 | `src/pages/Client/FinancialDashboard.tsx` | `routers/financials.py` | `core/calculators/financial_core.py` |
| 退休規劃 | `src/pages/Tools/RetirementPlanner.tsx` | `routers/planners.py` | `core/calculators/retirement_planner.py` |
| 教育規劃 | `src/pages/Tools/EducationPlanner.tsx` | `routers/planners.py` | `core/calculators/education_planner.py` |
| 保險分析 | `src/pages/Tools/InsurancePlanner.tsx` | `routers/planners.py` | `core/calculators/insurance_planner.py` |
| 稅務計算 | `src/pages/Tools/TaxCalculator.tsx` | `routers/tax.py` ✅ | `core/calculators/tax_optimizer.py` |
| TVM 計算 | `src/pages/Tools/TvmCalculator.tsx` | `routers/tools.py` | `core/calculators/tvm.py` |
| 客戶管理 | `src/pages/Tools/ClientManager.tsx` | `routers/clients.py` | — |
| API 客戶端 | `src/api/calcApi.ts` | — | — |
| 格式工具 | `src/utils/format.ts` | — | — |
| 全域狀態 | `src/context/ClientContext.tsx` | — | — |

### 本輪修正優先順序（給 Gemini 的執行順序）

> v6.0 更新：新增 CONTENT-10/11/12，新增 FEAT-04、REPORT-01，完整重排優先序

#### 🔴 第零批：緊急修正（前端完全無法啟動）

```
0. BUG-10  FinancialDashboard.tsx 語法錯誤 → 白畫面，所有功能失效（已修正）
```

#### 🔴 第零點五批：計算邏輯錯誤（已由 Claude 修正後端，前端 UI 說明需補）

```
BUG-11  勞退新制「未來薪資 off-by-one」→ 已修正後端 retirement_planner.py
BUG-12  勞退試算輔助 UI 缺少說明 → 需 Gemini 補文字（見下方說明）
```

#### 🔴 第一批：立即修正（計算結果正確性）

```
1. BUG-08  TvmCalculator rate ÷ 100 → 利率 4% 被算成 400%，結果爆炸（已修正，確認）
2. BUG-09  insurance_planner.py 加入 existing_accident_insurance → 缺口計算偏大（已修正，確認）
3. NEW-07  vite.config.ts 移除 strictPort → 重複啟動直接報錯（已修正，確認）
```

#### 🟡 第二批：體驗與穩定性

```
4. NEW-08  App.tsx useState(true) → 手機版開啟立刻出現黑色遮罩
5. NEW-05  FinancialDashboard 輸入合併邏輯 → bonds/retirement_accounts 永遠是 0
6. NEW-06  ResultCard status 命名 → TaxCalculator 顯示顏色錯誤
7. NEW-09  Footer 舊色系 class
8. BUG-05  刪除 src/app/ 死碼
```

#### 🟡 第三批：內容補強（核心計算功能）

```
9.  BUG-12        勞退試算 UI 說明文字（現在月薪定義、合計年數小計）
10. EDU-SAVE-01   子女教育規劃存入後端 DB（新 table + 3 個 endpoint + 前端載入/儲存）
11. ASSET-01      資產增值規劃新頁面（多資產類型 + 終值試算 + 折線圖）
12. CONTENT-09    保險四大缺口後端計算（壽/失能/醫療/意外各自計算函式）
13. CONTENT-11    教育圖表 X 軸改西元年度（多子女合併時間軸）
```

#### 🔴 第三點五批：所有工具頁面儲存至客戶檔案（必須先做，報告才有內容）

```
SAVE-01-A  RetirementPlanner.tsx → 存 goal 到 client.retirement_plan
SAVE-01-B  InsurancePlanner.tsx  → 存 lifeData 到 client.insurance_plan
SAVE-02    TvmCalculator / AssetProjection / TaxCalculator 三頁 + 後端 DB 新增欄位
           → 請直接看 SAVE-01 和 SAVE-02 段落，有完整程式碼
```

#### 🟡 第四批：新功能（資產追蹤與報告）

```
14. FEAT-04       客戶資產增減趨勢圖（新 DB table + 折線/長條複合圖）
15. REPORT-01-FE  客戶規劃報告前端頁面（後端已完成，只需做 ReportPage.tsx + App.tsx 路由）
                  → 請直接看 REPORT-01-FE 段落，有完整程式碼
```

#### 🟢 第五批：設計精緻化（有餘力再做）

```
16. DESIGN-03  KPI 卡片左側色條
17. UI-04      全站 text-[8px]/text-[9px] 字體調大
18. RWD-03     工具頁面圖表手機高度
19. DESIGN-04  卡片圓角統一
```

---

## 設計規範參考

### 整體風格定位

```
目標感覺：Bloomberg Terminal 的資料密度 + Stripe Dashboard 的精緻感 + Linear 的導航清晰度
避免：遊戲化、過度使用彩色背景卡片、圓角過大
```

### 顏色使用原則

| 情境 | 顏色 class |
|------|------|
| 側邊欄背景 | `bg-navy-950` |
| 主要頁面背景 | `bg-surface-50` |
| 卡片背景 | `bg-white` |
| 主要文字 | `text-surface-900` |
| 次要文字 | `text-surface-500` |
| 輔助文字 / label | `text-surface-400` |
| 主要按鈕 | `bg-royal-600 hover:bg-royal-700` |
| 正向指標 | `text-success-600`, `bg-success-50` |
| 警示指標 | `text-warn-600`, `bg-warn-50` |
| 負向指標 | `text-danger-600`, `bg-danger-50` |
| 中性資訊 | `text-royal-600`, `bg-royal-50` |

### 字體層級

| 用途 | 大小 | 字重 |
|------|------|------|
| 頁面主標題 | `text-2xl` / `text-3xl` | `font-black` |
| 卡片標題 | `text-base` | `font-bold` |
| KPI 數值 | `text-2xl` | `font-black` |
| 表單 label | `text-xs` | `font-semibold` |
| 輔助說明 | `text-xs` | `font-medium` |
| 圖例 / Badge 文字 | `text-[10px]` | `font-bold` |

### 圓角規範

| 元素 | 圓角 |
|------|------|
| 主要內容卡片 | `rounded-2xl` |
| 大型展示卡片 | `rounded-3xl` |
| 輸入框 | `rounded-xl` |
| 按鈕 | `rounded-xl` |
| Badge / Tag | `rounded-full` 或 `rounded-md` |
| 禁止使用 | `rounded-[32px]`、`rounded-[40px]` |

---

*文件由 Claude Code 規劃，最後更新：2026-04-06*

---

## GitHub 上架步驟（Gemini 請執行）

> README.md 已由 Claude 寫好，Gemini 只需要建立 GitHub repo 並推送。

### 步驟一：確認 .gitignore 正常

在專案根目錄確認 `.gitignore` 包含以下內容（已存在，確認即可）：
```
*.db
*.sqlite
venv/
node_modules/
.env
```

### 步驟二：在 GitHub 建立新 repo

請使用 GitHub CLI（gh）或手動在 github.com 建立：
```bash
# 需先安裝並登入 gh CLI
gh auth login

# 建立 public repo（名稱可自訂）
gh repo create financekit3 --public --description "台灣理專專業規劃系統 | Financial Planning Platform for Taiwan Advisors"
```

若不用 gh CLI，請到 https://github.com/new 手動建立，不要勾選「Initialize with README」（我們自己有）。

### 步驟三：推送程式碼

在 `C:\Users\alpha\financekit2.0` 根目錄執行：
```bash
# 確認目前 git 狀態
git status

# 加入所有檔案（.gitignore 會自動排除 DB 和 venv）
git add .

# 確認沒有 *.db 被加入
git status | grep ".db"
# 若有輸出代表 DB 未被排除，停止並回報

# 建立 commit
git commit -m "feat: FinanceKit 3.0 Institutional - Taiwan FA Planning System"

# 設定 remote 並推送（把 your-username 換成實際 GitHub 帳號）
git remote add origin https://github.com/your-username/financekit3.git
git branch -M main
git push -u origin main
```

### 步驟四：確認上傳結果

推送完成後，開啟 GitHub repo 頁面確認：
1. `README.md` 正確顯示（有表格、有 badge）
2. `backend/financekit.db` **不存在**於 repo（最重要）
3. `backend/venv/` **不存在**於 repo
4. `frontend/node_modules/` **不存在**於 repo

### 注意事項

- `IMPROVEMENT_PLAN.md` 會上傳，這沒問題（是開發規劃文件）
- 客戶的所有資料都在 `financekit.db`，已被 `.gitignore` 排除，不會上傳
- 若之前不小心 commit 過 `.db` 檔案，需要用 `git rm --cached backend/financekit.db` 移除再 commit
