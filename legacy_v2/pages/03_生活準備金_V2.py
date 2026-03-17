# pages/03_生活準備金_V2.py - 使用統一數據管理器版本（已修正）
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, date

# 導入數據管理器
try:
    from financekit_data_manager_v2 import get_data_manager, show_data_status, check_data_completeness
except ImportError:
    st.error("無法載入數據管理器，請確保 financekit_data_manager_v2.py 文件存在")
    st.stop()

# 設定頁面
st.set_page_config(
    page_title="生活準備金分析 - 個人理財規劃系統",
    page_icon="🧾",
    layout="wide"
)

def calculate_numeric_sum(data_dict):
    """計算字典中數值欄位的總和，排除非數字欄位"""
    if not data_dict:
        return 0
    
    total = 0
    for key, value in data_dict.items():
        # 排除非數字欄位
        if key not in ["updated_date"] and isinstance(value, (int, float)):
            total += value
    return total

# 初始化數據管理器
dm = get_data_manager()

# 檢查基本資料是否完整
if not check_data_completeness(dm):
    st.error("⚠️ 請先完成基本資料設定")
    st.info("📝 請先到主頁面完成個人基本資料、收支狀況等必要資訊的填寫")
    
    if st.button("前往主頁面設定基本資料", use_container_width=True):
        st.switch_page("main.py")
    st.stop()

# 獲取用戶數據
basic_info = dm.get_section("basic_info")
income_data = dm.get_section("income")
expenses_data = dm.get_section("expenses")
assets_data = dm.get_section("assets")
goals = dm.get_section("goals")
emergency_fund = dm.get_section("emergency_fund") or {}

# 計算月支出總額（使用安全函數）
monthly_expenses = calculate_numeric_sum(expenses_data)

# 主標題
st.title("🧾 生活準備金分析")
st.markdown("根據您的支出狀況，分析緊急備用金準備情況")
st.markdown("---")

# 計算月收入（使用安全方式）
monthly_income = 0
if income_data:
    income_items = ["monthly_salary", "spouse_income", "investment_income", "rental_income", "other_income"]
    for item in income_items:
        value = income_data.get(item, 0)
        if isinstance(value, (int, float)):
            monthly_income += value

# 顯示用戶基本資訊摘要
with st.expander("📊 您的財務狀況摘要（來自基本資料）"):
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("月收入", f"NT$ {monthly_income:,.0f}")
    
    with col2:
        st.metric("月支出", f"NT$ {monthly_expenses:,.0f}")
    
    with col3:
        monthly_surplus = monthly_income - monthly_expenses
        st.metric("月結餘", f"NT$ {monthly_surplus:,.0f}")
    
    with col4:
        cash_assets = assets_data.get("cash_savings", 0) if assets_data else 0
        st.metric("現金存款", f"NT$ {cash_assets:,.0f}")

# 主要內容區域
col1, col2 = st.columns([1, 1])

