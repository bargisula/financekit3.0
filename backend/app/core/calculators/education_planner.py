from typing import List, Dict
from app.schemas import ChildEducationGoal, EducationAnalysis
from datetime import datetime

def calculate_education_analysis(goal: ChildEducationGoal) -> EducationAnalysis:
    current_year = datetime.now().year
    
    # 1. 計算未來每一年的學費支出
    years_to_start = goal.start_college_age - goal.current_age
    future_costs = []
    total_cost_future = 0
    
    for i in range(goal.years_in_college):
        age = goal.start_college_age + i
        years_from_now = age - goal.current_age
        cost = goal.annual_cost_today * ((1 + goal.education_inflation / 100) ** years_from_now)
        future_costs.append({
            "age": age,
            "cost": cost,
            "year": current_year + years_from_now
        })
        total_cost_future += cost
        
    # 2. 計算為了滿足這些支出的 NPV (在大學入學點所需的總金額)
    # 我們假設進入大學後，資金仍然以 investment_return_rate 增長
    npv_at_start = 0
    for i, item in enumerate(future_costs):
        # 折現到入學那一刻
        discount_factor = (1 + goal.investment_return_rate / 100) ** i
        npv_at_start += item["cost"] / discount_factor
        
    # 3. 計算每月需存入金額
    # 已有資產在入學時的價值
    fv_current_savings = goal.current_savings * ((1 + goal.investment_return_rate / 100) ** years_to_start)
    gap_at_start = max(0, npv_at_start - fv_current_savings)
    
    monthly_rate = (1 + goal.investment_return_rate / 100) ** (1/12) - 1
    months_to_start = years_to_start * 12
    
    if gap_at_start > 0 and months_to_start > 0:
        monthly_savings_needed = gap_at_start * monthly_rate / (((1 + monthly_rate) ** months_to_start) - 1)
    else:
        monthly_savings_needed = 0
        
    # 4. 生成存款進度表
    savings_timeline = []
    temp_assets = goal.current_savings
    
    # 累積期
    for age in range(goal.current_age, goal.start_college_age + goal.years_in_college + 1):
        year = current_year + (age - goal.current_age)
        
        # 扣除學費 (如果是在大學期間)
        cost_this_year = 0
        for item in future_costs:
            if item["age"] == age:
                cost_this_year = item["cost"]
                
        # 投資增長與存入
        if age < goal.start_college_age:
            for _ in range(12):
                temp_assets = (temp_assets + monthly_savings_needed) * (1 + monthly_rate)
        elif age < goal.start_college_age + goal.years_in_college:
            temp_assets = (temp_assets - cost_this_year) * (1 + goal.investment_return_rate / 100)
        else:
            # 大學結束後不再更新
            pass
            
        savings_timeline.append({
            "year": year,
            "age": age,
            "assets": round(max(temp_assets, 0), 0),
            "cost": round(cost_this_year, 0)
        })
        
    return EducationAnalysis(
        child_name=goal.child_name,
        total_cost_future=round(total_cost_future, 0),
        monthly_savings_needed=round(monthly_savings_needed, 0),
        is_achievable=temp_assets >= 0,
        savings_timeline=savings_timeline
    )
