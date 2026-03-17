# pages/16_退休金規劃_V2.py - 使用統一數據管理器版本
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, date

# 導入數據管理器
try:
    from financekit_data_manager_v2 import get_data_manager, show_data_status, check_data_completeness
except ImportError:
    st.error("無法載入數據管理器，請確保 financekit_data_manager_v2.py 文件存在")
    st.stop()

# 設定頁面
st.set_page_config(
    page_title="退休規劃 - 個人理財規劃系統",
    page_icon="🧓",
    layout="wide"
)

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
retirement_planning = dm.get_section("retirement_planning") or {}

# 計算年收入
annual_salary = income_data.get("annual_salary", 0)
bonus_annual = income_data.get("bonus_annual", 0)
investment_income_annual = income_data.get("investment_income", 0) * 12
other_income_annual = income_data.get("other_income", 0) * 12
total_annual_income = annual_salary + bonus_annual + investment_income_annual + other_income_annual

# 主標題
st.title("🧓 退休規劃與缺口分析工具")
st.markdown("根據您的財務狀況，分析退休金準備情況與缺口")
st.markdown("---")

# 顯示用戶基本資訊摘要
with st.expander("📊 您的基本狀況摘要（來自基本資料）"):
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("目前年齡", f"{basic_info.get('age', 'N/A')}歲")
    
    with col2:
        retirement_age = goals.get("retirement_age", 65)
        st.metric("預計退休年齡", f"{retirement_age}歲")
    
    with col3:
        st.metric("年收入", f"NT$ {total_annual_income:,.0f}")
    
    with col4:
        monthly_salary = income_data.get("monthly_salary", 0)
        st.metric("月薪", f"NT$ {monthly_salary:,.0f}")

# 主要內容區域
col1, col2 = st.columns([1, 1])

with col1:
    st.header("📋 退休規劃基本資料")
    
    with st.form("retirement_basic_form"):
        # 基本資料
        st.subheader("👤 個人基本資料")
        col_a, col_b = st.columns(2)
        
        with col_a:
            age = st.number_input(
                "目前年齡",
                min_value=18,
                max_value=100,
                value=basic_info.get("age", 30)
            )
            
            retire_age = st.number_input(
                "預計退休年齡",
                min_value=50,
                max_value=100,
                value=retirement_planning.get("retire_age", goals.get("retirement_age", 65))
            )
        
        with col_b:
            salary_now = st.number_input(
                "目前月薪（元）",
                min_value=0,
                value=retirement_planning.get("salary_now", monthly_salary),
                step=1000
            )
            
            salary_growth = st.number_input(
                "薪資年成長率（%）",
                min_value=0.0,
                max_value=10.0,
                value=retirement_planning.get("salary_growth", 2.0),
                step=0.1
            ) / 100
        
        survival_years = st.number_input(
            "退休後預計存活年數",
            min_value=1,
            max_value=50,
            value=retirement_planning.get("survival_years", 20)
        )
        
        years_to_retire = max(retire_age - age, 0)
        survival_months = survival_years * 12
        
        # 勞保資料
        st.subheader("🏛️ 勞保資料")
        col_c, col_d = st.columns(2)
        
        with col_c:
            insured_salary_now = st.number_input(
                "目前投保薪資（元）",
                min_value=0,
                max_value=45800,
                value=retirement_planning.get("insured_salary_now", min(salary_now, 45800))
            )
        
        with col_d:
            labor_years = st.number_input(
                "勞保年資（年）",
                min_value=0,
                max_value=50,
                value=retirement_planning.get("labor_years", min(age - 25, 30) if age > 25 else 0)
            )
        
        # 勞退資料
        st.subheader("🏦 勞退資料")
        col_e, col_f = st.columns(2)
        
        with col_e:
            old_years = st.number_input(
                "勞退舊制年資（年）",
                min_value=0,
                value=retirement_planning.get("old_years", 0)
            )
            
            company_rate = st.number_input(
                "新制公司提撥比例（%）",
                min_value=0.0,
                max_value=15.0,
                value=retirement_planning.get("company_rate", 6.0)
            ) / 100
        
        with col_f:
            self_rate = st.number_input(
                "新制自提比例（%）",
                min_value=0.0,
                max_value=6.0,
                value=retirement_planning.get("self_rate", 0.0)
            ) / 100
            
            retire_rate = st.number_input(
                "勞退年報酬率（%）",
                min_value=0.0,
                max_value=10.0,
                value=retirement_planning.get("retire_rate", 3.0)
            ) / 100
        
        # 自主投資
        st.subheader("📈 自主投資")
        col_g, col_h = st.columns(2)
        
        with col_g:
            dca_amount = st.number_input(
                "每月定期定額金額（元）",
                min_value=0,
                value=retirement_planning.get("dca_amount", 5000),
                step=1000
            )
            
            lump_sum = st.number_input(
                "單筆投入金額（元）",
                min_value=0,
                value=retirement_planning.get("lump_sum", 0),
                step=10000
            )
        
        with col_h:
            invest_rate = st.number_input(
                "年化報酬率（%）",
                min_value=0.0,
                max_value=15.0,
                value=retirement_planning.get("invest_rate", 5.0),
                step=0.1
            ) / 100
        
        # 提交按鈕
        if st.form_submit_button("💾 儲存退休規劃設定", use_container_width=True, type="primary"):
            # 儲存退休規劃資料
            retirement_data = {
                "retire_age": retire_age,
                "salary_now": salary_now,
                "salary_growth": salary_growth * 100,
                "survival_years": survival_years,
                "insured_salary_now": insured_salary_now,
                "labor_years": labor_years,
                "old_years": old_years,
                "company_rate": company_rate * 100,
                "self_rate": self_rate * 100,
                "retire_rate": retire_rate * 100,
                "dca_amount": dca_amount,
                "lump_sum": lump_sum,
                "invest_rate": invest_rate * 100
            }
            
            dm.update_section("retirement_planning", retirement_data)
            st.success("✅ 退休規劃設定已儲存！")