with col1:
    st.header("📌 準備金目標設定")
    
    with st.form("emergency_fund_form"):
        # 月支出設定
        st.subheader("💰 基本支出分析")
        
        # 使用系統計算的月支出作為預設值
        monthly_expense = st.number_input(
            "每月基本支出（元）",
            min_value=0,
            value=emergency_fund.get("monthly_expense", monthly_expenses),
            step=1000,
            help="系統已自動計算您的月支出，您可以調整為緊急狀況下的最低支出"
        )
        
        # 預備月數設定
        st.subheader("📅 預備月數選擇")
        
        # 根據工作性質給建議
        occupation = basic_info.get("occupation", "")
        if "公務員" in occupation or "教師" in occupation:
            default_months = 3
            suggestion = "工作穩定，建議3-4個月"
        elif "自由業" in occupation or "創業" in occupation:
            default_months = 8
            suggestion = "收入不穩定，建議6-12個月"
        else:
            default_months = 6
            suggestion = "一般上班族建議6個月"
        
        reserve_months = st.slider(
            f"預備月數（{suggestion}）",
            min_value=1,
            max_value=12,
            value=emergency_fund.get("reserve_months", default_months),
            help="建議根據工作穩定性、家庭狀況決定"
        )
        
        # 目標金額計算
        target_amount = monthly_expense * reserve_months
        
        st.metric(
            label="🎯 建議準備金額",
            value=f"NT$ {target_amount:,.0f}",
            help=f"每月 {monthly_expense:,.0f} × {reserve_months} 個月"
        )
        
        # 實際資產配置
        st.subheader("💼 可用資產設定")
        
        col_a, col_b = st.columns(2)
        
        with col_a:
            cash = st.number_input(
                "現金存款",
                min_value=0,
                value=emergency_fund.get("cash", assets_data.get("cash_savings", 0) if assets_data else 0),
                step=10000,
                help="銀行存款、定存等高流動性資產"
            )
            
            stocks = st.number_input(
                "股票市值",
                min_value=0,
                value=emergency_fund.get("stocks", assets_data.get("stocks", 0) if assets_data else 0),
                step=10000,
                help="可快速變現的股票投資"
            )
        
        with col_b:
            funds = st.number_input(
                "基金市值",
                min_value=0,
                value=emergency_fund.get("funds", assets_data.get("mutual_funds", 0) if assets_data else 0),
                step=10000,
                help="貨幣基金、債券基金等相對穩定投資"
            )
            
            other_liquid = st.number_input(
                "其他流動資產",
                min_value=0,
                value=emergency_fund.get("other_liquid", 0),
                step=10000,
                help="其他可在緊急時變現的資產"
            )
        
        # 提交按鈕
        if st.form_submit_button("💾 儲存準備金設定", use_container_width=True, type="primary"):
            # 儲存緊急備用金設定
            emergency_data = {
                "monthly_expense": monthly_expense,
                "reserve_months": reserve_months,
                "target_amount": target_amount,
                "cash": cash,
                "stocks": stocks,
                "funds": funds,
                "other_liquid": other_liquid,
                "actual_total": cash + stocks + funds + other_liquid,
                "gap": target_amount - (cash + stocks + funds + other_liquid),
                "updated_date": datetime.now().isoformat()
            }
            
            dm.update_section("emergency_fund", emergency_data)
            st.success("✅ 生活準備金設定已儲存！")

