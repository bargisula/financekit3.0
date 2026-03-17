# pages/18_稅務規劃_V2.py
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

# 導入數據管理器
try:
    from financekit_data_manager_v2 import get_data_manager, check_data_completeness
except ImportError:
    st.error("無法載入數據管理器")
    st.stop()

def calculate_numeric_sum(data_dict):
    if not data_dict:
        return 0
    total = 0
    for key, value in data_dict.items():
        if key not in ["updated_date"] and isinstance(value, (int, float)):
            total += value
    return total

def calculate_income_tax(income, overseas_income, deps, marital, custom_rates=None):
    """計算綜合所得稅並返回詳細計算過程（含海外所得）"""
    # 使用自定義稅率或預設值
    rates = custom_rates or {
        'exemption_per_person': 92000,
        'standard_deduction_single': 124000,
        'standard_deduction_married': 248000,
        'salary_deduction_max': 207000,
        'overseas_threshold': 1000000,  # 海外所得納入基本稅額門檻
        'basic_tax_exemption': 7800000,  # 基本所得稅額免稅額
        'basic_tax_rate': 0.20,  # 基本稅額稅率
        'tax_brackets': [
            {'max_income': 540000, 'rate': 0.05, 'cumulative_tax': 0},
            {'max_income': 1210000, 'rate': 0.12, 'cumulative_tax': 27000},
            {'max_income': float('inf'), 'rate': 0.20, 'cumulative_tax': 107400}
        ]
    }
    
    # 一般綜合所得稅計算
    # 免稅額計算
    exemption = rates['exemption_per_person']  # 本人
    exemption_breakdown = [f"本人: NT$ {rates['exemption_per_person']:,}"]
    
    if marital == "已婚":
        exemption += rates['exemption_per_person']  # 配偶
        exemption_breakdown.append(f"配偶: NT$ {rates['exemption_per_person']:,}")
    
    if deps > 0:
        dep_exemption = deps * rates['exemption_per_person']
        exemption += dep_exemption  # 扶養親屬
        exemption_breakdown.append(f"扶養親屬 {deps} 人: NT$ {dep_exemption:,}")
    
    # 標準扣除額
    deduction = rates['standard_deduction_married'] if marital == "已婚" else rates['standard_deduction_single']
    salary_deduction = min(income, rates['salary_deduction_max'])
    total_deduction = deduction + salary_deduction
    
    # 應納稅所得額（不含海外所得）
    taxable_income = max(0, income - exemption - total_deduction)
    
    # 累進稅率計算
    regular_tax = 0
    tax_breakdown = []
    remaining_income = taxable_income
    
    for i, bracket in enumerate(rates['tax_brackets']):
        if remaining_income <= 0:
            break
            
        if i == 0:
            taxable_at_rate = min(remaining_income, bracket['max_income'])
        else:
            prev_max = rates['tax_brackets'][i-1]['max_income']
            taxable_at_rate = min(remaining_income, bracket['max_income'] - prev_max)
        
        if taxable_at_rate > 0:
            tax_at_rate = taxable_at_rate * bracket['rate']
            regular_tax += tax_at_rate
            
            if i == 0:
                range_desc = f"NT$ 0 ~ NT$ {bracket['max_income']:,}"
            elif bracket['max_income'] == float('inf'):
                range_desc = f"NT$ {rates['tax_brackets'][i-1]['max_income']:,} 以上"
            else:
                range_desc = f"NT$ {rates['tax_brackets'][i-1]['max_income']:,} ~ NT$ {bracket['max_income']:,}"
            
            tax_breakdown.append({
                'range': range_desc,
                'rate': f"{bracket['rate']*100:.0f}%",
                'taxable_amount': taxable_at_rate,
                'tax_amount': tax_at_rate
            })
        
        remaining_income -= taxable_at_rate
    
    # 海外所得與基本稅額計算
    basic_tax = 0
    overseas_included = 0
    final_tax = regular_tax
    
    if overseas_income > rates['overseas_threshold']:
        # 基本所得額 = 綜合所得淨額 + 海外所得
        basic_income = taxable_income + overseas_income
        
        if basic_income > rates['basic_tax_exemption']:
            # 基本稅額 = (基本所得額 - 免稅額) × 稅率
            basic_tax = (basic_income - rates['basic_tax_exemption']) * rates['basic_tax_rate']
            overseas_included = overseas_income
            
            # 最終稅額取較高者
            final_tax = max(regular_tax, basic_tax)
    
    return {
        'income': income,
        'overseas_income': overseas_income,
        'overseas_included': overseas_included,
        'exemption': exemption,
        'exemption_breakdown': exemption_breakdown,
        'standard_deduction': deduction,
        'salary_deduction': salary_deduction,
        'total_deduction': total_deduction,
        'taxable_income': taxable_income,
        'regular_tax': regular_tax,
        'basic_tax': basic_tax,
        'final_tax': final_tax,
        'tax_breakdown': tax_breakdown
    }

