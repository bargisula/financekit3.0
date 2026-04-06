from app.schemas import (
    InsuranceNeeds, InsuranceGapAnalysis, DisabilityGapRequest, 
    MedicalGapRequest, AccidentGapRequest
)

def calculate_insurance_gap(data: InsuranceNeeds) -> InsuranceGapAnalysis:
    # 1. 計算總需求
    family_support_total = data.family_support_monthly * 12 * data.support_years
    
    total_needs = (
        data.debt_clearance +
        family_support_total +
        data.education_reserve +
        data.final_expenses
    )
    
    # 2. 計算可用資源
    total_resources = (
        data.existing_life_insurance +
        data.existing_accident_insurance +
        data.other_liquid_assets
    )
    
    # 3. 計算缺口
    gap = max(0, total_needs - total_resources)
    
    # 4. 拆解需求比例
    needs_breakdown = {
        "債務清償": data.debt_clearance,
        "家庭生活責任": family_support_total,
        "子女教育預備": data.education_reserve,
        "最後費用": data.final_expenses
    }
    
    return InsuranceGapAnalysis(
        total_needs=round(total_needs, 0),
        total_resources=round(total_resources, 0),
        gap=round(gap, 0),
        needs_breakdown=needs_breakdown,
        is_secure=gap <= 0,
        suggested_coverage_increase=round(gap, 0)
    )

def calculate_disability_gap(data: DisabilityGapRequest) -> dict:
    monthly_need = data.monthly_income * (data.disability_replace_rate / 100)
    total_need = monthly_need * 12 * data.disability_years
    gap_monthly = max(0, monthly_need - data.existing_disability_monthly)
    gap_total = gap_monthly * 12 * data.disability_years
    
    return {
        "monthly_need": round(monthly_need, 0),
        "total_need": round(total_need, 0),
        "gap_monthly": round(gap_monthly, 0),
        "gap_total": round(gap_total, 0),
        "is_secure": gap_monthly <= 0
    }

def calculate_medical_gap(data: MedicalGapRequest) -> dict:
    annual_gap = max(0, data.annual_medical_needed - data.existing_medical_annual)
    cancer_gap = max(0, data.cancer_lump_needed - data.existing_cancer_lump)
    
    return {
        "annual_gap": round(annual_gap, 0),
        "cancer_gap": round(cancer_gap, 0),
        "is_secure": annual_gap <= 0 and cancer_gap <= 0
    }

def calculate_accident_gap(data: AccidentGapRequest) -> dict:
    death_gap = max(0, data.accident_death_needed - data.existing_accident_death)
    disability_gap = max(0, data.accident_disability_needed - data.existing_accident_disability)
    
    return {
        "death_gap": round(death_gap, 0),
        "disability_gap": round(disability_gap, 0),
        "is_secure": death_gap <= 0 and disability_gap <= 0
    }
