# pages/04_居住規劃.py - 使用統一數據管理器版本
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
import requests
import json
import os

# 導入數據管理器
try:
    from financekit_data_manager_v2 import get_data_manager, show_data_status, check_data_completeness
except ImportError:
    st.error("無法載入數據管理器，請確保 financekit_data_manager_v2.py 文件存在")
    st.stop()

# 嘗試載入 dotenv，如果沒有安裝就跳過
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # 靜默處理

# 設定頁面
st.set_page_config(
    page_title="居住規劃 - 個人理財規劃系統",
    page_icon="🏠",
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
liabilities_data = dm.get_section("liabilities")
housing_plan = dm.get_section("housing_plan") or {}

# 計算總收入和支出
total_monthly_income = (
    income_data.get("monthly_salary", 0) +
    income_data.get("spouse_income", 0) +
    income_data.get("investment_income", 0) +
    income_data.get("rental_income", 0) +
    income_data.get("other_income", 0)
)

total_monthly_expenses = (
    expenses_data.get("housing", 0) +
    expenses_data.get("food", 0) +
    expenses_data.get("transportation", 0) +
    expenses_data.get("entertainment", 0) +
    expenses_data.get("insurance", 0) +
    expenses_data.get("healthcare", 0) +
    expenses_data.get("education", 0) +
    expenses_data.get("other_expenses", 0)
)

# Groq API 設定
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

def call_groq_api(messages, api_key):
    """調用 Groq API"""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "mixtral-8x7b-32768",
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 1000
    }
    
    try:
        response = requests.post(GROQ_API_URL, headers=headers, json=data)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        return f"API 調用錯誤: {str(e)}"
    except (KeyError, json.JSONDecodeError) as e:
        return f"回應格式錯誤: {str(e)}"

# 工具函數
def calculate_loan_payment(principal, annual_rate, years):
    """計算貸款月付款"""
    if annual_rate == 0:
        return principal / (years * 12)
    monthly_rate = annual_rate / 12 / 100
    num_payments = years * 12
    return principal * (monthly_rate * (1 + monthly_rate)**num_payments) / ((1 + monthly_rate)**num_payments - 1)

def calculate_total_interest(principal, annual_rate, years):
    """計算總利息"""
    monthly_payment = calculate_loan_payment(principal, annual_rate, years)
    return (monthly_payment * years * 12) - principal

def calculate_affordability_ratio(monthly_income, monthly_payment):
    """計算房貸負擔比例"""
    return (monthly_payment / monthly_income * 100) if monthly_income > 0 else 0

def format_currency(amount):
    """格式化貨幣顯示"""
    return f"NT$ {amount:,.0f}"

# 初始化 session state 用於 AI 對話
if 'groq_conversation' not in st.session_state:
    st.session_state.groq_conversation = []
    st.session_state.conversation_count = 0

if 'housing_checklist' not in st.session_state:
    st.session_state.housing_checklist = {}

# 主標題
st.title("🏠 居住規劃")
st.markdown("---")

# 顯示用戶基本資訊摘要
with st.expander("📊 您的財務狀況摘要"):
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("月收入", format_currency(total_monthly_income))
    
    with col2:
        st.metric("月支出", format_currency(total_monthly_expenses))
    
    with col3:
        monthly_surplus = total_monthly_income - total_monthly_expenses
        st.metric("月結餘", format_currency(monthly_surplus))
    
    with col4:
        cash_available = assets_data.get("cash_savings", 0)
        st.metric("現金存款", format_currency(cash_available))