with col2:
    st.header("📊 退休金試算結果")
    
    # 獲取最新設定
    current_data = dm.get_section("retirement_planning") or {}
    
    if current_data:
        # 使用儲存的資料進行計算
        age = basic_info.get("age", 30)
        retire_age = current_data.get("retire_age", 65)
        salary_now = current_data.get("salary_now", monthly_salary)
        salary_growth = current_data.get("salary_growth", 2.0) / 100
        survival_years = current_data.get("survival_years", 20)
        insured_salary_now = current_data.get("insured_salary_now", salary_now)
        labor_years = current_data.get("labor_years", 30)
        old_years = current_data.get("old_years", 0)
        company_rate = current_data.get("company_rate", 6.0) / 100
        self_rate = current_data.get("self_rate", 0.0) / 100
        retire_rate = current_data.get("retire_rate", 3.0) / 100
        dca_amount = current_data.get("dca_amount", 5000)
        lump_sum = current_data.get("lump_sum", 0)
        invest_rate = current_data.get("invest_rate", 5.0) / 100
        
        years_to_retire = max(retire_age - age, 0)
        survival_months = survival_years * 12
        
        # 計算各項退休金
        
        # 1. 勞保老年給付計算
        if years_to_retire > 0:
            retire_salary_est = insured_salary_now * ((1 + salary_growth) ** years_to_retire)
        else:
            retire_salary_est = insured_salary_now
        
        base1 = retire_salary_est * labor_years * 0.00775 + 3000
        base2 = retire_salary_est * labor_years * 0.0155
        extension_bonus = 0.04 if retire_age > 65 else 0
        adjusted1 = base1 * (1 + extension_bonus)
        adjusted2 = base2 * (1 + extension_bonus)
        labor_monthly = max(adjusted1, adjusted2)
        
        # 2. 勞退舊制計算
        if old_years > 0:
            if years_to_retire > 0:
                retire_salary = salary_now * ((1 + salary_growth) ** years_to_retire)
                monthly_rate = salary_growth / 12
                factors = [(1 + monthly_rate) ** (-i) for i in range(6)]
                avg_factor = sum(factors) / 6
                avg_salary = retire_salary * avg_factor
            else:
                avg_salary = salary_now
            
            base_months = min(old_years, 15) * 2
            extra_months = max(old_years - 15, 0)
            total_months = min(base_months + extra_months, 55)
            old_total = avg_salary * total_months
            old_monthly = old_total / survival_months if survival_months > 0 else 0
        else:
            old_monthly = 0
        
        # 3. 勞退新制計算
        new_total = 0
        if years_to_retire > 0:
            for y in range(years_to_retire):
                s = salary_now * ((1 + salary_growth) ** y)
                yearly = s * (company_rate + self_rate) * 12
                new_total = (new_total + yearly) * (1 + retire_rate)
        
        new_monthly = new_total / survival_months if survival_months > 0 else 0
        
        # 4. 自主投資計算
        def calculate_dca_total(monthly, rate, years):
            if rate <= 0 or years <= 0 or monthly <= 0:
                return monthly * 12 * years
            r = rate / 12
            n = years * 12
            if r == 0:
                return monthly * n
            return monthly * (((1 + r) ** n - 1) / r)
        
        def calculate_lump_sum_total(amount, rate, years):
            if rate <= 0 or years <= 0:
                return amount
            return amount * ((1 + rate) ** years)
        
        dca_total = calculate_dca_total(dca_amount, invest_rate, years_to_retire)
        lump_total = calculate_lump_sum_total(lump_sum, invest_rate, years_to_retire)
        invest_total = dca_total + lump_total
        invest_monthly = invest_total / survival_months if survival_months > 0 else 0
        
        # 顯示結果
        st.subheader("💰 月領退休金試算")
        
        results_data = {
            "項目": [
                "勞保老年給付",
                "勞退舊制（換算月領）",
                "勞退新制",
                "自主投資",
                "每月退休金總額"
            ],
            "金額（元）": [
                f"{labor_monthly:,.0f}",
                f"{old_monthly:,.0f}",
                f"{new_monthly:,.0f}",
                f"{invest_monthly:,.0f}",
                f"{labor_monthly + old_monthly + new_monthly + invest_monthly:,.0f}"
            ]
        }
        
        results_df = pd.DataFrame(results_data)
        st.dataframe(results_df, use_container_width=True, hide_index=True)
        
        total_monthly_income = labor_monthly + old_monthly + new_monthly + invest_monthly
        
        # 退休金來源比例圓餅圖
        if total_monthly_income > 0:
            st.subheader("📊 退休金來源比例")
            
            income_sources = {
                "勞保": labor_monthly,
                "勞退舊制": old_monthly,
                "勞退新制": new_monthly,
                "自主投資": invest_monthly
            }
            
            filtered_sources = {k: v for k, v in income_sources.items() if v > 0}
            
            if filtered_sources:
                fig_pie = go.Figure(data=[go.Pie(
                    labels=list(filtered_sources.keys()),
                    values=list(filtered_sources.values()),
                    hole=0.3,
                    textinfo='label+percent',
                    marker=dict(colors=["#EF553B", "#636EFA", "#00CC96", "#AB63FA"])
                )])
                fig_pie.update_layout(
                    title="每月退休金來源比例",
                    height=400
                )
                st.plotly_chart(fig_pie, use_container_width=True)
    
    else:
        st.info("請先在左側填寫退休規劃資料")

