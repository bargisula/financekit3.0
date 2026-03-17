# pages/05_保險規劃_V2.py - 使用統一數據管理器版本（已修正）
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
    page_title="保險規劃 - 個人理財規劃系統",
    page_icon="🛡️",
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
liabilities_data = dm.get_section("liabilities")
insurance_planning = dm.get_section("insurance_planning") or {}

# 計算年收入（安全方式）
annual_salary = income_data.get("annual_salary", 0) if income_data else 0
bonus_annual = income_data.get("bonus_annual", 0) if income_data else 0
investment_income_annual = (income_data.get("investment_income", 0) * 12) if income_data else 0
spouse_income_annual = (income_data.get("spouse_income", 0) * 12) if income_data else 0
other_income_annual = (income_data.get("other_income", 0) * 12) if income_data else 0

# 確保所有值都是數字
annual_salary = annual_salary if isinstance(annual_salary, (int, float)) else 0
bonus_annual = bonus_annual if isinstance(bonus_annual, (int, float)) else 0
investment_income_annual = investment_income_annual if isinstance(investment_income_annual, (int, float)) else 0
spouse_income_annual = spouse_income_annual if isinstance(spouse_income_annual, (int, float)) else 0
other_income_annual = other_income_annual if isinstance(other_income_annual, (int, float)) else 0

total_annual_income = annual_salary + bonus_annual + investment_income_annual + spouse_income_annual + other_income_annual

# 主標題
st.title("🛡️ 保險缺口分析工具")
st.markdown("根據您的財務狀況，分析保險需求與缺口")
st.markdown("---")

# 顯示用戶基本資訊摘要
with st.expander("📊 您的基本狀況摘要（來自基本資料）"):
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("年齡", f"{basic_info.get('age', 'N/A')}歲")
    
    with col2:
        family_members = basic_info.get("family_members", 1)
        st.metric("家庭成員", f"{family_members}人")
    
    with col3:
        st.metric("年收入", f"NT$ {total_annual_income:,.0f}")
    
    with col4:
        # 使用安全函數計算總負債
        total_debt = calculate_numeric_sum(liabilities_data)
        st.metric("總負債", f"NT$ {total_debt:,.0f}")

# 清除功能
if st.button("🧹 清除所有保險設定"):
    dm.update_section("insurance_planning", {})
    st.success("已清除所有保險設定")
    st.rerun()

# 主要內容區域
col1, col2 = st.columns([1, 1])

