import math
from typing import List
from app.schemas import RetirementGoal, RetirementAnalysis, YearData, LaborPensionEstimate, LaborPensionResult, LaborInsuranceEstimate, LaborInsuranceResult
from datetime import datetime

def calculate_labor_pension_new(data: LaborPensionEstimate) -> LaborPensionResult:
    g = data.salary_growth_rate / 100
    r = data.guaranteed_return / 100
    contrib_rate = (data.employer_contribution_rate + data.employee_contribution_rate) / 100

    accumulated = 0.0

    # ① 反推過去年資：第 k 年前薪資 = 現在月薪 ÷ (1+g)^k
    #    該年度年貢獻 = 月薪 × 提撥率 × 12
    #    已在帳戶內累積 k 年（最低 2% 保障）
    for k in range(1, data.years_of_service + 1):
        past_salary = data.current_monthly_salary / math.pow(1 + g, k)
        annual_contribution = past_salary * contrib_rate * 12
        accumulated += annual_contribution * math.pow(1 + r, k)

    # ② 未來年資：第 j 年後薪資 = 現在月薪 × (1+g)^(j-1)
    #    第1年仍用現在薪資（j=1 → 不成長），第2年才開始成長
    #    退休前還有 (years_to_retirement - j) 年可滾利
    for j in range(1, data.years_to_retirement + 1):
        future_salary = data.current_monthly_salary * math.pow(1 + g, j - 1)
        annual_contribution = future_salary * contrib_rate * 12
        remaining_years = data.years_to_retirement - j
        accumulated += annual_contribution * math.pow(1 + r, remaining_years)

    # ③ 年金公式換算月領金額
    #    PMT = T × (r_monthly) / (1 - (1 + r_monthly)^(-n))
    T = accumulated
    r_monthly = (data.annuity_return / 100) / 12
    n = data.payout_years * 12
    if r_monthly > 0:
        monthly_pension = T * r_monthly / (1 - math.pow(1 + r_monthly, -n))
    else:
        monthly_pension = T / n if n > 0 else 0

    return LaborPensionResult(
        total_accumulated=round(T, 0),
        monthly_pension=round(monthly_pension, 0),
        past_contribution_value=round(accumulated, 0),
        future_contribution_value=0
    )

def calculate_labor_insurance_pension(data: LaborInsuranceEstimate) -> LaborInsuranceResult:
    MAX_INSURED_SALARY = 45800
    salary = min(data.monthly_insured_salary, MAX_INSURED_SALARY)
    years = data.total_insured_years

    # 公式一：平均月投保薪資 × 年資 × 0.775% + 3,000
    formula1 = salary * years * 0.00775 + 3000
    # 公式二：平均月投保薪資 × 年資 × 1.55%
    formula2 = salary * years * 0.0155
    
    monthly = max(formula1, formula2)

    return LaborInsuranceResult(
        formula1_monthly=round(formula1, 0),
        formula2_monthly=round(formula2, 0),
        monthly_pension=round(monthly, 0),
        note="依最高60個月平均投保薪資簡化試算，實際金額以勞保局試算表為準。"
    )