# 側邊欄 - Groq AI 助手
with st.sidebar:
    st.header("🤖 AI 理財助手")
    
    # 從環境變數取得 API Key
    groq_api_key = os.getenv('GROQ_API_KEY')
    
    if groq_api_key:
        st.success("✅ Groq API Key 已從環境變數載入")
        
        # 對話計數器
        st.write(f"對話次數: {st.session_state.conversation_count}/50")
        
        # 快速問題模板
        st.subheader("💡 快速諮詢")
        quick_questions = [
            "我的購屋預算合理嗎？",
            "現在是購屋的好時機嗎？",
            "固定利率和浮動利率該選哪個？",
            "頭期款比例多少比較適合？",
            "購屋後我的財務風險如何？"
        ]
        
        for i, question in enumerate(quick_questions):
            if st.button(question, key=f"quick_{i}", use_container_width=True):
                if st.session_state.conversation_count < 50:
                    # 準備用戶資料摘要
                    user_summary = f"""
                    用戶基本資料:
                    - 姓名: {basic_info.get('name', '未設定')}
                    - 年齡: {basic_info.get('age', 'N/A')}歲
                    - 家庭成員: {basic_info.get('family_members', 'N/A')}人
                    - 婚姻狀況: {basic_info.get('marital_status', '未設定')}
                    - 風險承受度: {basic_info.get('risk_tolerance', '未設定')}
                    - 月收入: {total_monthly_income:,}元
                    - 月支出: {total_monthly_expenses:,}元
                    - 月結餘: {monthly_surplus:,}元
                    - 現金資產: {cash_available:,}元
                    - 目前負債: {sum(liabilities_data.values()):,}元
                    
                    購屋規劃資料:
                    {housing_plan}
                    """
                    
                    messages = [
                        {"role": "system", "content": "你是一位專業的房地產理財顧問，請根據用戶的財務狀況提供專業建議。回答要具體、實用，並考慮台灣的房地產市場環境。"},
                        {"role": "user", "content": f"{user_summary}\n\n問題: {question}"}
                    ]
                    
                    with st.spinner("AI 思考中..."):
                        response = call_groq_api(messages, groq_api_key)
                        st.session_state.groq_conversation.append({"user": question, "ai": response})
                        st.session_state.conversation_count += 1
                else:
                    st.warning("對話次數已達上限 (50次)")
        
        # 自訂問題輸入
        st.subheader("💬 自訂諮詢")
        
        with st.form("custom_question_form"):
            user_question = st.text_area("請輸入您的問題:", height=100)
            
            if st.form_submit_button("🚀 發送問題", use_container_width=True):
                if user_question and st.session_state.conversation_count < 50:
                    user_summary = f"""
                    用戶基本資料:
                    - 姓名: {basic_info.get('name', '未設定')}
                    - 年齡: {basic_info.get('age', 'N/A')}歲
                    - 家庭成員: {basic_info.get('family_members', 'N/A')}人
                    - 婚姻狀況: {basic_info.get('marital_status', '未設定')}
                    - 風險承受度: {basic_info.get('risk_tolerance', '未設定')}
                    - 月收入: {total_monthly_income:,}元
                    - 月支出: {total_monthly_expenses:,}元
                    - 月結餘: {monthly_surplus:,}元
                    - 現金資產: {cash_available:,}元
                    - 目前負債: {sum(liabilities_data.values()):,}元
                    
                    購屋規劃資料:
                    {housing_plan}
                    """
                    
                    # 保留最近5輪對話作為上下文
                    context_messages = []
                    for conv in st.session_state.groq_conversation[-5:]:
                        context_messages.extend([
                            {"role": "user", "content": conv["user"]},
                            {"role": "assistant", "content": conv["ai"]}
                        ])
                    
                    messages = [
                        {"role": "system", "content": "你是一位專業的房地產理財顾问，請根據用戶的財務狀況提供專業建議。"}
                    ] + context_messages + [
                        {"role": "user", "content": f"{user_summary}\n\n問題: {user_question}"}
                    ]
                    
                    with st.spinner("AI 思考中..."):
                        response = call_groq_api(messages, groq_api_key)
                        st.session_state.groq_conversation.append({"user": user_question, "ai": response})
                        st.session_state.conversation_count += 1
                elif st.session_state.conversation_count >= 50:
                    st.warning("對話次數已達上限 (50次)")
        
        # 清除對話
        if st.button("🗑️ 清除對話記錄", use_container_width=True):
            st.session_state.groq_conversation = []
            st.session_state.conversation_count = 0
            st.success("對話記錄已清除")
    else:
        st.warning("⚠️ 未找到 Groq API Key")
        with st.expander("📖 如何設定 API Key"):
            st.markdown("""
            **設定 Groq API Key：**
            
            1. 前往 [Groq Console](https://console.groq.com/)
            2. 註冊或登入帳號
            3. 在 API Keys 頁面產生新的 API Key
            4. 設定環境變數或創建 .env 檔案：
               ```
               GROQ_API_KEY=your_key_here
               ```
            5. 重新啟動應用程式
            """)