# 退休支出規劃
st.markdown("---")
st.header("🧾 退休支出規劃")

col_exp1, col_exp2 = st.columns([2, 1])

with col_exp1:
    st.subheader("每月退休支出預估")
    
    # 預設支出項目
    default_expense = retirement_planning.get("expenses", {
        "食": 8000,
        "衣": 1000,
        "住": 10000,
        "行": 2000,
        "醫療": 3000,
        "長照": 2000,
        "娛樂": 3000,
        "旅遊": 2000,
        "其他": 1000
    })
    
    expense_df = pd.DataFrame({
        "支出項目": list(default_expense.keys()),
        "每月金額（元）": list(default_expense.values())
    })
    
    edited_df = st.data_editor(
        expense_df,
        num_rows="fixed",
        use_container_width=True,
        hide_index=True,
        key="expense_editor"
    )
    
    if st.button("💾 儲存支出規劃", use_container_width=True):
        # 將支出資料轉換為字典格式儲存
        expense_dict = dict(zip(edited_df["支出項目"], edited_df["每月金額（元）"]))
        current_retirement_data = dm.get_section("retirement_planning") or {}
        current_retirement_data["expenses"] = expense_dict
        dm.update_section("retirement_planning", current_retirement_data)
        st.success("✅ 支出規劃已儲存！")

