from typing import List, Optional
from app.schemas import ProjectionParams, YearData, ProjectionResponse
from datetime import datetime

def calculate_wealth_projection(params: ProjectionParams) -> ProjectionResponse:
    current_year = datetime.now().year
    timeline: List[YearData] = []
    
    current_assets = params.current_assets
    monthly_investment = params.monthly_investment
    annual_return = params.expected_return_rate / 100
    monthly_return = (1 + annual_return) ** (1/12) - 1
    inflation = params.inflation_rate / 100
    
    financial_freedom_age = None
    assets_at_retirement = 0.0
    
    # 預測至 90 歲
    for age in range(params.current_age, 91):
        is_retired = age >= params.retirement_age
        
        # 每年的資產增長
        if not is_retired:
            # 累積期：複利 + 每月投入
            for _ in range(12):
                current_assets = (current_assets + monthly_investment) * (1 + monthly_return)
            assets_at_retirement = current_assets
        else:
            # 退休期：複利 - 每月支出 (考慮通膨)
            real_spending = params.monthly_retirement_spending * ((1 + inflation) ** (age - params.current_age))
            for _ in range(12):
                current_assets = (current_assets - real_spending) * (1 + monthly_return)
            
        # 計算被動收入 (假設退休後提領率為 4%)
        passive_income_monthly = (current_assets * 0.04) / 12 if current_assets > 0 else 0
        
        # 判斷財務自由 (被動收入 > 預期支出)
        if financial_freedom_age is None and passive_income_monthly >= params.monthly_retirement_spending:
            financial_freedom_age = age
            
        timeline.append(YearData(
            year=current_year + (age - params.current_age),
            age=age,
            total_assets=round(max(current_assets, 0), 0),
            passive_income_monthly=round(passive_income_monthly, 0),
            is_retired=is_retired
        ))
        
    return ProjectionResponse(
        timeline=timeline,
        financial_freedom_age=financial_freedom_age,
        total_assets_at_retirement=round(assets_at_retirement, 0),
        monthly_pension_est=round((assets_at_retirement * 0.04) / 12, 0)
    )