# 主要內容區域
col1, col2 = st.columns([2, 1])

with col1:
    # 購屋目標設定
    st.header("📌 購屋目標設定")
    
    with st.form("housing_goals_form"):
        col_a, col_b = st.columns(2)
        
        with col_a:
            purchase_purpose = st.selectbox(
                "購屋動機",
                ["自住", "投資", "自住兼投資"],
                index=["自住", "投資", "自住兼投資"].index(housing_plan.get('purchase_purpose', '自住'))
            )
            
            location_preference = st.text_input(
                "期望地點",
                value=housing_plan.get('location_preference', ''),
                placeholder="例：台北市大安區、新竹科學園區..."
            )
            
            property_type = st.selectbox(
                "房屋類型",
                ["公寓", "大樓", "透天", "華廈", "別墅"],
                index=["公寓", "大樓", "透天", "華廈", "別墅"].index(housing_plan.get('property_type', '大樓'))
            )
        
        with col_b:
            desired_size = st.number_input(
                "期望坪數",
                min_value=10,
                max_value=200,
                value=housing_plan.get('desired_size', 30),
                step=1
            )
            
            rooms = st.selectbox(
                "房間數",
                ["1房", "2房", "3房", "4房", "5房以上"],
                index=["1房", "2房", "3房", "4房", "5房以上"].index(housing_plan.get('rooms', '3房'))
            )
            
            timeline = st.selectbox(
                "購屋時程",
                ["6個月內", "1年內", "2年內", "3年內", "5年內"],
                index=["6個月內", "1年內", "2年內", "3年內", "5年內"].index(housing_plan.get('timeline', '2年內'))
            )
        
        # 生活機能需求
        st.subheader("🌟 生活機能需求")
        amenities = st.multiselect(
            "重要的生活機能（可複選）",
            ["捷運站", "公車站", "學校", "醫院", "購物中心", "公園", "市場", "停車場", "健身房", "便利商店"],
            default=housing_plan.get('amenities', [])
        )
        
        # 特殊需求
        special_requirements = st.text_area(
            "特殊需求或備註",
            value=housing_plan.get('special_requirements', ''),
            placeholder="例：寵物友善、無障礙空間、景觀佳、安全性高...",
            height=80
        )
        
        if st.form_submit_button("💾 儲存購屋目標", use_container_width=True):
            # 更新購屋規劃資料
            updated_housing_plan = {
                'purchase_purpose': purchase_purpose,
                'location_preference': location_preference,
                'property_type': property_type,
                'desired_size': desired_size,
                'rooms': rooms,
                'timeline': timeline,
                'amenities': amenities,
                'special_requirements': special_requirements
            }
            
            # 保留現有的其他資料
            current_plan = dm.get_section("housing_plan") or {}
            current_plan.update(updated_housing_plan)
            dm.update_section("housing_plan", current_plan)
            
            st.success("✅ 購屋目標已儲存！")

    st.markdown("---")

    # 購屋預算評估
    st.header("💰 購屋預算評估")
    
    with st.form("budget_assessment_form"):
        col_a, col_b = st.columns(2)
        
        with col_a:
            house_price = st.number_input(
                "目標房屋總價 (萬元)",
                min_value=0.0,
                max_value=10000.0,
                value=float(housing_plan.get('house_price', 1000000)) / 10000,
                step=50.0,
                help="包含房屋本體及相關費用"
            ) * 10000
            
            down_payment_ratio = st.slider(
                "頭期款比例 (%)",
                min_value=10,
                max_value=50,
                value=housing_plan.get('down_payment_ratio', 20),
                step=5,
                help="一般建議20-30%"
            )
            
            current_savings = st.number_input(
                "目前購屋存款 (萬元)",
                min_value=0.0,
                value=float(housing_plan.get('current_savings', cash_available)) / 10000,
                step=10.0
            ) * 10000
        
        with col_b:
            monthly_savings = st.number_input(
                "每月購屋儲蓄",
                min_value=0,
                value=housing_plan.get('monthly_savings', max(0, monthly_surplus // 2)),
                step=1000,
                help="專門為購屋準備的月儲蓄金額"
            )
            
            max_affordable_payment = st.number_input(
                f"可負擊月付額上限 (建議不超過月收入1/3: {int(total_monthly_income//3):,})",
                min_value=0,
                value=housing_plan.get('max_affordable_payment', int(total_monthly_income//3)),
                step=1000,
                help="包含本金、利息、管理費、稅金等所有月支出"
            )
        
        # 詳細稅費計算區
        st.subheader("🧾 購屋相關稅費明細")
        
        col_tax1, col_tax2 = st.columns(2)
        
        with col_tax1:
            st.write("**🏛️ 政府稅費**")
            
            deed_tax_rate = st.slider(
                "契稅稅率 (%)",
                min_value=1.0,
                max_value=6.0,
                value=housing_plan.get('deed_tax_rate', 6.0),
                step=0.1,
                help="房屋評定現值 × 6%，一般約為房價的1-2%"
            )
            
            stamp_tax_rate = st.number_input(
                "印花稅稅率 (%)",
                min_value=0.0,
                max_value=1.0,
                value=housing_plan.get('stamp_tax_rate', 0.1),
                step=0.01,
                help="契約金額 × 0.1%"
            )
            
            registration_fee = st.number_input(
                "登記規費 (元)",
                min_value=0,
                value=housing_plan.get('registration_fee', 2000),
                step=500,
                help="不動產產權移轉登記費，約1,000-3,000元"
            )
        
        with col_tax2:
            st.write("**💼 服務費用**")
            
            notary_fee = st.number_input(
                "代書費 (元)",
                min_value=0,
                value=housing_plan.get('notary_fee', 20000),
                step=5000,
                help="包含過戶、貸款申請、契約撰寫等，約10,000-30,000元"
            )
            
            broker_fee_rate = st.slider(
                "房仲服務費率 (%)",
                min_value=0.0,
                max_value=4.0,
                value=housing_plan.get('broker_fee_rate', 2.0),
                step=0.1,
                help="房價比例，一般為1-2%，買方負擔"
            )
            
            other_misc_fee = st.number_input(
                "其他雜費 (元)",
                min_value=0,
                value=housing_plan.get('other_misc_fee', 10000),
                step=5000,
                help="搬家費等基本雜費"
            )
        
        if st.form_submit_button("💰 計算預算評估", use_container_width=True):
            # 計算頭期款和貸款金額
            down_payment = house_price * down_payment_ratio / 100
            loan_amount = house_price - down_payment
            
            # 詳細稅費計算
            house_assessed_value = house_price * 0.65  # 假設評定現值為房價65%
            deed_tax = house_assessed_value * deed_tax_rate / 100
            stamp_tax = house_price * stamp_tax_rate / 100
            broker_fee = house_price * broker_fee_rate / 100
            
            # 總稅費和服務費
            total_taxes = deed_tax + stamp_tax + registration_fee
            total_service_fees = notary_fee + broker_fee + other_misc_fee
            
            # 總其他費用
            other_costs = total_taxes + total_service_fees
            
            # 總預付成本
            total_upfront_cost = down_payment + other_costs
            
            # 計算儲蓄時間
            savings_gap = max(0, total_upfront_cost - current_savings)
            months_needed = (savings_gap / monthly_savings) if monthly_savings > 0 else float('inf')
            
            # 儲存計算結果
            budget_results = {
                'house_price': house_price,
                'down_payment_ratio': down_payment_ratio,
                'current_savings': current_savings,
                'monthly_savings': monthly_savings,
                'max_affordable_payment': max_affordable_payment,
                
                # 稅費相關
                'deed_tax_rate': deed_tax_rate,
                'stamp_tax_rate': stamp_tax_rate,
                'registration_fee': registration_fee,
                'notary_fee': notary_fee,
                'broker_fee_rate': broker_fee_rate,
                'other_misc_fee': other_misc_fee,
                
                # 計算結果
                'down_payment': down_payment,
                'loan_amount': loan_amount,
                'house_assessed_value': house_assessed_value,
                'deed_tax': deed_tax,
                'stamp_tax': stamp_tax,
                'broker_fee': broker_fee,
                'total_taxes': total_taxes,
                'total_service_fees': total_service_fees,
                'other_costs': other_costs,
                'total_upfront_cost': total_upfront_cost,
                'savings_gap': savings_gap,
                'months_needed': months_needed
            }
            
            # 更新到數據管理器
            current_plan = dm.get_section("housing_plan") or {}
            current_plan.update(budget_results)
            dm.update_section("housing_plan", current_plan)
            
            st.success("預算評估已完成！")

    st.markdown("---")

    # 房貸規劃
    st.header("房貸規劃評估")
    
    current_plan = dm.get_section("housing_plan") or {}
    loan_amount = current_plan.get('loan_amount', 0)
    
    if loan_amount > 0:
        with st.form("loan_planning_form"):
            col_a, col_b = st.columns(2)
            
            with col_a:
                loan_years = st.selectbox(
                    "貸款年限",
                    [20, 25, 30, 35, 40],
                    index=[20, 25, 30, 35, 40].index(current_plan.get('loan_years', 30))
                )
                
                interest_rate_type = st.radio(
                    "利率類型",
                    ["固定利率", "浮動利率", "混合利率"],
                    index=["固定利率", "浮動利率", "混合利率"].index(current_plan.get('interest_rate_type', '浮動利率'))
                )
                
                if interest_rate_type == "混合利率":
                    fixed_years = st.selectbox("前幾年固定利率", [1, 2, 3, 5], 
                                             index=[1, 2, 3, 5].index(current_plan.get('fixed_years', 2)))
                else:
                    fixed_years = 0
            
            with col_b:
                if interest_rate_type == "固定利率":
                    interest_rate = st.number_input(
                        "固定利率 (%)",
                        min_value=0.0,
                        max_value=10.0,
                        value=current_plan.get('interest_rate', 2.5),
                        step=0.1
                    )
                elif interest_rate_type == "浮動利率":
                    interest_rate = st.number_input(
                        "當前浮動利率 (%)",
                        min_value=0.0,
                        max_value=10.0,
                        value=current_plan.get('interest_rate', 2.0),
                        step=0.1
                    )
                else:  # 混合利率
                    fixed_rate = st.number_input(
                        f"前{fixed_years}年固定利率 (%)",
                        min_value=0.0,
                        max_value=10.0,
                        value=current_plan.get('fixed_rate', 1.8),
                        step=0.1
                    )
                    floating_rate = st.number_input(
                        f"第{fixed_years+1}年後浮動利率 (%)",
                        min_value=0.0,
                        max_value=10.0,
                        value=current_plan.get('floating_rate', 2.2),
                        step=0.1
                    )
                    interest_rate = fixed_rate  # 先用固定利率計算
                
                repayment_method = st.radio(
                    "還款方式",
                    ["本息平均攤還", "本金平均攤還"],
                    index=["本息平均攤還", "本金平均攤還"].index(current_plan.get('repayment_method', '本息平均攤還')),
                    help="本息平均：每月繳款金額固定\n本金平均：每月繳款金額遞減"
                )
            
            if st.form_submit_button("計算房貸方案", use_container_width=True):
                # 計算月付金額
                if repayment_method == "本息平均攤還":
                    monthly_payment = calculate_loan_payment(loan_amount, interest_rate, loan_years)
                    total_interest = calculate_total_interest(loan_amount, interest_rate, loan_years)
                else:  # 本金平均攤還
                    monthly_principal = loan_amount / (loan_years * 12)
                    first_month_interest = loan_amount * (interest_rate / 100 / 12)
                    monthly_payment = monthly_principal + first_month_interest
                    total_interest = loan_amount * (interest_rate / 100) * loan_years / 2
                
                # 計算負擔比例
                affordability_ratio = calculate_affordability_ratio(total_monthly_income, monthly_payment)
                
                # 儲存計算結果
                loan_results = {
                    'loan_years': loan_years,
                    'interest_rate_type': interest_rate_type,
                    'interest_rate': interest_rate,
                    'repayment_method': repayment_method,
                    'monthly_payment': monthly_payment,
                    'total_interest': total_interest,
                    'affordability_ratio': affordability_ratio,
                    'total_payment': loan_amount + total_interest
                }
                
                if interest_rate_type == "混合利率":
                    loan_results.update({
                        'fixed_years': fixed_years,
                        'fixed_rate': fixed_rate,
                        'floating_rate': floating_rate
                    })
                
                # 更新到數據管理器
                current_plan = dm.get_section("housing_plan") or {}
                current_plan.update(loan_results)
                dm.update_