def calculate_retirement_analysis(goal: RetirementGoal) -> RetirementAnalysis:
    current_year = datetime.now().year
    
    # 1. 計算退休後所需的年度總支出 (考慮通膨到退休那一刻)
    years_to_retire = goal.retirement_age - goal.current_age
    inflation_factor = (1 + goal.inflation_rate / 100) ** years_to_retire
    annual_spending_at_retirement = (goal.monthly_spending_today * 12) * inflation_factor
    
    # 扣除政府年金 (假設政府年金也會隨通膨調整)
    annual_pension = (goal.labor_insurance_monthly + goal.labor_pension_monthly) * 12
    net_annual_spending_needed = max(0, annual_spending_at_retirement - annual_pension)
    
    # 2. 計算退休時需要的總基金 (使用餘命法)
    retirement_years = goal.life_expectancy - goal.retirement_age
    real_rate = (1 + goal.investment_return_rate / 100) / (1 + goal.inflation_rate / 100) - 1
    
    if real_rate <= 0:
        required_fund = net_annual_spending_needed * retirement_years
    else:
        # PV of annuity formula
        required_fund = net_annual_spending_needed * (1 - (1 + real_rate) ** -retirement_years) / real_rate
        
    # 3. 計算每月需存入金額
    fv_current_savings = goal.current_savings * ((1 + goal.investment_return_rate / 100) ** years_to_retire)
    gap_total = max(0, required_fund - fv_current_savings)
    
    monthly_rate = (1 + goal.investment_return_rate / 100) ** (1/12) - 1
    months = years_to_retire * 12
    
    if gap_total > 0 and months > 0:
        monthly_savings_needed = gap_total * monthly_rate / (((1 + monthly_rate) ** months) - 1)
        
        # CONTENT-11: 實作反推建議報酬率
        # 如果現有每月儲蓄無法達成目標，計算在現有月儲蓄下需要多少報酬率
        # 這裡簡單採用二分搜尋法來尋找平衡點
        low = goal.investment_return_rate
        high = 25.0 # 最高上限設為 25%
        suggested_rate = low
        
        # 假設用戶目前不增加每月存入，維持 0 或現有計畫，計算所需報酬
        for _ in range(15): # 迭代 15 次足以達到精度
            mid = (low + high) / 2
            
            # 重新計算 FV (現有資產在 mid 報酬下的終值)
            test_fv = goal.current_savings * ((1 + mid / 100) ** years_to_retire)
            
            # 重新計算所需的退休金 (報酬率變動會影響所需退休金規模)
            test_real_rate = (1 + mid / 100) / (1 + goal.inflation_rate / 100) - 1
            if test_real_rate <= 0:
                test_required = net_annual_spending_needed * retirement_years
            else:
                test_required = net_annual_spending_needed * (1 - (1 + test_real_rate) ** -retirement_years) / test_real_rate
            
            if test_fv >= test_required:
                high = mid
                suggested_rate = mid
            else:
                low = mid
        
        suggested_return_rate = round(suggested_rate, 2)
    else:
        monthly_savings_needed = 0
        suggested_return_rate = goal.investment_return_rate
        
    # 4. 生成時間軸
    timeline: List[YearData] = []
    temp_assets = goal.current_savings
    
    for age in range(goal.current_age, goal.life_expectancy + 1):
        is_retired = age >= goal.retirement_age
        current_inflation = (1 + goal.inflation_rate / 100) ** (age - goal.current_age)
        
        # 不論是否退休，都計算當年的年度支出 (現值通膨後)
        # 用於圖表顯示「支出水位線」
        annual_spending = goal.monthly_spending_today * 12 * current_inflation
        
        if not is_retired:
            # 累積期
            for _ in range(12):
                temp_assets = (temp_assets + monthly_savings_needed) * (1 + monthly_rate)
            passive_income = 0
        else:
            # 領取期
            net_spending = annual_spending - (annual_pension * current_inflation)
            temp_assets = (temp_assets - net_spending) * (1 + goal.investment_return_rate / 100)
            passive_income = (temp_assets * (goal.investment_return_rate/100)) / 12
            
        timeline.append(YearData(
            year=current_year + (age - goal.current_age),
            age=age,
            total_assets=round(max(temp_assets, 0), 0),
            passive_income_monthly=round(passive_income, 0),
            annual_spending=round(annual_spending, 0),
            is_retired=is_retired
        ))
        
    return RetirementAnalysis(
        required_fund_at_retirement=round(required_fund, 0),
        monthly_savings_needed=round(monthly_savings_needed, 0),
        gap_total=round(gap_total, 0),
        replacement_rate=round((annual_spending_at_retirement / (goal.monthly_spending_today * 12)) * 100, 2),
        timeline=timeline
    )