def calculate_land_tax(land_value, usage_type="自用住宅", custom_rates=None):
    """計算地價稅"""
    rates = custom_rates or {
        '自用住宅': 0.002,      # 0.2%
        '一般用地': 0.010,      # 1.0%
        '工業用地': 0.010,      # 1.0%
        '商業用地': 0.015       # 1.5%
    }
    
    rate = rates.get(usage_type, 0.010)
    tax = land_value * rate
    
    return {
        'land_value': land_value,
        'usage_type': usage_type,
        'rate': rate,
        'tax': tax
    }

def calculate_capital_gains_tax(original_price, sale_price, holding_years, property_type="自用住宅", custom_rates=None):
    """計算土地增值稅"""
    rates = custom_rates or {
        '自用住宅': [0.10, 0.15, 0.20],  # 一生一次、一生一屋優惠稅率
        '一般土地': [0.20, 0.30, 0.40]   # 一般稅率
    }
    
    # 計算增值總額
    capital_gain = max(0, sale_price - original_price)
    
    if capital_gain == 0:
        return {
            'original_price': original_price,
            'sale_price': sale_price,
            'capital_gain': 0,
            'holding_years': holding_years,
            'property_type': property_type,
            'applicable_rate': 0,
            'tax': 0
        }
    
    # 計算增值倍數
    if original_price > 0:
        gain_multiple = capital_gain / original_price
    else:
        gain_multiple = float('inf')
    
    # 決定適用稅率
    applicable_rates = rates.get(property_type, rates['一般土地'])
    
    if gain_multiple <= 1.0:  # 增值1倍以下
        rate = applicable_rates[0]
        rate_desc = "增值1倍以下"
    elif gain_multiple <= 2.0:  # 增值1-2倍
        rate = applicable_rates[1]
        rate_desc = "增值1-2倍"
    else:  # 增值2倍以上
        rate = applicable_rates[2]
        rate_desc = "增值2倍以上"
    
    # 長期持有減徵（持有超過20年每年減徵1%，最多減徵20%）
    reduction_rate = 0
    if holding_years > 20:
        reduction_rate = min(0.20, (holding_years - 20) * 0.01)
    
    # 計算稅額
    base_tax = capital_gain * rate
    actual_tax = base_tax * (1 - reduction_rate)
    
    return {
        'original_price': original_price,
        'sale_price': sale_price,
        'capital_gain': capital_gain,
        'gain_multiple': gain_multiple,
        'holding_years': holding_years,
        'property_type': property_type,
        'applicable_rate': rate,
        'rate_description': rate_desc,
        'reduction_rate': reduction_rate,
        'base_tax': base_tax,
        'actual_tax': actual_tax
    }

def calculate_house_tax(house_value, custom_rate=None):
    """計算房屋稅"""
    rate = custom_rate or 0.012  # 自用住宅稅率 1.2%
    tax = house_value * rate
    return {
        'house_value': house_value,
        'rate': rate,
        'tax': tax
    }

def calculate_car_tax(engine_cc, custom_rates=None):
    """計算汽車牌照稅"""
    rates = custom_rates or [
        {'max_cc': 1200, 'tax': 4320},
        {'max_cc': 1800, 'tax': 7120},
        {'max_cc': float('inf'), 'tax': 15210}
    ]
    
    tax = 0
    rate_desc = ""
    
    for rate_info in rates:
        if engine_cc <= rate_info['max_cc']:
            tax = rate_info['tax']
            if rate_info['max_cc'] == float('inf'):
                rate_desc = f"超過 {rates[-2]['max_cc']} cc"
            else:
                prev_max = 0 if rates.index(rate_info) == 0 else rates[rates.index(rate_info)-1]['max_cc']
                rate_desc = f"{prev_max + 1} ~ {rate_info['max_cc']} cc" if prev_max > 0 else f"0 ~ {rate_info['max_cc']} cc"
            break
    
    return {
        'engine_cc': engine_cc,
        'rate_desc': rate_desc,
        'tax': tax
    }

st.set_page_config(
    page_title="稅務規劃",
    page_icon="🧮",
    layout="wide"
)

dm = get_data_manager()

if not check_data_completeness(dm):
    st.error("請先完成基本資料設定")
    if st.button("前往主頁面"):
        st.switch_page("main.py")
    st.stop()

# 獲取數據
basic_info = dm.get_section("basic_info")
income_data = dm.get_section("income") 
real_estate_info = dm.get_section("real_estate_info") or {}
vehicle_info = dm.get_section("vehicle_info") or {}
tax_planning = dm.get_section("tax_planning") or {}

# 計算收入
annual_salary = income_data.get("annual_salary", 0) if income_data else 0
bonus_annual = income_data.get("bonus_annual", 0) if income_data else 0

annual_salary = annual_salary if isinstance(annual_salary, (int, float)) else 0
bonus_annual = bonus_annual if isinstance(bonus_annual, (int, float)) else 0

total_annual_income = annual_salary + bonus_annual

st.title("🧮 稅務規劃")
st.markdown("---")

