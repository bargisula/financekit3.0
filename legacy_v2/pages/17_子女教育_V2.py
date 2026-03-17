# pages/17_子女教育_V2.py - 使用統一數據管理器版本（已修正）
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, date

# 導入數據管理器
try:
    from financekit_data_manager_v2 import get_data_manager, show_data_status, check_data_completeness
except ImportError:
    st.error("無法載入數據管理器，請確保 financekit_data_manager_v2.py 文件存在")
    st.stop()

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

# 設定頁面
st.set_page_config(
    page_title="子女教育規劃 - 個人理財規劃系統",
    page_icon="🎓",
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
education_planning = dm.get_section("education_planning") or {}

# 主標題
st.title("🎓 子女教育準備金規劃器")
st.markdown("根據您的家庭狀況，規劃子女教育資金需求")
st.markdown("---")

# 教育階段年齡範圍與預設支出
stage_definitions = {
    "幼兒園": (3, 5),
    "小學": (6, 11),
    "國中": (12, 14),
    "高中": (15, 17),
    "大學": (18, 21),
    "研究所": (22, 24)
}

# 預設教育支出（2024年台灣平均）
default_expense_by_age = {
    3: 120000, 4: 120000, 5: 120000,  # 幼兒園
    6: 90000, 7: 90000, 8: 95000, 9: 95000, 10: 95000, 11: 95000,  # 小學
    12: 120000, 13: 120000, 14: 130000,  # 國中
    15: 280000, 16: 280000, 17: 300000,  # 高中
    18: 320000, 19: 320000, 20: 340000, 21: 340000,  # 大學
    22: 360000, 23: 360000  # 研究所
}

# 安全計算月收入和支出
monthly_income = 0
if income_data:
    income_items = ["monthly_salary", "spouse_income", "investment_income", "other_income"]
    for item in income_items:
        value = income_data.get(item, 0)
        if isinstance(value, (int, float)):
            monthly_income += value

monthly_expenses = calculate_numeric_sum(expenses_data)

# 顯示用戶基本資訊摘要
with st.expander("📊 您的家庭狀況摘要（來自基本資料）"):
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        children_count = basic_info.get("children", 0)
        st.metric("子女人數", f"{children_count}人")
    
    with col2:
        st.metric("家庭月收入", f"NT$ {monthly_income:,.0f}")
    
    with col3:
        st.metric("家庭月支出", f"NT$ {monthly_expenses:,.0f}")
    
    with col4:
        monthly_surplus = monthly_income - monthly_expenses
        st.metric("月結餘", f"NT$ {monthly_surplus:,.0f}")

# 主要內容區域
col1, col2 = st.columns([1, 1])

with col1:
    st.header("👨‍👩‍👧‍👦 子女教育設定")
    
    # 教育支出設定（可摺疊）
    with st.expander("📋 教育支出參考表（可自訂）", expanded=False):
        st.info("💡 以下是台灣各教育階段平均支出，您可以根據實際狀況調整")
        
        updated_expenses = {}
        for age, default_amount in default_expense_by_age.items():
            stage_name = ""
            for stage, (start_age, end_age) in stage_definitions.items():
                if start_age <= age <= end_age:
                    stage_name = stage
                    break
            
            current_value = education_planning.get("expense_by_age", {}).get(str(age), default_amount)
            updated_expenses[str(age)] = st.number_input(
                f"{age} 歲支出 ({stage_name})",
                value=int(current_value) if isinstance(current_value, (int, float)) else default_amount,
                step=10000,
                min_value=0,
                key=f"expense_{age}"
            )
        
        if st.button("💾 儲存支出設定", use_container_width=True):
            current_plan = dm.get_section("education_planning") or {}
            current_plan["expense_by_age"] = updated_expenses
            current_plan["updated_date"] = datetime.now().isoformat()
            dm.update_section("education_planning", current_plan)
            st.success("✅ 教育支出設定已儲存！")
    
    # 子女設定
    st.subheader("👶 子女基本資料")
    
    # 從基本資料獲取子女數量
    children_from_basic = basic_info.get("children", 0)
    stored_children = education_planning.get("children_list", [])
    
    # 如果基本資料有子女但教育規劃中沒有，則初始化
    if children_from_basic > 0 and not stored_children:
        stored_children = [{"name": f"小朋友{i+1}", "age": 6} for i in range(children_from_basic)]
    
    num_children = st.number_input(
        "子女數量", 
        min_value=0, 
        max_value=10, 
        value=max(children_from_basic, len(stored_children)),
        help="如果與基本資料不一致，建議先到主頁面更新基本資料"
    )
    
    children = []
    if num_children > 0:
        st.write("📝 請填寫每位子女的詳細資料：")
        
        for i in range(num_children):
            with st.container():
                col_name, col_age = st.columns([2, 1])
                
                # 如果有儲存的資料就使用，否則使用預設值
                default_name = stored_children[i]["name"] if i < len(stored_children) else f"小朋友{i+1}"
                default_age = stored_children[i]["age"] if i < len(stored_children) else 6
                
                with col_name:
                    name = st.text_input(
                        f"子女 {i+1} 姓名", 
                        value=default_name,
                        key=f"child_name_{i}"
                    )
                
                with col_age:
                    age = st.number_input(
                        f"目前年齡", 
                        min_value=0, 
                        max_value=25, 
                        value=int(default_age) if isinstance(default_age, (int, float)) else 6,
                        key=f"child_age_{i}"
                    )
                
                children.append({"name": name, "age": age})
        
        # 儲存子女資料
        if st.button("💾 儲存子女資料", use_container_width=True):
            current_plan = dm.get_section("education_planning") or {}
            current_plan["children_list"] = children
            current_plan["updated_date"] = datetime.now().isoformat()
            dm.update_section("education_planning", current_plan)
            st.success("✅ 子女資料已儲存！")
    
    # 投資參數設定
    st.subheader("💰 教育基金投資設定")
    
    col_invest1, col_invest2 = st.columns(2)
    
    with col_invest1:
        initial_fund = st.number_input(
            "一次性投入金額（NT$）", 
            min_value=0, 
            value=int(education_planning.get("initial_fund", 100000)),
            step=10000
        )
        
        monthly_invest = st.number_input(
            "每月定期投入金額（NT$）", 
            min_value=0, 
            value=int(education_planning.get("monthly_invest", 10000)),
            step=1000
        )
    
    with col_invest2:
        annual_rate = st.slider(
            "預期年化報酬率（%）", 
            min_value=0.0, 
            max_value=15.0, 
            value=float(education_planning.get("annual_rate", 5.0)),
            step=0.1
        ) / 100
        
        st.info(f"💡 建議報酬率參考：\n- 保守型：2-4%（定存、債券）\n- 穩健型：4-6%（平衡基金）\n- 積極型：6-8%（股票基金）")
    
    # 儲存投資設定
    if st.button("💾 儲存投資設定", use_container_width=True):
        current_plan = dm.get_section("education_planning") or {}
        current_plan.update({
            "initial_fund": initial_fund,
            "monthly_invest": monthly_invest,
            "annual_rate": annual_rate * 100,
            "updated_date": datetime.now().isoformat()
        })
        dm.update_section("education_planning", current_plan)
        st.success("✅ 投資設定已儲存！")

with col2:
    st.header("📊 教育資金需求分析")
    
    # 獲取最新的設定資料
    current_plan = dm.get_section("education_planning") or {}
    children_list = current_plan.get("children_list", children if 'children' in locals() else [])
    expense_settings = current_plan.get("expense_by_age", {})
    
    # 使用設定的支出或預設值
    current_expenses = {}
    for age, default_amount in default_expense_by_age.items():
        stored_value = expense_settings.get(str(age), default_amount)
        current_expenses[age] = int(stored_value) if isinstance(stored_value, (int, float)) else default_amount
    
    if children_list:
        # 計算各子女教育階段支出
        st.subheader("📋 各子女教育階段支出分解表")
        
        all_stage_data = []
        total_all_children = 0
        
        for child in children_list:
            age = int(child["age"]) if isinstance(child["age"], (int, float)) else 6
            child_total = 0
            
            for stage, (start_age, end_age) in stage_definitions.items():
                years = [a for a in range(age, 25) if start_age <= a <= end_age]
                subtotal = sum(current_expenses.get(a, 0) for a in years)
                
                if subtotal > 0:  # 只顯示有支出的階段
                    all_stage_data.append({
                        "姓名": child["name"],
                        "教育階段": stage,
                        "年齡範圍": f"{start_age}–{end_age}",
                        "涵蓋年數": len(years),
                        "支出小計": subtotal
                    })
                    child_total += subtotal
            
            # 每個孩子的小計
            if child_total > 0:
                all_stage_data.append({
                    "姓名": child["name"],
                    "教育階段": "小計",
                    "年齡範圍": "",
                    "涵蓋年數": "",
                    "支出小計": child_total
                })
                total_all_children += child_total
        
        # 總計
        if total_all_children > 0:
            all_stage_data.append({
                "姓名": "全部子女",
                "教育階段": "總計",
                "年齡範圍": "",
                "涵蓋年數": "",
                "支出小計": total_all_children
            })
        
        if all_stage_data:
            stage_df = pd.DataFrame(all_stage_data)
            
            # 格式化金額顯示
            stage_df["支出小計(萬元)"] = stage_df["支出小計"].apply(lambda x: f"{x/10000:.1f}" if x > 0 else "")
            display_df = stage_df[["姓名", "教育階段", "年齡範圍", "涵蓋年數", "支出小計(萬元)"]]
            
            st.dataframe(display_df, use_container_width=True)
        
        # 年度支出時程表
        st.subheader("📅 年度教育支出時程表")
        
        max_years = max(25 - int(c["age"]) for c in children_list if isinstance(c["age"], (int, float))) if children_list else 0
        
        if max_years > 0:
            yearly_expense = []
            year_labels = []
            
            for year in range(max_years):
                total_year_expense = 0
                current_year = datetime.now().year + year
                
                for child in children_list:
                    age = int(child["age"]) + year if isinstance(child["age"], (int, float)) else 6 + year
                    if age in current_expenses and age <= 24:
                        total_year_expense += current_expenses[age]
                
                yearly_expense.append(total_year_expense)
                year_labels.append(f"{current_year}年\n(第{year+1}年)")
            
            df_yearly = pd.DataFrame({
                "年度": year_labels,
                "支出總額": yearly_expense,
                "支出總額(萬元)": [f"{x/10000:.1f}" for x in yearly_expense]
            })
            
            st.dataframe(df_yearly[["年度", "支出總額(萬元)"]], use_container_width=True)
            
            # 年度支出趨勢圖
            if len(yearly_expense) > 1:
                fig = px.line(
                    x=range(1, len(yearly_expense) + 1),
                    y=[x/10000 for x in yearly_expense],
                    title="年度教育支出趨勢",
                    labels={"x": "年度", "y": "支出金額(萬元)"}
                )
                fig.update_traces(mode='lines+markers')
                st.plotly_chart(fig, use_container_width=True)
            
            # 教育準備金模擬
            st.subheader("💵 教育準備金累積模擬")
            
            # 獲取投資設定
            initial_fund = int(current_plan.get("initial_fund", 100000))
            monthly_invest = int(current_plan.get("monthly_invest", 10000))
            annual_rate = float(current_plan.get("annual_rate", 5.0)) / 100
            
            if initial_fund > 0 or monthly_invest > 0:
                fund_balance = []
                simulation_data = []
                current_fund = initial_fund
                total_invested = initial_fund
                total_spent = 0
                shortfall_year = None
                
                for year in range(max_years):
                    # 年初投資收益
                    current_fund *= (1 + annual_rate)
                    
                    # 每月定投
                    monthly_return = (1 + annual_rate) ** (1/12) - 1
                    for month in range(12):
                        current_fund += monthly_invest
                        current_fund *= (1 + monthly_return)
                    
                    total_invested += monthly_invest * 12
                    
                    # 年末支出
                    year_expense = yearly_expense[year]
                    current_fund -= year_expense
                    total_spent += year_expense
                    
                    # 記錄數據
                    simulation_data.append({
                        "年度": f"第{year+1}年",
                        "累積投入": total_invested,
                        "累積支出": total_spent,
                        "帳戶餘額": current_fund,
                        "年度支出": year_expense
                    })
                    
                    if current_fund < 0 and shortfall_year is None:
                        shortfall_year = year + 1
                
                df_simulation = pd.DataFrame(simulation_data)
                
                # 格式化顯示
                display_columns = ["年度"]
                for col in ["累積投入", "累積支出", "帳戶餘額", "年度支出"]:
                    df_simulation[f"{col}(萬元)"] = df_simulation[col].apply(lambda x: f"{x/10000:.1f}")
                    display_columns.append(f"{col}(萬元)")
                
                st.dataframe(df_simulation[display_columns], use_container_width=True)
                
                # 資金流向圖
                fig = go.Figure()
                
                years_range = list(range(1, max_years + 1))
                
                fig.add_trace(go.Scatter(
                    x=years_range,
                    y=[x/10000 for x in df_simulation["累積投入"]],
                    mode='lines+markers',
                    name='累積投入',
                    line=dict(color='blue')
                ))
                
                fig.add_trace(go.Scatter(
                    x=years_range,
                    y=[x/10000 for x in df_simulation["累積支出"]],
                    mode='lines+markers',
                    name='累積支出',
                    line=dict(color='red')
                ))
                
                fig.add_trace(go.Scatter(
                    x=years_range,
                    y=[x/10000 for x in df_simulation["帳戶餘額"]],
                    mode='lines+markers',
                    name='帳戶餘額',
                    line=dict(color='green')
                ))
                
                fig.add_hline(y=0, line_dash="dash", line_color="gray", annotation_text="損益平衡線")
                
                fig.update_layout(
                    title="教育準備金模擬分析",
                    xaxis_title="年度",
                    yaxis_title="金額(萬元)",
                    hovermode='x unified'
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # 結果分析
                final_balance = df_simulation.iloc[-1]["帳戶餘額"]
                
                if shortfall_year:
                    st.error(f"⚠️ 第 {shortfall_year} 年開始準備金不足，請考慮調整投資策略")
                    
                    # 建議增加投入
                    suggested_additional = int(abs(min([x for x in df_simulation["帳戶餘額"] if x < 0])) / max_years)
                    st.info(f"💡 建議每月增加投入：NT$ {suggested_additional:,.0f}")
                    
                else:
                    st.success(f"✅ 準備金充足！預計結餘：NT$ {final_balance:,.0f}")
        
        else:
            st.info("請先設定子女資料以進行教育規劃分析")
    
    else:
        st.info("請先在左側設定子女基本資料")

# 教育投資策略建議
st.markdown("---")
st.header("📈 教育投資策略建議")

col_strategy1, col_strategy2 = st.columns(2)

with col_strategy1:
    st.subheader("🎯 投資策略選擇")
    
    if children_list:
        youngest_age = min([int(child["age"]) for child in children_list if isinstance(child["age"], (int, float))])
        years_to_college = max(0, 18 - youngest_age)
        
        if years_to_college > 10:
            st.success("**積極成長策略** 適合您")
            st.write("- 投資期間長，可承受較高風險")
            st.write("- 建議股票型基金比例：60-80%")
            st.write("- 預期年化報酬率：6-8%")
        elif years_to_college > 5:
            st.info("**穩健平衡策略** 適合您")
            st.write("- 平衡風險與報酬")
            st.write("- 建議股債配置：50/50")
            st.write("- 預期年化報酬率：4-6%")
        else:
            st.warning("**保守穩健策略** 適合您")
            st.write("- 即將需要使用資金，降低風險")
            st.write("- 建議債券型基金比例：60-80%")
            st.write("- 預期年化報酬率：2-4%")

with col_strategy2:
    st.subheader("💰 資金管理建議")
    
    if monthly_income > 0:
        current_monthly = int(current_plan.get("monthly_invest", 10000))
        income_ratio = (current_monthly / monthly_income) * 100
        
        st.metric("目前投入比例", f"{income_ratio:.1f}%", f"NT$ {current_monthly:,.0f}/月")
        
        if income_ratio < 10:
            st.success("✅ 投入比例適中，財務負擔不重")
        elif income_ratio < 20:
            st.info("⚠️ 投入比例偏高，請確保不影響日常生活")
        else:
            st.warning("🚨 投入比例過高，建議重新評估")
        
        st.write("**理想投入比例建議：**")
        st.write("- 一般家庭：月收入的5-10%")
        st.write("- 高收入家庭：月收入的10-15%")
        st.write("- 單薪家庭：月收入的3-8%")

# 教育規劃小貼士
with st.expander("💡 教育規劃小貼士"):
    st.markdown("""
    **🎯 規劃原則：**
    - 越早開始越好，複利效應顯著
    - 定期定額投資，分散投資風險
    - 根據子女年齡調整投資策略
    
    **💰 資金來源建議：**
    - 新年紅包、生日禮金
    - 育兒津貼、幼兒園補助
    - 部分年終獎金
    - 日常生活節省的小額資金
    
    **📚 彈性規劃：**
    - 可考慮技職教育路徑
    - 公立vs私立學校差異
    - 國內外升學選擇
    - 獎學金申請準備
    
    **⚠️ 風險控制：**
    - 保留彈性，避免過度投入
    - 分階段調整投資組合
    - 預留緊急資金
    """)

# 底部導航
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("返回退休規劃", use_container_width=True):
        try:
            st.switch_page("pages/16_退休金規劃_V2.py")
        except:
            st.info("退休規劃頁面尚未建立")

with col2:
    if st.button("返回首頁", use_container_width=True):
        st.switch_page("main.py")

with col3:
    if st.button("前往稅務規劃", use_container_width=True):
        try:
            st.switch_page("pages/18_稅務規劃_V2.py")
        except:
            st.info("稅務規劃頁面尚未建立")