with col1:
    st.header("📋 保險需求設定")
    
    # 基本資料確認
    st.subheader("👤 基本資料確認")
    col_a, col_b = st.columns(2)
    
    with col_a:
        annual_income = st.number_input(
            "年收入（元）",
            min_value=0,
            value=int(total_annual_income),
            step=10000,
            help="系統已自動填入您的年收入資料"
        )
        
        age = st.number_input(
            "年齡",
            min_value=18,
            max_value=100,
            value=basic_info.get("age", 35)
        )
    
    with col_b:
        # 家庭成員描述
        marital_status = basic_info.get("marital_status", "單身")
        children_count = basic_info.get("children", 0)
        dependents = basic_info.get("dependents", 0)
        
        family_desc = f"{marital_status}"
        if children_count > 0:
            family_desc += f"、{children_count}子女"
        if dependents > children_count:
            family_desc += f"、{dependents - children_count}其他扶養"
        
        family = st.text_input(
            "家庭成員描述",
            value=insurance_planning.get("family", family_desc),
            help="例如：已婚、2子女、扶養父母"
        )
    
    st.markdown("---")
    
    # 壽險需求分析
    st.subheader("💀 壽險需求分析")
    
    # 現有債務
    mortgage_debt = liabilities_data.get("mortgage", 0) if liabilities_data else 0
    other_debt = total_debt - mortgage_debt
    
    with st.form("life_insurance_form"):
        st.write("**債務清償需求**")
        col_debt1, col_debt2 = st.columns(2)
        
        with col_debt1:
            mortgage_to_clear = st.number_input(
                "房貸餘額",
                min_value=0,
                value=insurance_planning.get("mortgage_to_clear", mortgage_debt),
                step=10000,
                help="需要用保險金清償的房貸餘額"
            )
            
            other_debt_to_clear = st.number_input(
                "其他債務",
                min_value=0,
                value=insurance_planning.get("other_debt_to_clear", other_debt),
                step=10000,
                help="車貸、信貸等其他債務"
            )
        
        with col_debt2:
            funeral_expense = st.number_input(
                "喪葬費用",
                min_value=0,
                value=int(insurance_planning.get("funeral_expense", 500000)),
                step=50000,
                help="預估喪葬費用"
            )
            
            emergency_fund = st.number_input(
                "家庭緊急預備金",
                min_value=0,
                value=int(insurance_planning.get("emergency_fund", annual_income // 2)),
                step=50000,
                help="家庭緊急預備金需求"
            )
        
        st.write("**家庭生活費需求**")
        col_living1, col_living2 = st.columns(2)
        
        with col_living1:
            years_to_support = st.number_input(
                "需撫養年數",
                min_value=0,
                max_value=50,
                value=insurance_planning.get("years_to_support", 20),
                help="需要撫養家庭的年數"
            )
            
            annual_living_cost = st.number_input(
                "年度生活費",
                min_value=0,
                value=insurance_planning.get("annual_living_cost", calculate_numeric_sum(expenses_data) * 12),
                step=50000,
                help="家庭每年基本生活費用"
            )
        
        with col_living2:
            education_fund = st.number_input(
                "子女教育基金",
                min_value=0,
                value=insurance_planning.get("education_fund", children_count * 1000000),
                step=100000,
                help="子女教育所需資金"
            )
            
            spouse_retirement = st.number_input(
                "配偶退休準備",
                min_value=0,
                value=insurance_planning.get("spouse_retirement", 0),
                step=100000,
                help="配偶退休金準備"
            )
        
        # 現有保障扣除
        st.write("**現有保障扣除**")
        col_existing1, col_existing2 = st.columns(2)
        
        with col_existing1:
            existing_life_insurance = st.number_input(
                "現有壽險保額",
                min_value=0.0,
                value=float(insurance_planning.get("existing_life_insurance", 0)),
                step=100000.0,
                format="%.0f",
                help="已有的壽險保障金額"
            )
            
            group_insurance = st.number_input(
                "團體保險保額",
                min_value=0.0,
                value=float(insurance_planning.get("group_insurance", 0)),
                step=100000.0,
                format="%.0f",
                help="公司團體保險保額"
            )
        
        with col_existing2:
            savings_for_family = st.number_input(
                "可用於家庭的存款",
                min_value=0,
                value=insurance_planning.get("savings_for_family", calculate_numeric_sum(assets_data) * 0.7),
                step=100000,
                help="扣除個人需求後可供家庭使用的資產"
            )
        
        if st.form_submit_button("💾 計算壽險缺口", use_container_width=True, type="primary"):
            # 計算壽險需求
            debt_clearance = mortgage_to_clear + other_debt_to_clear
            immediate_needs = funeral_expense + emergency_fund
            long_term_needs = (annual_living_cost * years_to_support) + education_fund + spouse_retirement
            
            total_life_insurance_need = debt_clearance + immediate_needs + long_term_needs
            
            existing_coverage = existing_life_insurance + group_insurance + savings_for_family
            life_insurance_gap = max(0, total_life_insurance_need - existing_coverage)
            
            # 儲存壽險規劃資料
            life_insurance_data = {
                "annual_income": annual_income,
                "age": age,
                "family": family,
                "mortgage_to_clear": mortgage_to_clear,
                "other_debt_to_clear": other_debt_to_clear,
                "funeral_expense": funeral_expense,
                "emergency_fund": emergency_fund,
                "years_to_support": years_to_support,
                "annual_living_cost": annual_living_cost,
                "education_fund": education_fund,
                "spouse_retirement": spouse_retirement,
                "existing_life_insurance": existing_life_insurance,
                "group_insurance": group_insurance,
                "savings_for_family": savings_for_family,
                "total_need": total_life_insurance_need,
                "existing_coverage": existing_coverage,
                "gap": life_insurance_gap,
                "updated_date": datetime.now().isoformat()
            }
            
            dm.update_section("insurance_planning", life_insurance_data)
            st.success("✅ 壽險缺口分析已完成！")
            st.rerun()

with col2:
    st.header("📊 保險缺口分析結果")
    
    # 獲取最新的保險規劃資料
    current_insurance = dm.get_section("insurance_planning") or {}
    
    if current_insurance and "total_need" in current_insurance:
        total_need = current_insurance.get("total_need", 0)
        existing_coverage = current_insurance.get("existing_coverage", 0)
        gap = current_insurance.get("gap", 0)
        
        # 顯示分析結果
        st.subheader("💰 壽險需求分析")
        
        col_result1, col_result2 = st.columns(2)
        
        with col_result1:
            st.metric("總保險需求", f"NT$ {total_need:,.0f}")
            st.metric("現有保障", f"NT$ {existing_coverage:,.0f}")
        
        with col_result2:
            if gap > 0:
                st.metric("保險缺口", f"NT$ {gap:,.0f}", delta=f"-{gap:,.0f}")
                st.error("🚨 保險保障不足")
            else:
                st.metric("保險缺口", "保障充足", delta="0")
                st.success("✅ 保險保障充足")
        
        # 需求組成分析
        st.subheader("📈 保險需求組成")
        
        # 計算各項需求
        debt_clearance = current_insurance.get("mortgage_to_clear", 0) + current_insurance.get("other_debt_to_clear", 0)
        immediate_needs = current_insurance.get("funeral_expense", 0) + current_insurance.get("emergency_fund", 0)
        living_costs = current_insurance.get("annual_living_cost", 0) * current_insurance.get("years_to_support", 0)
        education_costs = current_insurance.get("education_fund", 0)
        retirement_prep = current_insurance.get("spouse_retirement", 0)
        
        # 圓餅圖顯示需求組成
        need_labels = []
        need_values = []
        
        if debt_clearance > 0:
            need_labels.append("債務清償")
            need_values.append(debt_clearance)
        if immediate_needs > 0:
            need_labels.append("緊急需求")
            need_values.append(immediate_needs)
        if living_costs > 0:
            need_labels.append("生活費用")
            need_values.append(living_costs)
        if education_costs > 0:
            need_labels.append("教育基金")
            need_values.append(education_costs)
        if retirement_prep > 0:
            need_labels.append("退休準備")
            need_values.append(retirement_prep)
        
        if need_values:
            fig_needs = go.Figure(data=[go.Pie(
                labels=need_labels,
                values=need_values,
                hole=0.3,
                textinfo='label+percent',
                marker=dict(colors=["#EF553B", "#FFA15A", "#00CC96", "#636EFA", "#AB63FA"])
            )])
            
            fig_needs.update_layout(
                title="壽險需求組成",
                height=400
            )
            st.plotly_chart(fig_needs, use_container_width=True)
        
        # 保障缺口視覺化
        st.subheader("📊 保障缺口視覺化")
        
        # 長條圖顯示需求 vs 現有保障
        fig_gap = go.Figure()
        
        fig_gap.add_trace(go.Bar(
            name='保險需求',
            x=['保障分析'],
            y=[total_need],
            marker_color='red',
            text=[f'NT$ {total_need:,.0f}'],
            textposition='inside'
        ))
        
        fig_gap.add_trace(go.Bar(
            name='現有保障',
            x=['保障分析'],
            y=[existing_coverage],
            marker_color='green',
            text=[f'NT$ {existing_coverage:,.0f}'],
            textposition='inside'
        ))
        
        fig_gap.update_layout(
            title='保險需求 vs 現有保障',
            yaxis_title='金額（元）',
            barmode='group',
            height=400
        )
        
        st.plotly_chart(fig_gap, use_container_width=True)
        
        # 詳細建議
        st.subheader("💡 專業建議")
        
        if gap > 0:
            # 計算建議保費
            age = current_insurance.get("age", 35)
            
            # 簡單的保費估算（實際應該根據保險公司費率表）
            if age < 30:
                annual_premium_rate = 0.002  # 0.2%
            elif age < 40:
                annual_premium_rate = 0.003  # 0.3%
            elif age < 50:
                annual_premium_rate = 0.005  # 0.5%
            else:
                annual_premium_rate = 0.008  # 0.8%
            
            estimated_annual_premium = gap * annual_premium_rate
            monthly_premium = estimated_annual_premium / 12
            
            st.warning(f"**建議增加保額**: NT$ {gap:,.0f}")
            st.info(f"**預估年保費**: NT$ {estimated_annual_premium:,.0f}")
            st.info(f"**預估月保費**: NT$ {monthly_premium:,.0f}")
            
            # 保費負擔能力分析
            premium_income_ratio = estimated_annual_premium / annual_income * 100
            
            if premium_income_ratio <= 10:
                st.success("保費負擔合理（佔年收入比例 ≤ 10%）")
            elif premium_income_ratio <= 15:
                st.warning("保費負擔偏高（佔年收入比例 > 10%）")
            else:
                st.error("保費負擔過重（佔年收入比例 > 15%），建議調整保障規劃")
            
            st.write(f"保費佔年收入比例: {premium_income_ratio:.1f}%")
            
        else:
            st.success("🎉 您的保險保障已經足夠！")
            st.info("建議定期檢視保險需求，隨著人生階段變化調整保障")
        
        # 其他保險建議
        st.subheader("🏥 其他保險建議")
        
        col_other1, col_other2 = st.columns(2)
        
        with col_other1:
            st.write("**醫療保險**")
            if age < 40:
                st.info("• 建議基本醫療險 + 意外險")
                st.info("• 可考慮實支實付醫療險")
            else:
                st.info("• 建議完整醫療保障")
                st.info("• 重大疾病險建議保額200-300萬")
        
        with col_other2:
            st.write("**失能保險**")
            monthly_income = annual_income / 12
            disability_need = monthly_income * 0.7 * 12 * 10  # 70%收入替代，10年
            st.info(f"• 建議失能險保額: NT$ {disability_need:,.0f}")
            st.info("• 或失能扶助險月給付2-3萬")
    
    else:
        st.info("請先在左側完成保險需求設定")

# 保險規劃檢核表
st.markdown("---")
st.header("📋 保險規劃檢核表")

checklist_items = [
    "已完成壽險需求分析",
    "壽險保額足以覆蓋債務清償需求",
    "壽險保額足以維持家庭生活水準",
    "已規劃子女教育金保障",
    "具備完整醫療保險保障",
    "已投保意外險",
    "考慮了重大疾病保險",
    "規劃了失能保險",
    "定期檢視保險需求變化",
    "保費支出控制在合理範圍內"
]

completed_items = 0
for i, item in enumerate(checklist_items):
    checked = st.checkbox(item, key=f"insurance_checklist_{i}")
    if checked:
        completed_items += 1

completion_rate = completed_items / len(checklist_items) * 100
st.progress(completion_rate / 100)
st.write(f"完成度: {completion_rate:.1f}% ({completed_items}/{len(checklist_items)})")

if completion_rate >= 80:
    st.success("優秀！您的保險規劃相當完善")
elif completion_rate >= 60:
    st.info("不錯！還有一些項目需要注意")
else:
    st.warning("需要加強保險規劃，建議諮詢專業人士")

# 重要提醒
st.markdown("---")
with st.expander("⚠️ 重要提醒事項"):
    st.markdown("""
    **📝 保險規劃注意事項：**
    - 本分析僅供參考，實際需求應諮詢專業保險顧問
    - 保費會因年齡、健康狀況、保險公司而有差異
    - 建議定期檢視保險需求，特別是人生重大變化時
    - 購買保險前應詳閱保單條款
    - 誠實告知健康狀況，避免理賠爭議
    
    **🎯 保險規劃原則：**
    - 先保障後投資
    - 先家庭支柱後其他成員
    - 保費支出不超過年收入的10-15%
    - 定期檢視調整保障內容
    
    **📞 建議諮詢：**
    - 合格的保險經紀人或代理人
    - 銀行理財專員
    - 獨立的財務規劃顧問
    """)

# 底部導航
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("返回居住規劃", use_container_width=True):
        try:
            st.switch_page("pages/04_居住規劃_V2.py")
        except:
            st.info("居住規劃頁面尚未建立")

with col2:
    if st.button("返回首頁", use_container_width=True):
        st.switch_page("main.py")

with col3:
    if st.button("前往退休規劃", use_container_width=True):
        try:
            st.switch_page("pages/16_退休金規劃_V2.py")
        except:
            st.info("退休規劃頁面尚未建立")