# 側邊欄放置稅率設定
with st.sidebar:
    st.header("📊 稅率參數設定")
    st.markdown("*可自定義稅率進行試算*")
    
    with st.expander("綜合所得稅參數"):
        exemption_per_person = st.number_input("每人免稅額 (元)", value=92000, min_value=0, step=1000)
        standard_deduction_single = st.number_input("單身標準扣除額 (元)", value=124000, min_value=0, step=1000)
        standard_deduction_married = st.number_input("已婚標準扣除額 (元)", value=248000, min_value=0, step=1000)
        salary_deduction_max = st.number_input("薪資所得特別扣除額上限 (元)", value=207000, min_value=0, step=1000)
        overseas_threshold = st.number_input("海外所得納入基本稅額門檻 (元)", value=1000000, min_value=0, step=100000)
        basic_tax_exemption = st.number_input("基本所得稅額免稅額 (元)", value=7800000, min_value=0, step=100000)
        basic_tax_rate = st.slider("基本稅額稅率 (%)", min_value=0.0, max_value=30.0, value=20.0, step=0.1) / 100
        
        st.write("**累進稅率設定**")
        tax_rate_1 = st.slider("第一級稅率 (0~54萬)", min_value=0.0, max_value=20.0, value=5.0, step=0.1) / 100
        tax_rate_2 = st.slider("第二級稅率 (54~121萬)", min_value=0.0, max_value=30.0, value=12.0, step=0.1) / 100
        tax_rate_3 = st.slider("第三級稅率 (121萬以上)", min_value=0.0, max_value=50.0, value=20.0, step=0.1) / 100
    
    with st.expander("房屋稅參數"):
        house_tax_rate = st.slider("房屋稅率 (%)", min_value=0.0, max_value=5.0, value=1.2, step=0.1) / 100
    
    with st.expander("地價稅參數"):
        land_tax_self_use = st.slider("自用住宅地價稅率 (%)", min_value=0.0, max_value=2.0, value=0.2, step=0.1) / 100
        land_tax_general = st.slider("一般用地地價稅率 (%)", min_value=0.0, max_value=3.0, value=1.0, step=0.1) / 100
        land_tax_commercial = st.slider("商業用地地價稅率 (%)", min_value=0.0, max_value=5.0, value=1.5, step=0.1) / 100
    
    with st.expander("土地增值稅參數"):
        st.write("**自用住宅優惠稅率**")
        self_use_rate_1 = st.slider("自用住宅-增值1倍以下 (%)", min_value=0.0, max_value=20.0, value=10.0, step=0.1) / 100
        self_use_rate_2 = st.slider("自用住宅-增值1-2倍 (%)", min_value=0.0, max_value=25.0, value=15.0, step=0.1) / 100
        self_use_rate_3 = st.slider("自用住宅-增值2倍以上 (%)", min_value=0.0, max_value=30.0, value=20.0, step=0.1) / 100
        
        st.write("**一般土地稅率**")
        general_rate_1 = st.slider("一般土地-增值1倍以下 (%)", min_value=0.0, max_value=30.0, value=20.0, step=0.1) / 100
        general_rate_2 = st.slider("一般土地-增值1-2倍 (%)", min_value=0.0, max_value=40.0, value=30.0, step=0.1) / 100
        general_rate_3 = st.slider("一般土地-增值2倍以上 (%)", min_value=0.0, max_value=50.0, value=40.0, step=0.1) / 100
    
    with st.expander("汽車牌照稅參數"):
        car_tax_1200 = st.number_input("1200cc以下稅額 (元)", value=4320, min_value=0, step=100)
        car_tax_1800 = st.number_input("1201~1800cc稅額 (元)", value=7120, min_value=0, step=100)
        car_tax_above = st.number_input("1801cc以上稅額 (元)", value=15210, min_value=0, step=100)

# 主要內容
col1, col2 = st.columns([1, 1])

