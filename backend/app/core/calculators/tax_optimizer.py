from app.schemas import TaxReportRequest, TaxReportResponse, TaxBreakdownItem, TaxConfig
from typing import List

def calculate_tax_optimization(data: TaxReportRequest) -> TaxReportResponse:
    config = data.config or TaxConfig()
    
    # 1. 綜合所得稅計算
    # 免稅額
    exemption = config.exemption_per_person
    if data.marital_status == "已婚":
        exemption += config.exemption_per_person
    exemption += data.dependents * config.exemption_per_person
    
    # 標準扣除額
    deduction = config.standard_deduction_married if data.marital_status == "已婚" else config.standard_deduction_single
    
    # 薪資所得特別扣除額
    salary_deduction = min(data.annual_income, config.salary_deduction_max)
    
    total_deductions = exemption + deduction + salary_deduction
    taxable_income = max(0, data.annual_income - total_deductions)
    
    # 累進稅率 (台灣 2024 標準)
    brackets = [
        (560000, 0.05),
        (1260000, 0.12),
        (2520000, 0.20),
        (4720000, 0.30),
        (float('inf'), 0.40)
    ]
    
    income_tax = 0
    breakdown: List[TaxBreakdownItem] = []
    remaining_income = taxable_income
    prev_max = 0
    
    for max_val, rate in brackets:
        if remaining_income <= 0: break
        
        chunk_size = min(remaining_income, max_val - prev_max)
        chunk_tax = chunk_size * rate
        income_tax += chunk_tax
        
        breakdown.append(TaxBreakdownItem(
            range_desc=f"{prev_max:,} - {max_val:,}",
            rate=f"{rate*100:.0f}%",
            taxable_amount=round(chunk_size, 0),
            tax_amount=round(chunk_tax, 0)
        ))
        
        remaining_income -= chunk_size
        prev_max = max_val

    # 海外所得 & 基本稅額
    basic_tax = 0
    if data.overseas_income > config.overseas_threshold:
        basic_income = taxable_income + data.overseas_income
        if basic_income > config.basic_tax_exemption:
            basic_tax = (basic_income - config.basic_tax_exemption) * config.basic_tax_rate
            income_tax = max(income_tax, basic_tax)

    # 2. 不動產稅 (房屋稅 & 地價稅)
    property_tax = data.house_value * 0.012 # 預設自用 1.2%
    land_tax_rate = 0.002 if data.land_usage == "自用住宅" else 0.010
    land_tax = data.land_value * land_tax_rate
    
    # 3. 汽車牌照稅 (粗估)
    vehicle_tax = 0
    if data.car_engine_cc > 0:
        if data.car_engine_cc <= 1200: vehicle_tax = 4320
        elif data.car_engine_cc <= 1800: vehicle_tax = 7120
        elif data.car_engine_cc <= 2400: vehicle_tax = 11230
        else: vehicle_tax = 15210

    # 4. 生成建議
    suggestions = []
    if data.land_usage != "自用住宅":
        suggestions.append("📍 您的土地目前非以自用住宅稅率計算，若符合條件可申請 0.2% 優惠稅率以節省地價稅。")
    if data.overseas_income > 0 and data.overseas_income < config.overseas_threshold:
        suggestions.append("🌍 海外所得目前在免稅門檻內，適度分散海外資產可有效節稅。")
    if income_tax / (data.annual_income + 1) > 0.15:
        suggestions.append("📊 您的實質所得稅率較高，建議檢視列舉扣除額（如保險、捐贈）是否優於標準扣除。")

    total_tax = income_tax + property_tax + land_tax + vehicle_tax
    total_gross_income = data.annual_income + data.overseas_income
    
    return TaxReportResponse(
        income_tax=round(income_tax, 0),
        property_tax=round(property_tax, 0),
        land_tax=round(land_tax, 0),
        vehicle_tax=round(vehicle_tax, 0),
        total_tax=round(total_tax, 0),
        tax_rate_overall=round((total_tax / total_gross_income * 100), 2) if total_gross_income > 0 else 0,
        income_tax_breakdown=breakdown,
        suggestions=suggestions
    )