with col2:
    st.header("📊 準備金分析結果")
    
    # 獲取最新設定
    current_data = dm.get_section("emergency_fund") or {}
    
    if current_data:
        target_amount = current_data.get("target_amount", 0)
        actual_total = current_data.get("actual_total", 0)
        gap = current_data.get("gap", 0)
        cash = current_data.get("cash", 0)
        stocks = current_data.get("stocks", 0)
        funds = current_data.get("funds", 0)
        other_liquid = current_data.get("other_liquid", 0)
        monthly_expense = current_data.get("monthly_expense", monthly_expenses)
        reserve_months = current_data.get("reserve_months", 6)
        
        # 準備金狀況指標
        st.subheader("💰 準備金狀況")
        
        col_stat1, col_stat2 = st.columns(2)
        
        with col_stat1:
            st.metric("目標金額", f"NT$ {target_amount:,.0f}")
            st.metric("實際準備", f"NT$ {actual_total:,.0f}")
        
        with col_stat2:
            if gap > 0:
                st.metric("缺口金額", f"NT$ {gap:,.0f}", delta=f"-{gap:,.0f}")
            else:
                st.metric("缺口金額", "已達標", delta="0")
            
            # 準備率計算
            preparation_rate = min(actual_total / target_amount * 100, 100) if target_amount > 0 else 0
            st.metric("準備率", f"{preparation_rate:.1f}%")
        
        # 進度條
        progress_value = min(actual_total / target_amount, 1.0) if target_amount > 0 else 0
        st.progress(progress_value)
        
        if preparation_rate >= 100:
            st.success("🎉 恭喜！緊急備用金準備充足")
        elif preparation_rate >= 75:
            st.info("👍 準備金接近目標，再加把勁")
        elif preparation_rate >= 50:
            st.warning("⚠️ 準備金達到一半，需持續累積")
        else:
            st.error("🚨 準備金嚴重不足，請優先補強")
        
        # 資產組成分析
        st.subheader("📈 資產組成分析")
        
        if actual_total > 0:
            # 圓餅圖顯示資產配置
            asset_labels = []
            asset_values = []
            
            if cash > 0:
                asset_labels.append("現金存款")
                asset_values.append(cash)
            if stocks > 0:
                asset_labels.append("股票")
                asset_values.append(stocks)
            if funds > 0:
                asset_labels.append("基金")
                asset_values.append(funds)
            if other_liquid > 0:
                asset_labels.append("其他資產")
                asset_values.append(other_liquid)
            
            if asset_values:
                fig = go.Figure(data=[go.Pie(
                    labels=asset_labels,
                    values=asset_values,
                    hole=0.4,
                    textinfo='label+percent',
                    marker=dict(colors=["#00CC96", "#EF553B", "#636EFA", "#AB63FA"])
                )])
                fig.update_layout(
                    title="緊急備用金資產組成",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # 流動性分析
            st.subheader("💧 流動性診斷")
            
            cash_ratio = cash / actual_total if actual_total > 0 else 0
            
            if cash_ratio >= 0.6:
                st.success("✅ 現金比例充足，能應付緊急支出")
            elif cash_ratio >= 0.4:
                st.info("⚠️ 現金比例適中，建議維持或略增")
            else:
                st.warning("🚨 現金比例偏低，緊急時可能面臨變現壓力")
            
            # 各資產流動性評估
            liquidity_analysis = [
                ("現金存款", cash, "極高", "green"),
                ("基金", funds, "高", "blue"),
                ("股票", stocks, "中", "orange"),
                ("其他資產", other_liquid, "不確定", "gray")
            ]
            
            for asset_name, amount, liquidity, color in liquidity_analysis:
                if amount > 0:
                    percentage = amount / actual_total * 100
                    st.write(f"• **{asset_name}**: NT$ {amount:,.0f} ({percentage:.1f}%) - 流動性: {liquidity}")
        
        else:
            st.info("請設定資產配置以進行分析")
    
    else:
        st.info("請先在左側設定準備金目標和資產配置")

# 智能建議與行動方案
st.markdown("---")
st.header("🧠 智能建議與行動方案")

current_data = dm.get_section("emergency_fund") or {}
if current_data:
    gap = current_data.get("gap", 0)
    monthly_expense = current_data.get("monthly_expense", monthly_expenses)
    target_amount = current_data.get("target_amount", 0)
    actual_total = current_data.get("actual_total", 0)
    cash = current_data.get("cash", 0)
    
    # 月收入資訊
    monthly_surplus = monthly_income - monthly_expenses
    
    col_suggest1, col_suggest2 = st.columns(2)
    
    with col_suggest1:
        st.subheader("💡 儲蓄建議")
        
        if gap > 0:
            # 計算達成目標所需時間
            if monthly_surplus > 0:
                months_needed = gap / monthly_surplus
                st.info(f"**達成目標時間**: {months_needed:.1f} 個月")
                st.write(f"以目前月結餘 NT$ {monthly_surplus:,.0f} 計算")
                
                # 提供加速方案
                if months_needed > 12:
                    suggested_monthly = gap / 12
                    additional_needed = suggested_monthly - monthly_surplus
                    st.warning(f"建議每月儲蓄 NT$ {suggested_monthly:,.0f}")
                    if additional_needed > 0:
                        st.write(f"需額外增加 NT$ {additional_needed:,.0f}/月")
            else:
                st.error("目前無結餘，建議先檢視收支狀況")
        else:
            st.success("目標已達成，建議定期檢視調整")
    
    with col_suggest2:
        st.subheader("🎯 優化建議")
        
        suggestions = []
        
        # 現金比例建議
        cash_ratio = cash / actual_total if actual_total > 0 else 0
        if cash_ratio < 0.4:
            suggestions.append("• 提高現金比例至40%以上")
        elif cash_ratio > 0.8:
            suggestions.append("• 考慮部分資金投入穩健投資")
        
        # 家庭狀況建議
        if basic_info.get("children", 0) > 0:
            suggestions.append("• 有子女家庭建議準備8-12個月支出")
        
        if basic_info.get("dependents", 0) > basic_info.get("children", 0):
            suggestions.append("• 有扶養長輩建議增加醫療緊急準備")
        
        # 工作狀況建議
        occupation = basic_info.get("occupation", "")
        if "自由" in occupation or "創業" in occupation:
            suggestions.append("• 收入不穩定者建議準備更多月份")
        
        if suggestions:
            for suggestion in suggestions:
                st.info(suggestion)
        else:
            st.success("目前配置良好，持續維持即可")

# 準備金管理策略
with st.expander("💰 緊急備用金管理策略"):
    st.markdown("""
    **🎯 準備金管理原則：**
    - **專款專用**：緊急備用金不可挪作他用
    - **流動性優先**：選擇變現容易的投資工具
    - **保本為主**：避免高風險投資，以保本為原則
    - **定期檢視**：隨著收入支出變化調整目標金額
    
    **📊 資產配置建議：**
    - **現金存款 (50-70%)**：活存、定存，隨時可用
    - **貨幣基金 (20-30%)**：流動性佳，收益略高於存款
    - **短期債券 (10-20%)**：相對穩定，可作為補充
    - **避免投資**：股票、高風險基金等波動大的工具
    
    **🚨 緊急用途界定：**
    - 失業或收入中斷
    - 重大疾病醫療支出
    - 家庭緊急事故
    - 重要設備維修
    - **非緊急用途**：旅遊、購物、投資機會等
    
    **💡 累積策略：**
    - 薪資轉帳後優先撥款
    - 年終獎金部分投入
    - 減少不必要支出
    - 利用零錢累積
    """)

# 緊急備用金檢核清單
st.markdown("---")
st.header("📋 緊急備用金檢核清單")

checklist_items = [
    "已設定明確的準備金目標金額",
    "目標金額涵蓋3-12個月基本支出",
    "資金存放在專門的緊急備用金帳戶",
    "現金比例佔總備用金的50%以上",
    "所有家庭成員都知道緊急備用金的存在",
    "建立了明確的使用緊急備用金標準",
    "定期檢視和調整準備金目標",
    "緊急備用金與其他投資分開管理"
]

completed_items = 0
for i, item in enumerate(checklist_items):
    checked = st.checkbox(item, key=f"checklist_{i}")
    if checked:
        completed_items += 1

completion_rate = completed_items / len(checklist_items) * 100
st.progress(completion_rate / 100)
st.write(f"完成度: {completion_rate:.1f}% ({completed_items}/{len(checklist_items)})")

if completion_rate >= 80:
    st.success("優秀！您的緊急備用金管理相當完善")
elif completion_rate >= 60:
    st.info("不錯！還有一些項目可以改善")
else:
    st.warning("需要加強緊急備用金的規劃與管理")

# 底部導航
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("返回資產負債", use_container_width=True):
        try:
            st.switch_page("pages/01_資產負債表_V2.py")
        except:
            st.info("資產負債表頁面尚未建立")

with col2:
    if st.button("返回首頁", use_container_width=True):
        st.switch_page("main.py")

with col3:
    if st.button("前往居住規劃", use_container_width=True):
        try:
            st.switch_page("pages/04_居住規劃_V2.py")
        except:
            st.info("居住規劃頁面尚未建立")