with col1:
    st.header("📝 基本資料輸入")
    
    with st.form("tax_form"):
        st.subheader("💰 收入資料")
        annual_income = st.number_input(
            "國內年收入 (萬元)",
            min_value=0.0,
            value=float(total_annual_income / 10000),
            step=1.0
        )
        
        overseas_income = st.number_input(
            "海外所得 (萬元)",
            min_value=0.0,
            value=0.0,
            step=1.0,
            help="包含海外投資收益、海外薪資等"
        )
        
        dependents = st.number_input(
            "扶養人數",
            min_value=0,
            value=basic_info.get("dependents", 0)
        )
        
        marital_status = st.selectbox(
            "婚姻狀況",
            ["單身", "已婚"],
            index=0
        )
        
        st.subheader("🏠 不動產資料")
        house_value = st.number_input(
            "房屋評定現值 (萬元)",
            min_value=0.0,
            value=0.0
        )
        
        land_value = st.number_input(
            "土地公告現值 (萬元)",
            min_value=0.0,
            value=0.0
        )
        
        land_usage = st.selectbox(
            "土地使用分區",
            ["自用住宅", "一般用地", "工業用地", "商業用地"]
        )
        
        # 土地增值稅試算區塊
        st.subheader("📈 土地增值稅試算")
        calculate_capital_gains = st.checkbox("計算土地增值稅")
        
        land_original_price = 0
        land_sale_price = 0
        land_holding_years = 0
        land_property_type = "自用住宅"
        
        if calculate_capital_gains:
            land_original_price = st.number_input(
                "土地取得成本 (萬元)",
                min_value=0.0,
                value=0.0
            )
            
            land_sale_price = st.number_input(
                "土地出售價格 (萬元)",
                min_value=0.0,
                value=0.0
            )
            
            land_holding_years = st.number_input(
                "持有年數",
                min_value=0,
                value=0
            )
            
            land_property_type = st.selectbox(
                "土地類型",
                ["自用住宅", "一般土地"]
            )
        
        st.subheader("🚗 車輛資料")
        car_engine = st.number_input(
            "汽車排氣量 (cc)",
            min_value=0,
            value=0
        )
        
        submitted = st.form_submit_button("💰 計算稅負", use_container_width=True)
        
        if submitted:
            tax_data = {
                "annual_income": annual_income * 10000,
                "overseas_income": overseas_income * 10000,
                "dependents": dependents,
                "marital_status": marital_status,
                "house_value": house_value * 10000,
                "land_value": land_value * 10000,
                "land_usage": land_usage,
                "calculate_capital_gains": calculate_capital_gains,
                "land_original_price": land_original_price * 10000,
                "land_sale_price": land_sale_price * 10000,
                "land_holding_years": land_holding_years,
                "land_property_type": land_property_type,
                "car_engine": car_engine,
                "updated_date": datetime.now().isoformat()
            }
            dm.update_section("tax_planning", tax_data)
            st.success("✅ 資料已儲存")

