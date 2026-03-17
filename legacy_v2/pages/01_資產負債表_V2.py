# pages/01_資產負債表_V2.py - 使用統一數據管理器版本（已修正）
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date

# 導入數據管理器
try:
    from financekit_data_manager_v2 import get_data_manager, show_data_status, check_data_completeness
except ImportError:
    st.error("無法載入數據管理器，請確保 financekit_data_manager_v2.py 文件存在")
    st.stop()

# 設定頁面
st.set_page_config(
    page_title="資產負債表 - 個人理財規劃系統",
    page_icon="📊",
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
assets_data = dm.get_section("assets")
liabilities_data = dm.get_section("liabilities")
real_estate_info = dm.get_section("real_estate_info") or {}
vehicle_info = dm.get_section("vehicle_info") or {}

# 主標題
st.title("📊 資產負債表管理")
st.markdown("管理和追蹤您的資產與負債狀況")
st.markdown("---")

# 如果基本資料不存在，提示用戶先設定
if not basic_info or not basic_info.get("name"):
    st.warning("⚠️ 建議先完成基本資料設定以獲得更好的體驗")
    if st.button("前往主頁面設定基本資料"):
        st.switch_page("main.py")

# 主要內容區域
col1, col2 = st.columns([1, 1])

with col1:
    st.header("💰 資產管理")
    
    # 資產輸入表單
    with st.form("assets_form"):
        st.subheader("📈 更新資產資料")
        
        # 現金類資產
        st.write("**💵 現金類資產**")
        col_a1, col_a2 = st.columns(2)
        
        with col_a1:
            cash_savings = st.number_input(
                "現金存款",
                min_value=0,
                value=assets_data.get("cash_savings", 0),
                step=10000,
                help="包含活存、定存、外幣存款等"
            )
        
        with col_a2:
            insurance_cash_value = st.number_input(
                "保險現金價值",
                min_value=0,
                value=assets_data.get("insurance_cash_value", 0),
                step=10000,
                help="儲蓄險、投資型保單現金價值"
            )
        
        # 投資類資產
        st.write("**📊 投資類資產**")
        col_b1, col_b2 = st.columns(2)
        
        with col_b1:
            stocks = st.number_input(
                "股票投資",
                min_value=0,
                value=assets_data.get("stocks", 0),
                step=10000,
                help="股票現值，建議定期更新"
            )
            
            mutual_funds = st.number_input(
                "基金投資",
                min_value=0,
                value=assets_data.get("mutual_funds", 0),
                step=10000,
                help="各類基金現值"
            )
        
        with col_b2:
            bonds = st.number_input(
                "債券投資",
                min_value=0,
                value=assets_data.get("bonds", 0),
                step=10000,
                help="政府債券、公司債等"
            )
            
            retirement_accounts = st.number_input(
                "退休帳戶",
                min_value=0,
                value=assets_data.get("retirement_accounts", 0),
                step=10000,
                help="勞退、401K等退休金帳戶"
            )
        
        # 實體資產
        st.write("**🏠 實體資產**")
        col_c1, col_c2 = st.columns(2)
        
        with col_c1:
            real_estate = st.number_input(
                "不動產價值",
                min_value=0,
                value=assets_data.get("real_estate", real_estate_info.get("house_assessment_value", 0)),
                step=50000,
                help="房地產現值估算"
            )
        
        with col_c2:
            other_assets = st.number_input(
                "其他資產",
                min_value=0,
                value=assets_data.get("other_assets", 0),
                step=10000,
                help="珠寶、藝術品、收藏品等"
            )
        
        if st.form_submit_button("💾 更新資產", use_container_width=True, type="primary"):
            # 更新資產資料
            updated_assets = {
                "cash_savings": cash_savings,
                "stocks": stocks,
                "mutual_funds": mutual_funds,
                "bonds": bonds,
                "real_estate": real_estate,
                "insurance_cash_value": insurance_cash_value,
                "retirement_accounts": retirement_accounts,
                "other_assets": other_assets,
                "updated_date": datetime.now().isoformat()
            }
            
            dm.update_section("assets", updated_assets)
            st.success("✅ 資產資料已更新！")
            st.rerun()
    
    st.markdown("---")
    
    # 負債輸入表單
    st.subheader("📉 負債管理")
    
    with st.form("liabilities_form"):
        st.subheader("💳 更新負債資料")
        
        col_d1, col_d2 = st.columns(2)
        
        with col_d1:
            mortgage = st.number_input(
                "房貸餘額",
                min_value=0,
                value=liabilities_data.get("mortgage", 0),
                step=10000,
                help="房屋貸款剩餘本金"
            )
            
            car_loan = st.number_input(
                "車貸餘額",
                min_value=0,
                value=liabilities_data.get("car_loan", 0),
                step=10000,
                help="汽車貸款剩餘本金"
            )
        
        with col_d2:
            credit_card_debt = st.number_input(
                "信用卡債務",
                min_value=0,
                value=liabilities_data.get("credit_card_debt", 0),
                step=5000,
                help="信用卡未繳清餘額"
            )
            
            student_loan = st.number_input(
                "學貸餘額",
                min_value=0,
                value=liabilities_data.get("student_loan", 0),
                step=10000,
                help="學生貸款剩餘本金"
            )
        
        col_e1, col_e2 = st.columns(2)
        
        with col_e1:
            personal_loan = st.number_input(
                "個人信貸",
                min_value=0,
                value=liabilities_data.get("personal_loan", 0),
                step=10000,
                help="個人信用貸款餘額"
            )
        
        with col_e2:
            other_debt = st.number_input(
                "其他債務",
                min_value=0,
                value=liabilities_data.get("other_debt", 0),
                step=10000,
                help="其他各類債務"
            )
        
        if st.form_submit_button("💾 更新負債", use_container_width=True):
            # 更新負債資料
            updated_liabilities = {
                "mortgage": mortgage,
                "car_loan": car_loan,
                "credit_card_debt": credit_card_debt,
                "student_loan": student_loan,
                "personal_loan": personal_loan,
                "other_debt": other_debt,
                "updated_date": datetime.now().isoformat()
            }
            
            dm.update_section("liabilities", updated_liabilities)
            st.success("✅ 負債資料已更新！")
            st.rerun()

with col2:
    st.header("📋 財務狀況總覽")
    
    # 重新獲取最新資料
    current_assets = dm.get_section("assets")
    current_liabilities = dm.get_section("liabilities")
    
    # 計算總額（使用修正後的函數）
    total_assets = calculate_numeric_sum(current_assets)
    total_liabilities = calculate_numeric_sum(current_liabilities)
    net_worth = total_assets - total_liabilities
    
    # 財務指標卡片
    st.subheader("💎 核心指標")
    
    col_metric1, col_metric2 = st.columns(2)
    
    with col_metric1:
        st.metric("總資產", f"NT$ {total_assets:,.0f}")
        st.metric("總負債", f"NT$ {total_liabilities:,.0f}")
    
    with col_metric2:
        if net_worth >= 0:
            st.metric("淨資產", f"NT$ {net_worth:,.0f}", delta=f"+{net_worth:,.0f}")
        else:
            st.metric("淨資產", f"NT$ {net_worth:,.0f}", delta=f"{net_worth:,.0f}")
        
        # 負債比率
        debt_ratio = (total_liabilities / total_assets * 100) if total_assets > 0 else 0
        st.metric("負債比率", f"{debt_ratio:.1f}%")
    
    # 財務健康度評估
    if debt_ratio <= 30:
        st.success("財務狀況健康")
    elif debt_ratio <= 50:
        st.warning("負債比率偏高，需注意")
    else:
        st.error("負債比率過高，建議改善")
    
    # 資產組成圓餅圖
    if total_assets > 0:
        st.subheader("📊 資產組成分析")
        
        asset_labels = []
        asset_values = []
        
        asset_categories = [
            ("現金存款", current_assets.get("cash_savings", 0)),
            ("股票投資", current_assets.get("stocks", 0)),
            ("基金投資", current_assets.get("mutual_funds", 0)),
            ("債券投資", current_assets.get("bonds", 0)),
            ("不動產", current_assets.get("real_estate", 0)),
            ("保險現值", current_assets.get("insurance_cash_value", 0)),
            ("退休帳戶", current_assets.get("retirement_accounts", 0)),
            ("其他資產", current_assets.get("other_assets", 0))
        ]
        
        for label, value in asset_categories:
            if value > 0:
                asset_labels.append(label)
                asset_values.append(value)
        
        if asset_values:
            fig_assets = go.Figure(data=[go.Pie(
                labels=asset_labels,
                values=asset_values,
                hole=0.3,
                textinfo='label+percent',
                marker=dict(colors=px.colors.qualitative.Set3)
            )])
            
            fig_assets.update_layout(
                title="資產配置比例",
                height=400
            )
            st.plotly_chart(fig_assets, use_container_width=True)
    
    # 負債組成分析
    if total_liabilities > 0:
        st.subheader("📉 負債組成分析")
        
        debt_labels = []
        debt_values = []
        
        debt_categories = [
            ("房貸", current_liabilities.get("mortgage", 0)),
            ("車貸", current_liabilities.get("car_loan", 0)),
            ("信用卡債", current_liabilities.get("credit_card_debt", 0)),
            ("學貸", current_liabilities.get("student_loan", 0)),
            ("個人信貸", current_liabilities.get("personal_loan", 0)),
            ("其他債務", current_liabilities.get("other_debt", 0))
        ]
        
        for label, value in debt_categories:
            if value > 0:
                debt_labels.append(label)
                debt_values.append(value)
        
        if debt_values:
            fig_debts = go.Figure(data=[go.Pie(
                labels=debt_labels,
                values=debt_values,
                hole=0.3,
                textinfo='label+percent',
                marker=dict(colors=px.colors.qualitative.Set1)
            )])
            
            fig_debts.update_layout(
                title="負債結構比例",
                height=400
            )
            st.plotly_chart(fig_debts, use_container_width=True)

# 詳細資產負債明細表
st.markdown("---")
st.header("📋 詳細資產負債明細")

col_detail1, col_detail2 = st.columns(2)

with col_detail1:
    st.subheader("💰 資產明細")
    
    if current_assets:
        assets_list = []
        for key, value in current_assets.items():
            if key != "updated_date" and isinstance(value, (int, float)) and value > 0:
                asset_name_map = {
                    "cash_savings": "現金存款",
                    "stocks": "股票投資",
                    "mutual_funds": "基金投資", 
                    "bonds": "債券投資",
                    "real_estate": "不動產",
                    "insurance_cash_value": "保險現值",
                    "retirement_accounts": "退休帳戶",
                    "other_assets": "其他資產"
                }
                
                assets_list.append({
                    "項目": asset_name_map.get(key, key),
                    "金額": f"NT$ {value:,.0f}"
                })
        
        if assets_list:
            assets_df = pd.DataFrame(assets_list)
            st.dataframe(assets_df, use_container_width=True, hide_index=True)
        else:
            st.info("請新增資產資料")
    else:
        st.info("尚未建立資產資料")

with col_detail2:
    st.subheader("📉 負債明細")
    
    if current_liabilities:
        liabilities_list = []
        for key, value in current_liabilities.items():
            if key != "updated_date" and isinstance(value, (int, float)) and value > 0:
                liability_name_map = {
                    "mortgage": "房貸餘額",
                    "car_loan": "車貸餘額", 
                    "credit_card_debt": "信用卡債務",
                    "student_loan": "學貸餘額",
                    "personal_loan": "個人信貸",
                    "other_debt": "其他債務"
                }
                
                liabilities_list.append({
                    "項目": liability_name_map.get(key, key),
                    "金額": f"NT$ {value:,.0f}"
                })
        
        if liabilities_list:
            liabilities_df = pd.DataFrame(liabilities_list)
            st.dataframe(liabilities_df, use_container_width=True, hide_index=True)
        else:
            st.info("無負債資料")
    else:
        st.info("尚未建立負債資料")

# 財務比率分析
st.markdown("---")
st.header("📈 財務比率分析")

if total_assets > 0:
    col_ratio1, col_ratio2, col_ratio3 = st.columns(3)
    
    with col_ratio1:
        st.subheader("💧 流動性比率")
        
        # 計算流動資產
        liquid_assets = (
            current_assets.get("cash_savings", 0) +
            current_assets.get("stocks", 0) * 0.8 +  # 股票打8折
            current_assets.get("mutual_funds", 0) * 0.9 +  # 基金打9折
            current_assets.get("bonds", 0) * 0.95  # 債券打95折
        )
        
        # 計算短期負債（信用卡債務）
        short_term_debt = current_liabilities.get("credit_card_debt", 0)
        
        if short_term_debt > 0:
            liquidity_ratio = liquid_assets / short_term_debt
            st.metric("流動比率", f"{liquidity_ratio:.2f}")
            
            if liquidity_ratio >= 2:
                st.success("流動性充足")
            elif liquidity_ratio >= 1:
                st.warning("流動性普通")
            else:
                st.error("流動性不足")
        else:
            st.success("無短期債務")
    
    with col_ratio2:
        st.subheader("🏠 房貸負擔比")
        
        mortgage = current_liabilities.get("mortgage", 0)
        real_estate = current_assets.get("real_estate", 0)
        
        if real_estate > 0:
            mortgage_ratio = mortgage / real_estate * 100
            st.metric("房貸成數", f"{mortgage_ratio:.1f}%")
            
            if mortgage_ratio <= 70:
                st.success("房貸成數健康")
            elif mortgage_ratio <= 85:
                st.warning("房貸成數偏高")
            else:
                st.error("房貸成數過高")
        else:
            st.info("無房產資料")
    
    with col_ratio3:
        st.subheader("💎 資產品質")
        
        # 計算投資資產占比
        investment_assets = (
            current_assets.get("stocks", 0) +
            current_assets.get("mutual_funds", 0) +
            current_assets.get("bonds", 0)
        )
        
        investment_ratio = investment_assets / total_assets * 100
        st.metric("投資資產占比", f"{investment_ratio:.1f}%")
        
        if investment_ratio >= 30:
            st.success("投資配置積極")
        elif investment_ratio >= 15:
            st.info("投資配置適中")
        else:
            st.warning("投資配置保守")

# 資產建議
st.markdown("---")
st.header("💡 資產配置建議")

if total_assets > 0:
    # 根據年齡給建議
    age = basic_info.get("age", 35)
    
    if age < 30:
        st.info("年輕族群建議：積極投資股票基金60-80%，現金20-30%，債券10-20%")
    elif age < 50:
        st.info("中年族群建議：平衡配置股票基金50-70%，現金20-30%，債券20-30%")
    else:
        st.info("中老年族群建議：保守配置股票基金30-50%，現金30-40%，債券30-50%")
    
    # 現金比例建議
    cash_ratio = current_assets.get("cash_savings", 0) / total_assets * 100
    
    if cash_ratio < 10:
        st.warning("現金比例過低，建議保持10-20%應付緊急需求")
    elif cash_ratio > 50:
        st.warning("現金比例過高，可考慮增加投資以對抗通膨")
    else:
        st.success("現金比例適中")
    
    # 債務建議
    if debt_ratio > 50:
        st.error("負債比率過高，建議：")
        st.write("• 優先償還高利率債務（如信用卡債）")
        st.write("• 考慮債務整合降低利率")
        st.write("• 暫緩非必要投資，專注還債")
    elif debt_ratio > 30:
        st.warning("負債比率偏高，建議控制新增債務")
    else:
        st.success("負債控制良好")

else:
    st.info("請先建立資產資料以獲得個人化建議")

# 資料更新提醒
if current_assets and current_assets.get("updated_date"):
    last_update = datetime.fromisoformat(current_assets["updated_date"])
    days_since_update = (datetime.now() - last_update).days
    
    if days_since_update > 30:
        st.warning(f"資產資料已 {days_since_update} 天未更新，建議定期更新以確保準確性")

# 底部導航
st.markdown("---")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("返回首頁", use_container_width=True):
        st.switch_page("main.py")

with col2:
    if st.button("前往收支分析", use_container_width=True):
        try:
            st.switch_page("pages/02_收入支出表_V2.py")
        except:
            st.info("收支分析頁面尚未建立")

with col3:
    if st.button("前往生活準備金", use_container_width=True):
        try:
            st.switch_page("pages/03_生活準備金_V2.py")
        except:
            st.info("生活準備金頁面尚未建立")