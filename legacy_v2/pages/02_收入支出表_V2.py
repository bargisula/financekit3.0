# pages/02_收入支出表_V2.py - 使用統一數據管理器版本（已修正）
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date
import calendar

# 導入數據管理器
try:
    from financekit_data_manager_v2 import get_data_manager, show_data_status, check_data_completeness
except ImportError:
    st.error("無法載入數據管理器，請確保 financekit_data_manager_v2.py 文件存在")
    st.stop()

# 設定頁面
st.set_page_config(
    page_title="收入支出分析 - 個人理財規劃系統",
    page_icon="📆",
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

# 獲取用戶數據
basic_info = dm.get_section("basic_info")
income_data = dm.get_section("income")
expenses_data = dm.get_section("expenses")

# 主標題
st.title("📆 收入支出分析")
st.markdown("管理和追蹤您的收入與支出狀況")
st.markdown("---")

# 如果基本資料不存在，提示用戶先設定
if not basic_info or not basic_info.get("name"):
    st.warning("建議先完成基本資料設定以獲得更好的體驗")
    if st.button("前往主頁面設定基本資料"):
        st.switch_page("main.py")

# 主要內容區域
col1, col2 = st.columns([1, 1])

with col1:
    st.header("💵 收入管理")
    
    # 收入輸入表單
    with st.form("income_form"):
        st.subheader("📈 更新收入資料")
        
        # 主要收入
        st.write("**💼 主要收入**")
        col_inc1, col_inc2 = st.columns(2)
        
        with col_inc1:
            monthly_salary = st.number_input(
                "月薪",
                min_value=0,
                value=income_data.get("monthly_salary", 0),
                step=1000,
                help="固定月薪收入"
            )
            
            annual_salary = st.number_input(
                "年薪總額（含月薪）",
                min_value=0,
                value=income_data.get("annual_salary", monthly_salary * 12),
                step=10000,
                help="包含月薪在內的年度總薪資"
            )
        
        with col_inc2:
            bonus_annual = st.number_input(
                "年終獎金",
                min_value=0,
                value=income_data.get("bonus_annual", 0),
                step=5000,
                help="年度獎金、績效獎金等"
            )
            
            spouse_income = st.number_input(
                "配偶月收入",
                min_value=0,
                value=income_data.get("spouse_income", 0) if basic_info.get("marital_status") == "已婚" else 0,
                step=1000,
                disabled=(basic_info.get("marital_status") != "已婚"),
                help="配偶的月收入"
            )
        
        # 其他收入
        st.write("**💰 其他收入**")
        col_inc3, col_inc4 = st.columns(2)
        
        with col_inc3:
            investment_income = st.number_input(
                "投資月收入",
                min_value=0,
                value=income_data.get("investment_income", 0),
                step=1000,
                help="股利、利息、基金配息等"
            )
            
            rental_income = st.number_input(
                "租金月收入",
                min_value=0,
                value=income_data.get("rental_income", 0),
                step=1000,
                help="房屋、停車位等租金收入"
            )
        
        with col_inc4:
            other_income = st.number_input(
                "其他月收入",
                min_value=0,
                value=income_data.get("other_income", 0),
                step=1000,
                help="兼職、接案、版權費等"
            )
        
        if st.form_submit_button("💾 更新收入", use_container_width=True, type="primary"):
            # 更新收入資料
            updated_income = {
                "monthly_salary": monthly_salary,
                "annual_salary": annual_salary,
                "bonus_annual": bonus_annual,
                "spouse_income": spouse_income if basic_info.get("marital_status") == "已婚" else 0,
                "investment_income": investment_income,
                "rental_income": rental_income,
                "other_income": other_income,
                "updated_date": datetime.now().isoformat()
            }
            
            dm.update_section("income", updated_income)
            st.success("收入資料已更新！")
            st.rerun()
    
    st.markdown("---")
    
    # 支出輸入表單
    st.header("💸 支出管理")
    
    with st.form("expenses_form"):
        st.subheader("📉 更新支出資料")
        
        # 固定支出
        st.write("**🏠 固定支出**")
        col_exp1, col_exp2 = st.columns(2)
        
        with col_exp1:
            housing = st.number_input(
                "居住支出",
                min_value=0,
                value=expenses_data.get("housing", 0),
                step=1000,
                help="房租、房貸、管理費、水電費等"
            )
            
            insurance = st.number_input(
                "保險支出",
                min_value=0,
                value=expenses_data.get("insurance", 0),
                step=1000,
                help="各類保險費用"
            )
        
        with col_exp2:
            transportation = st.number_input(
                "交通支出",
                min_value=0,
                value=expenses_data.get("transportation", 0),
                step=1000,
                help="油費、停車費、大眾運輸等"
            )
            
            education = st.number_input(
                "教育支出",
                min_value=0,
                value=expenses_data.get("education", 0),
                step=1000,
                help="學費、補習費、書籍等"
            )
        
        # 變動支出
        st.write("**🛒 變動支出**")
        col_exp3, col_exp4 = st.columns(2)
        
        with col_exp3:
            food = st.number_input(
                "飲食支出",
                min_value=0,
                value=expenses_data.get("food", 0),
                step=1000,
                help="外食、買菜、飲料等"
            )
            
            entertainment = st.number_input(
                "娛樂支出",
                min_value=0,
                value=expenses_data.get("entertainment", 0),
                step=1000,
                help="電影、旅遊、聚餐等"
            )
        
        with col_exp4:
            healthcare = st.number_input(
                "醫療支出",
                min_value=0,
                value=expenses_data.get("healthcare", 0),
                step=1000,
                help="看診費、藥品、健檢等"
            )
            
            other_expenses = st.number_input(
                "其他支出",
                min_value=0,
                value=expenses_data.get("other_expenses", 0),
                step=1000,
                help="服飾、美容、雜費等"
            )
        
        if st.form_submit_button("💾 更新支出", use_container_width=True):
            # 更新支出資料
            updated_expenses = {
                "housing": housing,
                "food": food,
                "transportation": transportation,
                "entertainment": entertainment,
                "insurance": insurance,
                "education": education,
                "healthcare": healthcare,
                "other_expenses": other_expenses,
                "updated_date": datetime.now().isoformat()
            }
            
            dm.update_section("expenses", updated_expenses)
            st.success("支出資料已更新！")
            st.rerun()

with col2:
    st.header("📊 收支分析結果")
    
    # 重新獲取最新資料
    current_income = dm.get_section("income")
    current_expenses = dm.get_section("expenses")
    
    # 計算月收入總額（使用修正後的函數）
    monthly_income_total = 0
    if current_income:
        monthly_income_items = ["monthly_salary", "spouse_income", "investment_income", "rental_income", "other_income"]
        for item in monthly_income_items:
            value = current_income.get(item, 0)
            if isinstance(value, (int, float)):
                monthly_income_total += value
    
    # 計算年收入總額（包含獎金）
    annual_income_total = 0
    if current_income:
        annual_income_total = (
            current_income.get("annual_salary", 0) +
            current_income.get("bonus_annual", 0) +
            current_income.get("investment_income", 0) * 12 +
            current_income.get("rental_income", 0) * 12 +
            current_income.get("other_income", 0) * 12
        )
    
    # 計算月支出總額（使用修正後的函數）
    monthly_expenses_total = calculate_numeric_sum(current_expenses)
    
    # 計算結餘
    monthly_balance = monthly_income_total - monthly_expenses_total
    annual_balance = annual_income_total - (monthly_expenses_total * 12)
    
    # 核心指標
    st.subheader("💎 核心指標")
    
    col_metric1, col_metric2 = st.columns(2)
    
    with col_metric1:
        st.metric("月收入", f"NT$ {monthly_income_total:,.0f}")
        st.metric("月支出", f"NT$ {monthly_expenses_total:,.0f}")
    
    with col_metric2:
        if monthly_balance >= 0:
            st.metric("月結餘", f"NT$ {monthly_balance:,.0f}", delta=f"+{monthly_balance:,.0f}")
        else:
            st.metric("月結餘", f"NT$ {monthly_balance:,.0f}", delta=f"{monthly_balance:,.0f}")
        
        # 儲蓄率
        savings_rate = (monthly_balance / monthly_income_total * 100) if monthly_income_total > 0 else 0
        st.metric("儲蓄率", f"{savings_rate:.1f}%")
    
    # 財務健康度評估
    if savings_rate >= 20:
        st.success("儲蓄率優秀！")
    elif savings_rate >= 10:
        st.info("儲蓄率良好")
    elif savings_rate >= 0:
        st.warning("儲蓄率偏低，建議增加儲蓄")
    else:
        st.error("支出超過收入，需要調整")
    
    # 收入結構分析
    if monthly_income_total > 0:
        st.subheader("💰 收入結構分析")
        
        income_labels = []
        income_values = []
        
        income_categories = [
            ("月薪", current_income.get("monthly_salary", 0)),
            ("配偶收入", current_income.get("spouse_income", 0)),
            ("投資收入", current_income.get("investment_income", 0)),
            ("租金收入", current_income.get("rental_income", 0)),
            ("其他收入", current_income.get("other_income", 0))
        ]
        
        for label, value in income_categories:
            if isinstance(value, (int, float)) and value > 0:
                income_labels.append(label)
                income_values.append(value)
        
        if income_values:
            fig_income = go.Figure(data=[go.Pie(
                labels=income_labels,
                values=income_values,
                hole=0.3,
                textinfo='label+percent',
                marker=dict(colors=px.colors.qualitative.Set2)
            )])
            
            fig_income.update_layout(
                title="月收入來源比例",
                height=350
            )
            st.plotly_chart(fig_income, use_container_width=True)
    
    # 支出結構分析
    if monthly_expenses_total > 0:
        st.subheader("💸 支出結構分析")
        
        expense_labels = []
        expense_values = []
        
        expense_categories = [
            ("居住", current_expenses.get("housing", 0)),
            ("飲食", current_expenses.get("food", 0)),
            ("交通", current_expenses.get("transportation", 0)),
            ("娛樂", current_expenses.get("entertainment", 0)),
            ("保險", current_expenses.get("insurance", 0)),
            ("教育", current_expenses.get("education", 0)),
            ("醫療", current_expenses.get("healthcare", 0)),
            ("其他", current_expenses.get("other_expenses", 0))
        ]
        
        for label, value in expense_categories:
            if isinstance(value, (int, float)) and value > 0:
                expense_labels.append(label)
                expense_values.append(value)
        
        if expense_values:
            fig_expense = go.Figure(data=[go.Pie(
                labels=expense_labels,
                values=expense_values,
                hole=0.3,
                textinfo='label+percent',
                marker=dict(colors=px.colors.qualitative.Pastel1)
            )])
            
            fig_expense.update_layout(
                title="月支出結構比例",
                height=350
            )
            st.plotly_chart(fig_expense, use_container_width=True)

# 詳細收支明細
st.markdown("---")
st.header("📋 詳細收支明細")

col_detail1, col_detail2 = st.columns(2)

with col_detail1:
    st.subheader("💰 收入明細")
    
    if current_income:
        income_list = []
        income_name_map = {
            "monthly_salary": "月薪",
            "annual_salary": "年薪總額",
            "bonus_annual": "年終獎金",
            "spouse_income": "配偶月收入",
            "investment_income": "投資月收入",
            "rental_income": "租金月收入",
            "other_income": "其他月收入"
        }
        
        # 月收入項目
        monthly_items = ["monthly_salary", "spouse_income", "investment_income", "rental_income", "other_income"]
        for key in monthly_items:
            value = current_income.get(key, 0)
            if isinstance(value, (int, float)) and value > 0:
                income_list.append({
                    "項目": income_name_map.get(key, key),
                    "金額": f"NT$ {value:,.0f}",
                    "類型": "月收入"
                })
        
        # 年度項目
        bonus = current_income.get("bonus_annual", 0)
        if isinstance(bonus, (int, float)) and bonus > 0:
            income_list.append({
                "項目": "年終獎金",
                "金額": f"NT$ {bonus:,.0f}",
                "類型": "年收入"
            })
        
        if income_list:
            income_df = pd.DataFrame(income_list)
            st.dataframe(income_df, use_container_width=True, hide_index=True)
        else:
            st.info("請新增收入資料")
    else:
        st.info("尚未建立收入資料")

with col_detail2:
    st.subheader("💸 支出明細")
    
    if current_expenses:
        expense_list = []
        for key, value in current_expenses.items():
            if key != "updated_date" and isinstance(value, (int, float)) and value > 0:
                expense_name_map = {
                    "housing": "居住支出",
                    "food": "飲食支出",
                    "transportation": "交通支出",
                    "entertainment": "娛樂支出",
                    "insurance": "保險支出",
                    "education": "教育支出",
                    "healthcare": "醫療支出",
                    "other_expenses": "其他支出"
                }
                
                expense_list.append({
                    "項目": expense_name_map.get(key, key),
                    "金額": f"NT$ {value:,.0f}"
                })
        
        if expense_list:
            expense_df = pd.DataFrame(expense_list)
            st.dataframe(expense_df, use_container_width=True, hide_index=True)
        else:
            st.info("請新增支出資料")
    else:
        st.info("尚未建立支出資料")

# 收支趨勢分析
st.markdown("---")
st.header("📈 財務健康度分析")

if monthly_income_total > 0:
    col_health1, col_health2, col_health3 = st.columns(3)
    
    with col_health1:
        st.subheader("💰 收入分散度")
        
        # 計算主要收入依賴度
        main_salary_ratio = current_income.get("monthly_salary", 0) / monthly_income_total * 100
        st.metric("主薪依賴度", f"{main_salary_ratio:.1f}%")
        
        if main_salary_ratio <= 70:
            st.success("收入來源多元化")
        elif main_salary_ratio <= 85:
            st.warning("收入來源較集中")
        else:
            st.error("過度依賴單一收入")
    
    with col_health2:
        st.subheader("🏠 固定支出比")
        
        # 計算固定支出（房租、保險、教育）
        fixed_expenses = (
            current_expenses.get("housing", 0) +
            current_expenses.get("insurance", 0) +
            current_expenses.get("education", 0)
        )
        
        fixed_ratio = fixed_expenses / monthly_income_total * 100
        st.metric("固定支出比", f"{fixed_ratio:.1f}%")
        
        if fixed_ratio <= 50:
            st.success("固定支出控制良好")
        elif fixed_ratio <= 70:
            st.warning("固定支出偏高")
        else:
            st.error("固定支出過高")
    
    with col_health3:
        st.subheader("🍔 生活品質指標")
        
        # 計算非必需支出（娛樂）
        discretionary_ratio = current_expenses.get("entertainment", 0) / monthly_income_total * 100
        st.metric("娛樂支出比", f"{discretionary_ratio:.1f}%")
        
        if discretionary_ratio >= 10:
            st.success("生活品質良好")
        elif discretionary_ratio >= 5:
            st.info("生活品質適中")
        else:
            st.warning("娛樂預算不足")

# 財務建議
st.markdown("---")
st.header("💡 個人化財務建議")

if monthly_income_total > 0 and monthly_expenses_total > 0:
    
    # 根據儲蓄率給建議
    if savings_rate < 10:
        st.error("**緊急改善建議：**")
        st.write("• 立即檢視並削減非必要支出")
        st.write("• 尋找增加收入的機會")
        st.write("• 考慮副業或兼職")
        
        # 找出最大支出項目
        max_expense = max(current_expenses.items(), key=lambda x: x[1] if isinstance(x[1], (int, float)) else 0)
        if max_expense[1] > 0:
            expense_name_map = {
                "housing": "居住支出",
                "food": "飲食支出", 
                "transportation": "交通支出",
                "entertainment": "娛樂支出"
            }
            st.write(f"• 重點關注：{expense_name_map.get(max_expense[0], max_expense[0])}佔比過高")
    
    elif savings_rate < 20:
        st.warning("**改善建議：**")
        st.write("• 設定每月自動儲蓄目標")
        st.write("• 檢視是否有可優化的支出項目")
        st.write("• 考慮增加被動收入")
    
    else:
        st.success("**優化建議：**")
        st.write("• 考慮將部分儲蓄投入投資")
        st.write("• 建立多元化收入來源")
        st.write("• 定期檢視投資組合")
    
    # 支出結構建議
    housing_ratio = current_expenses.get("housing", 0) / monthly_income_total * 100
    if housing_ratio > 30:
        st.warning(f"居住支出佔收入{housing_ratio:.1f}%，建議控制在30%以下")
    
    food_ratio = current_expenses.get("food", 0) / monthly_income_total * 100
    if food_ratio > 15:
        st.info(f"飲食支出佔收入{food_ratio:.1f}%，可考慮優化飲食習慣")

else:
    st.info("請先建立完整的收支資料以獲得個人化建議")

# 資料更新提醒
if current_income and current_income.get("updated_date"):
    last_update = datetime.fromisoformat(current_income["updated_date"])
    days_since_update = (datetime.now() - last_update).days
    
    if days_since_update > 7:
        st.info(f"收支資料已 {days_since_update} 天未更新，建議定期更新以追蹤財務狀況")

# 底部導航
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("返回首頁", use_container_width=True):
        st.switch_page("main.py")

with col2:
    if st.button("前往資產負債表", use_container_width=True):
        try:
            st.switch_page("pages/01_資產負債表_V2.py")
        except:
            st.info("資產負債表頁面尚未建立")

with col3:
    if st.button("前往生活準備金", use_container_width=True):
        try:
            st.switch_page("pages/03_生活準備金_V2.py")
        except:
            st.info("生活準備金頁面尚未建立")