with col2:
    st.header("📊 稅負試算結果")
    
    current_tax_data = dm.get_section("tax_planning") or {}
    
    if current_tax_data and current_tax_data.get("annual_income", 0) > 0:
        # 自定義稅率參數
        custom_income_rates = {
            'exemption_per_person': exemption_per_person,
            'standard_deduction_single': standard_deduction_single,
            'standard_deduction_married': standard_deduction_married,
            'salary_deduction_max': salary_deduction_max,
            'overseas_threshold': overseas_threshold,
            'basic_tax_exemption': basic_tax_exemption,
            'basic_tax_rate': basic_tax_rate,
            'tax_brackets': [
                {'max_income': 540000, 'rate': tax_rate_1, 'cumulative_tax': 0},
                {'max_income': 1210000, 'rate': tax_rate_2, 'cumulative_tax': 540000 * tax_rate_1},
                {'max_income': float('inf'), 'rate': tax_rate_3, 'cumulative_tax': 540000 * tax_rate_1 + 670000 * tax_rate_2}
            ]
        }
        
        custom_land_rates = {
            '自用住宅': land_tax_self_use,
            '一般用地': land_tax_general,
            '工業用地': land_tax_general,
            '商業用地': land_tax_commercial
        }
        
        custom_capital_gains_rates = {
            '自用住宅': [self_use_rate_1, self_use_rate_2, self_use_rate_3],
            '一般土地': [general_rate_1, general_rate_2, general_rate_3]
        }
        
        custom_car_rates = [
            {'max_cc': 1200, 'tax': car_tax_1200},
            {'max_cc': 1800, 'tax': car_tax_1800},
            {'max_cc': float('inf'), 'tax': car_tax_above}
        ]
        
        # 計算各種稅負
        income_amount = current_tax_data["annual_income"]
        overseas_amount = current_tax_data.get("overseas_income", 0)
        deps = current_tax_data.get("dependents", 0)
        marital = current_tax_data.get("marital_status", "單身")
        
        # 綜合所得稅計算（含海外所得）
        income_tax_result = calculate_income_tax(income_amount, overseas_amount, deps, marital, custom_income_rates)
    
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["💼 綜合所得稅", "🏠 房屋稅", "🌍 地價稅", "📈 土地增值稅", "🚗 汽車牌照稅"])
    
    with tab1:
        st.subheader("綜合所得稅計算明細（含海外所得）")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**基本資料**")
            st.write(f"• 國內年收入: NT$ {income_tax_result['income']:,}")
            if income_tax_result['overseas_income'] > 0:
                st.write(f"• 海外所得: NT$ {income_tax_result['overseas_income']:,}")
            st.write(f"• 婚姻狀況: {marital}")
            st.write(f"• 扶養人數: {deps} 人")
            
            st.write("**免稅額明細**")
            for item in income_tax_result['exemption_breakdown']:
                st.write(f"• {item}")
            st.write(f"• **免稅額小計: NT$ {income_tax_result['exemption']:,}**")
            
            st.write("**扣除額明細**")
            st.write(f"• 標準扣除額: NT$ {income_tax_result['standard_deduction']:,}")
            st.write(f"• 薪資所得特別扣除額: NT$ {income_tax_result['salary_deduction']:,}")
            st.write(f"• **扣除額小計: NT$ {income_tax_result['total_deduction']:,}**")
        
        with col2:
            st.write("**一般稅額計算**")
            st.code(f"""
國內年收入: NT$ {income_tax_result['income']:,}
－ 免稅額: NT$ {income_tax_result['exemption']:,}
－ 扣除額: NT$ {income_tax_result['total_deduction']:,}
＝ 應納稅所得額: NT$ {income_tax_result['taxable_income']:,}
            """)
            
            st.write("**累進稅率計算明細**")
            if income_tax_result['tax_breakdown']:
                total_tax_check = 0
                for breakdown in income_tax_result['tax_breakdown']:
                    st.write(f"• {breakdown['range']}")
                    st.write(f"  稅率 {breakdown['rate']}: NT$ {breakdown['taxable_amount']:,} × {breakdown['rate']} = NT$ {breakdown['tax_amount']:,.0f}")
                    total_tax_check += breakdown['tax_amount']
                st.write(f"• **一般稅額: NT$ {total_tax_check:,.0f}**")
            else:
                st.write("• 應納稅所得額為 0，無須繳稅")
            
            # 海外所得與基本稅額
            if income_tax_result['overseas_income'] > 0:
                st.write("**海外所得與基本稅額**")
                if income_tax_result['overseas_income'] > overseas_threshold:
                    basic_income = income_tax_result['taxable_income'] + income_tax_result['overseas_income']
                    st.code(f"""
基本所得額計算:
綜合所得淨額: NT$ {income_tax_result['taxable_income']:,}
＋ 海外所得: NT$ {income_tax_result['overseas_income']:,}
＝ 基本所得額: NT$ {basic_income:,}

基本稅額計算:
(基本所得額 NT$ {basic_income:,} － 免稅額 NT$ {basic_tax_exemption:,}) 
× 稅率 {basic_tax_rate*100:.0f}%
＝ 基本稅額: NT$ {income_tax_result['basic_tax']:,.0f}

最終稅額: MAX(一般稅額, 基本稅額)
＝ NT$ {income_tax_result['final_tax']:,.0f}
                    """)
                else:
                    st.write(f"• 海外所得 NT$ {income_tax_result['overseas_income']:,} 未達門檻 NT$ {overseas_threshold:,}")
                    st.write("• 無須計算基本稅額")
    
    with tab2:
        house_val = current_tax_data.get("house_value", 0)
        if house_val > 0:
            house_tax_result = calculate_house_tax(house_val, house_tax_rate)
            
            st.subheader("房屋稅計算明細")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**基本資料**")
                st.write(f"• 房屋評定現值: NT$ {house_tax_result['house_value']:,}")
                st.write(f"• 適用稅率: {house_tax_result['rate']*100:.1f}% (自用住宅)")
            
            with col2:
                st.write("**稅額計算**")
                st.code(f"""
房屋評定現值: NT$ {house_tax_result['house_value']:,}
× 稅率: {house_tax_result['rate']*100:.1f}%
＝ 房屋稅: NT$ {house_tax_result['tax']:,.0f}
                """)
        else:
            st.info("未填寫房屋資料，無房屋稅")
    
    with tab3:
        land_val = current_tax_data.get("land_value", 0)
        if land_val > 0:
            custom_land_rates = {
                '自用住宅': land_tax_self_use,
                '一般用地': land_tax_general,
                '工業用地': land_tax_general,
                '商業用地': land_tax_commercial
            }
            
            land_usage_type = current_tax_data.get("land_usage", "自用住宅")
            land_tax_result = calculate_land_tax(land_val, land_usage_type, custom_land_rates)
            
            st.subheader("地價稅計算明細")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**基本資料**")
                st.write(f"• 土地公告現值: NT$ {land_tax_result['land_value']:,}")
                st.write(f"• 使用分區: {land_tax_result['usage_type']}")
                st.write(f"• 適用稅率: {land_tax_result['rate']*100:.1f}%")
            
            with col2:
                st.write("**稅額計算**")
                st.code(f"""
土地公告現值: NT$ {land_tax_result['land_value']:,}
× 稅率: {land_tax_result['rate']*100:.1f}%
＝ 地價稅: NT$ {land_tax_result['tax']:,.0f}
                """)
                
                st.write("**各類用地稅率**")
                st.write(f"• 自用住宅: {land_tax_self_use*100:.1f}%")
                st.write(f"• 一般用地: {land_tax_general*100:.1f}%")
                st.write(f"• 商業用地: {land_tax_commercial*100:.1f}%")
        else:
            st.info("未填寫土地資料，無地價稅")
    
    with tab4:
        if current_tax_data.get("calculate_capital_gains", False):
            original_price = current_tax_data.get("land_original_price", 0)
            sale_price = current_tax_data.get("land_sale_price", 0)
            holding_years = current_tax_data.get("land_holding_years", 0)
            property_type = current_tax_data.get("land_property_type", "自用住宅")
            
            if original_price > 0 and sale_price > 0:
                custom_capital_gains_rates = {
                    '自用住宅': [self_use_rate_1, self_use_rate_2, self_use_rate_3],
                    '一般土地': [general_rate_1, general_rate_2, general_rate_3]
                }
                
                capital_gains_result = calculate_capital_gains_tax(
                    original_price, sale_price, holding_years, property_type, custom_capital_gains_rates
                )
                
                st.subheader("土地增值稅計算明細")
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**基本資料**")
                    st.write(f"• 取得成本: NT$ {capital_gains_result['original_price']:,}")
                    st.write(f"• 出售價格: NT$ {capital_gains_result['sale_price']:,}")
                    st.write(f"• 增值總額: NT$ {capital_gains_result['capital_gain']:,}")
                    st.write(f"• 增值倍數: {capital_gains_result['gain_multiple']:.2f} 倍")
                    st.write(f"• 持有年數: {capital_gains_result['holding_years']} 年")
                    st.write(f"• 土地類型: {capital_gains_result['property_type']}")
                    st.write(f"• 適用級距: {capital_gains_result['rate_description']}")
                    st.write(f"• 基本稅率: {capital_gains_result['applicable_rate']*100:.0f}%")
                    if capital_gains_result['reduction_rate'] > 0:
                        st.write(f"• 長期持有減徵: {capital_gains_result['reduction_rate']*100:.0f}%")
                
                with col2:
                    st.write("**稅額計算**")
                    if capital_gains_result['capital_gain'] > 0:
                        st.code(f"""
增值總額: NT$ {capital_gains_result['capital_gain']:,}
× 基本稅率: {capital_gains_result['applicable_rate']*100:.0f}%
＝ 基本稅額: NT$ {capital_gains_result['base_tax']:,.0f}

長期持有減徵: {capital_gains_result['reduction_rate']*100:.0f}%
實際稅額: NT$ {capital_gains_result['base_tax']:,.0f} × {(1-capital_gains_result['reduction_rate'])*100:.0f}%
＝ 土地增值稅: NT$ {capital_gains_result['actual_tax']:,.0f}
                        """)
                    else:
                        st.write("無增值，免徵土地增值稅")
                    
                    st.write("**稅率級距表**")
                    if property_type == "自用住宅":
                        st.write(f"• 增值1倍以下: {self_use_rate_1*100:.0f}%")
                        st.write(f"• 增值1-2倍: {self_use_rate_2*100:.0f}%")
                        st.write(f"• 增值2倍以上: {self_use_rate_3*100:.0f}%")
                    else:
                        st.write(f"• 增值1倍以下: {general_rate_1*100:.0f}%")
                        st.write(f"• 增值1-2倍: {general_rate_2*100:.0f}%")
                        st.write(f"• 增值2倍以上: {general_rate_3*100:.0f}%")
            else:
                st.info("請填寫完整的土地取得成本和出售價格")
        else:
            st.info("未勾選計算土地增值稅，或未填寫相關資料")
    
    with tab5:
        engine = current_tax_data.get("car_engine", 0)
        if engine > 0:
            custom_car_rates = [
                {'max_cc': 1200, 'tax': car_tax_1200},
                {'max_cc': 1800, 'tax': car_tax_1800},
                {'max_cc': float('inf'), 'tax': car_tax_above}
            ]
            
            car_tax_result = calculate_car_tax(engine, custom_car_rates)
            
            st.subheader("汽車牌照稅計算明細")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**基本資料**")
                st.write(f"• 汽車排氣量: {car_tax_result['engine_cc']:,} cc")
                st.write(f"• 適用級距: {car_tax_result['rate_desc']}")
            
            with col2:
                st.write("**稅額計算**")
                st.write(f"根據排氣量級距 {car_tax_result['rate_desc']}")
                st.write(f"**汽車牌照稅: NT$ {car_tax_result['tax']:,}**")
                
                st.write("**各級距稅額表**")
                st.write(f"• 0 ~ 1,200 cc: NT$ {car_tax_1200:,}")
                st.write(f"• 1,201 ~ 1,800 cc: NT$ {car_tax_1800:,}")
                st.write(f"• 1,801 cc 以上: NT$ {car_tax_above:,}")
        else:
            st.info("未填寫汽車資料，無汽車牌照稅")

