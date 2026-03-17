# main_v2.py - FinanceKit 2.0 主程式（已修正）
# 新增個人資料輸入功能，實現數據互通

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import numpy as np
from financekit_data_manager_v2 import get_data_manager, show_data_status, check_data_completeness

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

# 設定頁面配置
st.set_page_config(
    page_title="FinanceKit 2.0 - 個人理財規劃系統",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定義 CSS 樣式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        padding: 1rem;
        background: linear-gradient(90deg, #e3f2fd, #f3e5f5);
        border-radius: 10px;
    }
    
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    
    .warning-message {
        background-color: #fff3cd;
        color: #856404;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
    
    .profile-complete {
        background: linear-gradient(90deg, #28a745, #20c997);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
    
    .profile-incomplete {
        background: linear-gradient(90deg, #dc3545, #fd7e14);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def show_profile_form():
    """顯示個人資料表單"""
    st.header("👤 建立/編輯個人基本資料")
    st.markdown("---")
    st.info("💡 只需要建立一次，所有其他模組都會自動使用這些資料")
    
    dm = get_data_manager()
    basic_info = dm.get_section("basic_info")
    income = dm.get_section("income")
    expenses = dm.get_section("expenses")
    assets = dm.get_section("assets")
    liabilities = dm.get_section("liabilities")
    real_estate = dm.get_section("real_estate_info")
    vehicle = dm.get_section("vehicle_info")
    goals = dm.get_section("goals")
    
    with st.form("profile_form"):
        # 基本資料
        st.subheader("📋 基本資料")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            name = st.text_input("姓名*", value=basic_info.get("name", ""))
            age = st.number_input("年齡*", min_value=18, max_value=100, value=basic_info.get("age", 30))
            gender = st.selectbox("性別", ["男性", "女性", "其他"], 
                                index=["男性", "女性", "其他"].index(basic_info.get("gender", "男性")))
        
        with col2:
            marital_status = st.selectbox(
                "婚姻狀況*", 
                ["單身", "已婚", "離婚", "喪偶"],
                index=["單身", "已婚", "離婚", "喪偶"].index(basic_info.get("marital_status", "單身"))
            )
            occupation = st.text_input("職業", value=basic_info.get("occupation", ""))
            education = st.selectbox(
                "教育程度",
                ["高中以下", "高中職", "大學", "碩士", "博士"],
                index=["高中以下", "高中職", "大學", "碩士", "博士"].index(basic_info.get("education", "大學"))
            )
        
        with col3:
            family_members = st.number_input("家庭成員數", min_value=1, value=basic_info.get("family_members", 1))
            dependents = st.number_input("扶養人數", min_value=0, value=basic_info.get("dependents", 0))
            elderly_dependents = st.number_input("70歲以上扶養人數", min_value=0, value=basic_info.get("elderly_dependents", 0))
            children = st.number_input("子女人數", min_value=0, value=basic_info.get("children", 0))
        
        # 收入資料
        st.subheader("💰 收入資料")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            monthly_salary = st.number_input("月薪*", min_value=0, value=income.get("monthly_salary", 0), step=1000)
            annual_salary = st.number_input("年薪（含月薪）", min_value=0, value=income.get("annual_salary", monthly_salary * 12), step=10000)
            bonus_annual = st.number_input("年終獎金", min_value=0, value=income.get("bonus_annual", 0), step=10000)
        
        with col2:
            spouse_income = st.number_input("配偶月收入", min_value=0, value=income.get("spouse_income", 0), step=1000,
                                          disabled=(marital_status == "單身"))
            investment_income = st.number_input("投資月收入", min_value=0, value=income.get("investment_income", 0), step=1000)
            rental_income = st.number_input("租金月收入", min_value=0, value=income.get("rental_income", 0), step=1000)
        
        with col3:
            other_income = st.number_input("其他月收入", min_value=0, value=income.get("other_income", 0), step=1000)
        
        # 支出資料
        st.subheader("💸 支出資料")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            housing_expense = st.number_input("居住支出（月）", min_value=0, value=expenses.get("housing", 0), step=1000)
            food_expense = st.number_input("飲食支出（月）", min_value=0, value=expenses.get("food", 0), step=1000)
            transportation_expense = st.number_input("交通支出（月）", min_value=0, value=expenses.get("transportation", 0), step=1000)
        
        with col2:
            entertainment_expense = st.number_input("娛樂支出（月）", min_value=0, value=expenses.get("entertainment", 0), step=1000)
            insurance_expense = st.number_input("保險支出（月）", min_value=0, value=expenses.get("insurance", 0), step=1000)
            healthcare_expense = st.number_input("醫療支出（月）", min_value=0, value=expenses.get("healthcare", 0), step=1000)
        
        with col3:
            education_expense = st.number_input("教育支出（月）", min_value=0, value=expenses.get("education", 0), step=1000)
            other_expense = st.number_input("其他支出（月）", min_value=0, value=expenses.get("other_expenses", 0), step=1000)
        
        # 資產資料
        st.subheader("📈 資產資料")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            cash_savings = st.number_input("現金存款", min_value=0, value=assets.get("cash_savings", 0), step=10000)
            stocks = st.number_input("股票價值", min_value=0, value=assets.get("stocks", 0), step=10000)
            mutual_funds = st.number_input("基金價值", min_value=0, value=assets.get("mutual_funds", 0), step=10000)
        
        with col2:
            bonds = st.number_input("債券價值", min_value=0, value=assets.get("bonds", 0), step=10000)
            real_estate_value = st.number_input("不動產價值", min_value=0, value=assets.get("real_estate", 0), step=50000)
            insurance_cash_value = st.number_input("保險現值", min_value=0, value=assets.get("insurance_cash_value", 0), step=10000)
        
        with col3:
            retirement_accounts = st.number_input("退休帳戶", min_value=0, value=assets.get("retirement_accounts", 0), step=10000)
            other_assets = st.number_input("其他資產", min_value=0, value=assets.get("other_assets", 0), step=10000)
        
        # 負債資料
        st.subheader("📉 負債資料")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            mortgage = st.number_input("房貸餘額", min_value=0, value=liabilities.get("mortgage", 0), step=50000)
            car_loan = st.number_input("車貸餘額", min_value=0, value=liabilities.get("car_loan", 0), step=10000)
        
        with col2:
            credit_card_debt = st.number_input("信用卡債", min_value=0, value=liabilities.get("credit_card_debt", 0), step=5000)
            student_loan = st.number_input("學貸餘額", min_value=0, value=liabilities.get("student_loan", 0), step=10000)
        
        with col3:
            personal_loan = st.number_input("個人信貸", min_value=0, value=liabilities.get("personal_loan", 0), step=10000)
            other_debt = st.number_input("其他負債", min_value=0, value=liabilities.get("other_debt", 0), step=10000)
        
        # 房產車輛資料
        st.subheader("🏠🚗 房產車輛資料")
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**房產資料**")
            own_house = st.checkbox("擁有房屋", value=real_estate.get("own_house", False))
            if own_house:
                house_assessment_value = st.number_input("房屋評定現值", min_value=0, value=real_estate.get("house_assessment_value", 0), step=10000)
                house_size = st.number_input("房屋坪數", min_value=0.0, value=real_estate.get("house_size", 0.0), step=0.1)
                house_type = st.selectbox("房屋類型", ["公寓", "大樓", "透天", "華廈", "別墅"], 
                                        index=max(0, ["公寓", "大樓", "透天", "華廈", "別墅"].index(real_estate.get("house_type", "大樓")) if real_estate.get("house_type") in ["公寓", "大樓", "透天", "華廈", "別墅"] else 0))
            else:
                house_assessment_value = house_size = 0
                house_type = ""
        
        with col2:
            st.write("**車輛資料**")
            own_car = st.checkbox("擁有汽車", value=vehicle.get("own_car", False))
            if own_car:
                engine_cc = st.number_input("引擎排氣量(cc)", min_value=0, value=vehicle.get("engine_cc", 0), step=100)
                car_age = st.number_input("車齡（年）", min_value=0, value=vehicle.get("car_age", 0))
            else:
                engine_cc = car_age = 0
            
            motorcycle_150 = st.number_input("150cc以下機車數量", min_value=0, value=vehicle.get("motorcycle_count_150", 0))
            motorcycle_250 = st.number_input("150-250cc機車數量", min_value=0, value=vehicle.get("motorcycle_count_250", 0))
            motorcycle_above = st.number_input("250cc以上機車數量", min_value=0, value=vehicle.get("motorcycle_count_above", 0))
        
        # 財務目標
        st.subheader("🎯 財務目標")
        col1, col2 = st.columns(2)
        
        with col1:
            emergency_months = st.slider("緊急預備金月數", 3, 12, value=goals.get("emergency_fund_months", 6))
            retirement_age = st.number_input("預計退休年齡", min_value=50, max_value=80, value=goals.get("retirement_age", 65))
        
        with col2:
            risk_tolerance = st.selectbox(
                "風險承受度",
                ["保守", "中等", "積極"],
                index=["保守", "中等", "積極"].index(basic_info.get("risk_tolerance", "中等"))
            )
        
        # 提交按鈕
        submitted = st.form_submit_button("💾 儲存個人資料", use_container_width=True, type="primary")
        
        if submitted:
            # 驗證必要欄位
            if not name:
                st.error("請填寫姓名")
                return False
            
            if monthly_salary <= 0:
                st.error("請填寫月薪")
                return False
            
            # 更新資料（加入時間戳）
            dm.update_section("basic_info", {
                "name": name,
                "age": age,
                "gender": gender,
                "marital_status": marital_status,
                "occupation": occupation,
                "education": education,
                "family_members": family_members,
                "dependents": dependents,
                "elderly_dependents": elderly_dependents,
                "children": children,
                "risk_tolerance": risk_tolerance,
                "updated_date": datetime.now().isoformat()
            })
            
            dm.update_section("income", {
                "monthly_salary": monthly_salary,
                "annual_salary": annual_salary,
                "bonus_annual": bonus_annual,
                "spouse_income": spouse_income if marital_status != "單身" else 0,
                "investment_income": investment_income,
                "rental_income": rental_income,
                "other_income": other_income,
                "updated_date": datetime.now().isoformat()
            })
            
            dm.update_section("expenses", {
                "housing": housing_expense,
                "food": food_expense,
                "transportation": transportation_expense,
                "entertainment": entertainment_expense,
                "insurance": insurance_expense,
                "healthcare": healthcare_expense,
                "education": education_expense,
                "other_expenses": other_expense,
                "updated_date": datetime.now().isoformat()
            })
            
            dm.update_section("assets", {
                "cash_savings": cash_savings,
                "stocks": stocks,
                "mutual_funds": mutual_funds,
                "bonds": bonds,
                "real_estate": real_estate_value,
                "insurance_cash_value": insurance_cash_value,
                "retirement_accounts": retirement_accounts,
                "other_assets": other_assets,
                "updated_date": datetime.now().isoformat()
            })
            
            dm.update_section("liabilities", {
                "mortgage": mortgage,
                "car_loan": car_loan,
                "credit_card_debt": credit_card_debt,
                "student_loan": student_loan,
                "personal_loan": personal_loan,
                "other_debt": other_debt,
                "updated_date": datetime.now().isoformat()
            })
            
            dm.update_section("real_estate_info", {
                "own_house": own_house,
                "house_assessment_value": house_assessment_value,
                "house_size": house_size,
                "house_type": house_type,
                "updated_date": datetime.now().isoformat()
            })
            
            dm.update_section("vehicle_info", {
                "own_car": own_car,
                "engine_cc": engine_cc,
                "car_age": car_age,
                "motorcycle_count_150": motorcycle_150,
                "motorcycle_count_250": motorcycle_250,
                "motorcycle_count_above": motorcycle_above,
                "updated_date": datetime.now().isoformat()
            })
            
            dm.update_section("goals", {
                "emergency_fund_months": emergency_months,
                "retirement_age": retirement_age,
                "updated_date": datetime.now().isoformat()
            })
            
            st.success("✅ 個人資料已成功儲存！")
            st.balloons()
            return True
    
    return False

def show_dashboard():
    """顯示儀表板"""
    dm = get_data_manager()
    
    # 檢查資料完整性
    is_complete = check_data_completeness(dm)
    
    if is_complete:
        st.markdown('<div class="profile-complete">✅ 個人資料已完整設定</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="profile-incomplete">⚠️ 個人資料未完整，請先完成設定</div>', unsafe_allow_html=True)
        return
    
    # 獲取資料
    basic_info = dm.get_section("basic_info")
    income = dm.get_section("income")
    expenses = dm.get_section("expenses")
    assets = dm.get_section("assets")
    liabilities = dm.get_section("liabilities")
    
    # 計算關鍵指標（使用安全函數）
    total_assets = calculate_numeric_sum(assets)
    total_liabilities = calculate_numeric_sum(liabilities)
    net_worth = total_assets - total_liabilities
    
    # 安全計算月收入
    monthly_income = 0
    if income:
        income_items = ["monthly_salary", "spouse_income", "investment_income", "rental_income", "other_income"]
        for item in income_items:
            value = income.get(item, 0)
            if isinstance(value, (int, float)):
                monthly_income += value
    
    monthly_expenses = calculate_numeric_sum(expenses)
    monthly_surplus = monthly_income - monthly_expenses
    
    # 顯示關鍵指標
    st.header(f"👋 歡迎回來，{basic_info.get('name', '使用者')}!")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("淨資產", f"NT$ {net_worth:,.0f}")
    
    with col2:
        st.metric("月收入", f"NT$ {monthly_income:,.0f}")
    
    with col3:
        st.metric("月支出", f"NT$ {monthly_expenses:,.0f}")
    
    with col4:
        savings_rate = (monthly_surplus / monthly_income * 100) if monthly_income > 0 else 0
        st.metric("儲蓄率", f"{savings_rate:.1f}%")
    
    # 資產配置圓餅圖
    if total_assets > 0:
        st.subheader("📊 資產配置")
        
        asset_data = []
        asset_colors = []
        
        asset_mapping = [
            ("現金存款", assets.get("cash_savings", 0), "#00CC96"),
            ("股票投資", assets.get("stocks", 0), "#EF553B"), 
            ("基金投資", assets.get("mutual_funds", 0), "#636EFA"),
            ("債券投資", assets.get("bonds", 0), "#AB63FA"),
            ("不動產", assets.get("real_estate", 0), "#FFA15A"),
            ("保險現值", assets.get("insurance_cash_value", 0), "#19D3F3"),
            ("退休帳戶", assets.get("retirement_accounts", 0), "#FF6692"),
            ("其他資產", assets.get("other_assets", 0), "#B6E880")
        ]
        
        for name, value, color in asset_mapping:
            if isinstance(value, (int, float)) and value > 0:
                asset_data.append(name)
                asset_colors.append(color)
        
        if asset_data:
            values = []
            for key in ["cash_savings", "stocks", "mutual_funds", "bonds", "real_estate", "insurance_cash_value", "retirement_accounts", "other_assets"]:
                value = assets.get(key, 0)
                if isinstance(value, (int, float)) and value > 0:
                    values.append(value)
            
            fig = go.Figure(data=[go.Pie(
                labels=asset_data,
                values=values,
                hole=0.3,
                marker=dict(colors=asset_colors)
            )])
            
            fig.update_layout(height=400, showlegend=True)
            st.plotly_chart(fig, use_container_width=True)
    
    # 收支趨勢
    st.subheader("📈 月度收支概況")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 收入結構
        if monthly_income > 0:
            income_labels = []
            income_values = []
            
            income_sources = [
                ("月薪", income.get("monthly_salary", 0)),
                ("配偶收入", income.get("spouse_income", 0)),
                ("投資收入", income.get("investment_income", 0)),
                ("租金收入", income.get("rental_income", 0)),
                ("其他收入", income.get("other_income", 0))
            ]
            
            for name, value in income_sources:
                if isinstance(value, (int, float)) and value > 0:
                    income_labels.append(name)
                    income_values.append(value)
            
            if income_labels:
                fig_income = go.Figure(data=[go.Pie(
                    labels=income_labels,
                    values=income_values,
                    hole=0.3,
                    title="收入結構"
                )])
                fig_income.update_layout(height=300)
                st.plotly_chart(fig_income, use_container_width=True)
    
    with col2:
        # 支出結構  
        if monthly_expenses > 0:
            expense_labels = []
            expense_values = []
            
            expense_categories = [
                ("居住", expenses.get("housing", 0)),
                ("飲食", expenses.get("food", 0)),
                ("交通", expenses.get("transportation", 0)),
                ("娛樂", expenses.get("entertainment", 0)),
                ("保險", expenses.get("insurance", 0)),
                ("醫療", expenses.get("healthcare", 0)),
                ("教育", expenses.get("education", 0)),
                ("其他", expenses.get("other_expenses", 0))
            ]
            
            for name, value in expense_categories:
                if isinstance(value, (int, float)) and value > 0:
                    expense_labels.append(name)
                    expense_values.append(value)
            
            if expense_labels:
                fig_expense = go.Figure(data=[go.Pie(
                    labels=expense_labels,
                    values=expense_values,
                    hole=0.3,
                    title="支出結構"
                )])
                fig_expense.update_layout(height=300)
                st.plotly_chart(fig_expense, use_container_width=True)

# 主程式
def main():
    # 主標題
    st.markdown('<div class="main-header">💰 FinanceKit 2.0 - 個人理財規劃系統</div>', unsafe_allow_html=True)
    
    # 側邊欄導航
    with st.sidebar:
        st.title("📋 功能導航")
        
        # 資料狀態顯示
        dm = get_data_manager()
        show_data_status(dm)
        
        st.markdown("---")
        
        # 基礎功能
        st.subheader("📊 基礎分析")
        
        nav_options = {
            "🏠 首頁儀表板": "dashboard",
            "👤 個人資料設定": "profile",
            "📊 資產負債表": "balance_sheet",
            "📆 收入支出分析": "income_expense", 
            "🧾 生活準備金": "emergency_fund"
        }
        
        # 進階功能
        st.subheader("🎯 進階規劃")
        advanced_options = {
            "🏠 居住規劃": "housing",
            "🛡️ 保險規劃": "insurance", 
            "🧓 退休規劃": "retirement",
            "🎓 子女教育": "education",
            "🧮 稅務規劃": "tax"
        }
        
        nav_options.update(advanced_options)
        
        # 選擇功能
        selected = st.radio("請選擇功能", list(nav_options.keys()))
        page = nav_options[selected]
    
    # 根據選擇顯示不同頁面
    if page == "dashboard":
        show_dashboard()
    elif page == "profile":
        show_profile_form()
    else:
        # 嘗試切換到對應頁面
        page_mapping = {
            "balance_sheet": "pages/01_資產負債表_V2.py",
            "income_expense": "pages/02_收入支出表_V2.py",
            "emergency_fund": "pages/03_生活準備金_V2.py", 
            "housing": "pages/04_居住規劃_V2.py",
            "insurance": "pages/05_保險規劃_V2.py",
            "retirement": "pages/16_退休金規劃_V2.py",
            "education": "pages/17_子女教育_V2.py",
            "tax": "pages/18_稅務規劃_V2.py"
        }
        
        if page in page_mapping:
            try:
                st.switch_page(page_mapping[page])
            except:
                st.error(f"頁面 {page_mapping[page]} 尚未建立或無法載入")
                st.info("請確保相關檔案存在於 pages 資料夾中")

if __name__ == "__main__":
    main()