with col_exp2:
    expense_total = edited_df["每月金額（元）"].sum()
    st.metric("每月退休支出總額", f"NT$ {expense_total:,.0f}")
    
    # 缺口分析
    current_data = dm.get_section("retirement_planning") or {}
    if current_data and expense_total > 0:
        # 重新計算總收入（使用最新資料）
        total_monthly_income = (
            labor_monthly + old_monthly + new_monthly + invest_monthly
            if 'labor_monthly' in locals() else 0
        )
        
        gap = expense_total - total_monthly_income
        
        st.metric("每月缺口", f"NT$ {gap:,.0f}")
        
        if gap > 0:
            st.warning(f"⚠️ 退休金不足")
            st.caption(f"建議增加投資或延後退休")
        else:
            st.success("✅ 退休金充足")

# 支出結構雷達圖
if len(edited_df) > 0:
    st.subheader("📈 每月支出結構雷達圖")
    
    try:
        expense_labels = edited_df["支出項目"].tolist()
        expense_values = edited_df["每月金額（元）"].tolist()
        
        if any(v > 0 for v in expense_values):
            # 封閉雷達圖線條
            expense_labels_radar = expense_labels + [expense_labels[0]]
            expense_values_radar = expense_values + [expense_values[0]]

            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=expense_values_radar,
                theta=expense_labels_radar,
                mode='lines+markers',
                name='支出結構',
                line=dict(color='orange', width=3),
                marker=dict(color='orange', size=8),
                fill='toself'
            ))
            
            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True, 
                        tickfont=dict(size=10),
                        range=[0, max(expense_values) * 1.1] if max(expense_values) > 0 else [0, 1000]
                    )
                ),
                showlegend=False,
                height=500,
                title="每月支出結構雷達圖"
            )
            st.plotly_chart(fig_radar, use_container_width=True)
    
    except Exception as e:
        st.info("請設定有效的支出項目以顯示雷達圖")

# 智能建議
st.markdown("---")
st.header("🧠 智能建議")

current_data = dm.get_section("retirement_planning") or {}
if current_data and 'gap' in locals():
    if gap > 0:
        st.warning(f"⚠️ 退休金可能不足，每月缺口約 NT$ {gap:,.0f}")
        
        # 提供具體建議
        suggestions = []
        
        # 建議增加自主投資
        if dca_amount < 10000:
            needed_extra = gap * survival_months / years_to_retire / 12 if years_to_retire > 0 else gap
            suggestions.append(f"• 建議增加每月投資至少 NT$ {needed_extra:,.0f}")
        
        # 建議延後退休
        if retire_age < 70:
            suggestions.append(f"• 考慮延後退休至 {retire_age + 2} 歲，可延長提撥期間")
        
        # 建議提高報酬率
        if invest_rate < 0.06:
            suggestions.append("• 考慮調整投資組合以提高預期報酬率")
        
        # 建議檢視支出
        high_expense_items = edited_df[edited_df["每月金額（元）"] > expense_total * 0.15]
        if len(high_expense_items) > 0:
            items = ", ".join(high_expense_items["支出項目"].tolist())
            suggestions.append(f"• 檢視高額支出項目：{items}")
        
        for suggestion in suggestions:
            st.info(suggestion)
    
    else:
        st.success("✅ 退休金充足，可支應預估支出")
        surplus = abs(gap)
        st.info(f"預計每月結餘 NT$ {surplus:,.0f}，建議定期檢視規劃以維持財務穩定")

# 使用說明
st.markdown("---")
st.info("""
💡 **使用說明**：
- 本工具提供退休金粗估，實際金額可能因政策變動、投資風險等因素而有差異
- 建議定期檢視並調整退休規劃
- 勞保老年給付計算僅供參考，實際給付以勞保局核定為準
- 投資報酬率僅為假設，實際投資有風險，請謹慎評估
""")

# 底部導航
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("返回投資規劃", use_container_width=True):
        try:
            st.switch_page("pages/15_投資規劃.py")
        except:
            st.info("投資規劃頁面尚未建立")

with col2:
    if st.button("返回首頁", use_container_width=True):
        st.switch_page("main.py")

with col3:
    if st.button("前往子女教育規劃", use_container_width=True):
        try:
            st.switch_page("pages/17_子女教育_V2.py")
        except:
            st.info("子女教育規劃頁面尚未建立")