else:
    st.info("請先填寫基本資料進行試算")

# 稅負分析圖表
st.markdown("---")
st.header("📈 稅負分析")

current_tax_data = dm.get_section("tax_planning") or {}
if current_tax_data and current_tax_data.get("annual_income", 0) > 0:
    # 收集所有稅負資料
    tax_items = []
    tax_amounts = []
    
    # 綜合所得稅
    if income_tax_result['final_tax'] > 0:
        tax_items.append("綜合所得稅")
        tax_amounts.append(income_tax_result['final_tax'])
    
    # 房屋稅
    house_val = current_tax_data.get("house_value", 0)
    if house_val > 0:
        house_tax_result = calculate_house_tax(house_val, house_tax_rate)
        tax_items.append("房屋稅")
        tax_amounts.append(house_tax_result['tax'])
    
    # 地價稅
    land_val = current_tax_data.get("land_value", 0)
    if land_val > 0:
        custom_land_rates = {
            '自用住宅': land_tax_self_use,
            '一般用地': land_tax_general,
            '工業用地': land_tax_general,
            '商業用地': land_tax_commercial
        }
        land_usage_type = current_tax_data.get("land_usage", "自用住宅")
        land_tax_result = calculate_land_tax(land_val, land_usage_type, custom_land_rates)
        tax_items.append("地價稅")
        tax_amounts.append(land_tax_result['tax'])
    
    # 土地增值稅
    if current_tax_data.get("calculate_capital_gains", False):
        original_price = current_tax_data.get("land_original_price", 0)
        sale_price = current_tax_data.get("land_sale_price", 0)
        holding_years = current_tax_data.get("land_holding_years", 0)
        property_type = current_tax_data.get("land_property_type", "自用住宅")
        
        if original_price > 0 and sale_price > 0:
            custom_capital_gains_rates = {
                '自用住宅': [self_use_rate_1, self_use_rate_2, self_use_rate_3],
                '一般土地': [general_rate_1, general_rate_2, general_rate_3]
            }
            capital_gains_result = calculate_capital_gains_tax(
                original_price, sale_price, holding_years, property_type, custom_capital_gains_rates
            )
            if capital_gains_result['actual_tax'] > 0:
                tax_items.append("土地增值稅")
                tax_amounts.append(capital_gains_result['actual_tax'])
    
    # 汽車牌照稅
    engine = current_tax_data.get("car_engine", 0)
    if engine > 0:
        custom_car_rates = [
            {'max_cc': 1200, 'tax': car_tax_1200},
            {'max_cc': 1800, 'tax': car_tax_1800},
            {'max_cc': float('inf'), 'tax': car_tax_above}
        ]
        car_tax_result = calculate_car_tax(engine, custom_car_rates)
        tax_items.append("汽車牌照稅")
        tax_amounts.append(car_tax_result['tax'])
    
    if tax_items:
        # 創建圓餅圖
        col1, col2 = st.columns(2)
        
        with col1:
            df_tax = pd.DataFrame({
                '稅種': tax_items,
                '稅額': tax_amounts
            })
            
            fig = px.pie(df_tax, values='稅額', names='稅種', title='稅負結構分析')
            fig.update_traces(textposition='inside', textinfo='percent+label')
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.write("**稅負明細表**")
            for i, (item, amount) in enumerate(zip(tax_items, tax_amounts)):
                percentage = amount / sum(tax_amounts) * 100
                st.write(f"• {item}: NT$ {amount:,.0f} ({percentage:.1f}%)")
            
            st.write(f"**總計: NT$ {sum(tax_amounts):,.0f}**")
            
            total_income = current_tax_data["annual_income"] + current_tax_data.get("overseas_income", 0)
            if total_income > 0:
                overall_rate = sum(tax_amounts) / total_income * 100
                st.write(f"**整體稅負率: {overall_rate:.2f}%**")

st.markdown("---")
st.warning("⚠️ 此試算僅供參考，實際稅負請以國稅局核定為準。")

# 稅務建議
if current_tax_data and current_tax_data.get("annual_income", 0) > 0:
    st.header("💡 稅務建議")
    
    suggestions = []
    
    # 海外所得建議
    overseas_amount = current_tax_data.get("overseas_income", 0)
    if overseas_amount > overseas_threshold:
        suggestions.append("🌍 您有海外所得需併入基本稅額計算，建議諮詢稅務專家進行合理的稅務規劃。")
    
    # 土地增值稅建議
    if current_tax_data.get("calculate_capital_gains", False):
        holding_years = current_tax_data.get("land_holding_years", 0)
        if holding_years > 20:
            suggestions.append("📈 您的土地持有超過20年，享有長期持有減徵優惠，這是很好的節稅策略。")
        elif holding_years < 20 and holding_years > 0:
            years_to_reduce = 20 - holding_years
            suggestions.append(f"📈 再持有 {years_to_reduce} 年可享長期持有減徵優惠，每年可減徵1%，最多減徵20%。")
    
    # 房屋稅建議
    house_val = current_tax_data.get("house_value", 0)
    if house_val > 0:
        suggestions.append("🏠 確認房屋使用為自用住宅，可享較優惠的1.2%稅率。")
    
    # 地價稅建議
    land_val = current_tax_data.get("land_value", 0)
    if land_val > 0:
        land_usage_type = current_tax_data.get("land_usage", "自用住宅")
        if land_usage_type != "自用住宅":
            suggestions.append("🌍 如土地為自用住宅，記得申請自用住宅優惠稅率0.2%。")
    
    # 扶養建議
    deps = current_tax_data.get("dependents", 0)
    total_income = current_tax_data["annual_income"] + overseas_amount
    if total_income > 1000000 and deps == 0:
        suggestions.append("👨‍👩‍👧‍👦 高收入族群可考慮合法扶養直系親屬，每人可節省免稅額。")
    
    if suggestions:
        for suggestion in suggestions:
            st.info(suggestion)
    else:
        st.success("✅ 目前稅務結構合理，建議定期檢視稅務規劃。")

st.markdown("---")

# 底部導航
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("🏠 返回首頁", use_container_width=True):
        st.switch_page("main.py")
with col2:
    if st.button("💾 匯出報告", use_container_width=True):
        st.info("匯出功能開發中...")
with col3:
    if st.button("📱 稅務計算器", use_container_width=True):
        st.info("進階計算器功能開發中...") custom_income_rates)
        
        # 顯示綜合所得稅結果
        st.subheader("💼 綜合所得稅")
        if overseas_amount > 0:
            col_tax1, col_tax2 = st.columns(2)
            with col_tax1:
                st.metric("一般稅額", f"NT$ {income_tax_result['regular_tax']:,.0f}")
            with col_tax2:
                st.metric("基本稅額", f"NT$ {income_tax_result['basic_tax']:,.0f}")
        
        st.metric("**應納稅額**", f"**NT$ {income_tax_result['final_tax']:,.0f}**")
        
        # 房屋稅計算
        house_val = current_tax_data.get("house_value", 0)
        house_tax_result = None
        if house_val > 0:
            house_tax_result = calculate_house_tax(house_val, house_tax_rate)
            st.metric("🏠 房屋稅", f"NT$ {house_tax_result['tax']:,.0f}")
        
        # 地價稅計算
        land_val = current_tax_data.get("land_value", 0)
        land_tax_result = None
        if land_val > 0:
            land_usage_type = current_tax_data.get("land_usage", "自用住宅")
            land_tax_result = calculate_land_tax(land_val, land_usage_type, custom_land_rates)
            st.metric("🌍 地價稅", f"NT$ {land_tax_result['tax']:,.0f}")
        
        # 土地增值稅計算
        capital_gains_result = None
        if current_tax_data.get("calculate_capital_gains", False):
            original_price = current_tax_data.get("land_original_price", 0)
            sale_price = current_tax_data.get("land_sale_price", 0)
            holding_years = current_tax_data.get("land_holding_years", 0)
            property_type = current_tax_data.get("land_property_type", "自用住宅")
            
            if original_price > 0 and sale_price > 0:
                capital_gains_result = calculate_capital_gains_tax(
                    original_price, sale_price, holding_years, property_type, custom_capital_gains_rates
                )
                st.metric("📈 土地增值稅", f"NT$ {capital_gains_result['actual_tax']:,.0f}")
        
        # 汽車牌照稅計算
        engine = current_tax_data.get("car_engine", 0)
        car_tax_result = None
        if engine > 0:
            car_tax_result = calculate_car_tax(engine, custom_car_rates)
            st.metric("🚗 汽車牌照稅", f"NT$ {car_tax_result['tax']:,.0f}")
        
        # 總稅負
        total_tax = income_tax_result['final_tax']
        total_income = income_amount + overseas_amount
        
        if house_tax_result:
            total_tax += house_tax_result['tax']
        if land_tax_result:
            total_tax += land_tax_result['tax']
        if capital_gains_result:
            total_tax += capital_gains_result['actual_tax']
        if car_tax_result:
            total_tax += car_tax_result['tax']
        
        st.markdown("---")
        col_total1, col_total2 = st.columns(2)
        with col_total1:
            st.metric("**總稅負**", f"**NT$ {total_tax:,.0f}**")
        with col_total2:
            if total_income > 0:
                st.metric("**稅負率**", f"**{total_tax/total_income*100:.2f}%**")
        
    else:
        st.info("請填寫資料進行計算")

# 詳細計算過程展示
st.markdown("---")
st.header("🔍 詳細計算過程")

current_tax_data = dm.get_section("tax_planning") or {}
if current_tax_data and current_tax_data.get("annual_income", 0) > 0:
    
    # 重新計算（確保使用最新參數）
    income_amount = current_tax_data["annual_income"]
    overseas_amount = current_tax_data.get("overseas_income", 0)
    deps = current_tax_data.get("dependents", 0)
    marital = current_tax_data.get("marital_status", "單身")
    
    custom_income_rates = {
        'exemption_per_person': exemption_per_person,
        'standard_deduction_single': standard_deduction_single,
        'standard_deduction_married': standard_deduction_married,
        'salary_deduction_max': salary_deduction_max,
        'overseas_threshold': overseas_threshold,
        'basic_tax_exemption': basic_tax_exemption,
        'basic_tax_rate': basic_tax_rate,
        'tax_brackets': [
            {'max_income': 540000, 'rate': tax_rate_1, 'cumulative_tax': 0},
            {'max_income': 1210000, 'rate': tax_rate_2, 'cumulative_tax': 540000 * tax_rate_1},
            {'max_income': float('inf'), 'rate': tax_rate_3, 'cumulative_tax': 540000 * tax_rate_1 + 670000 * tax_rate_2}
        ]
    }
    
    income_tax_result = calculate_income_tax(income_amount, overseas_amount, deps, marital,