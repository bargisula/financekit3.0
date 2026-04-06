from fastapi import APIRouter, HTTPException
from app.schemas import (
    AdvisorReport, InsuranceNeeds, RetirementGoal, FinancialAssets, 
    FinancialLiabilities, FinancialIncome, FinancialExpenses, ChildEducationGoal,
    DisabilityGapRequest, MedicalGapRequest, AccidentGapRequest
)
from app.core.calculators import advisor_report, financial_core, insurance_planner, retirement_planner, education_planner
from app.database import engine
from sqlalchemy.orm import Session
from app import models

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/client/{client_id}", response_model=AdvisorReport)
def get_client_advisor_report(client_id: int):
    with Session(engine) as session:
        client = session.query(models.Client).filter(models.Client.id == client_id).first()
        if not client:
            raise HTTPException(status_code=404, detail="Client not found")

        financial_data = client.financial_data or {}
        retirement_plan = client.retirement_plan or {}
        insurance_plan = client.insurance_plan or {}

        # 1. 計算基礎 Metrics（financial_data 結構：{ assets:{}, liabilities:{}, income:{}, expenses:{} }）
        if not financial_data or not financial_data.get("assets"):
            raise HTTPException(status_code=400, detail="Financial data is incomplete for report")

        try:
            metrics = financial_core.calculate_financial_metrics(
                assets=FinancialAssets(**financial_data.get("assets", {})),
                liabilities=FinancialLiabilities(**financial_data.get("liabilities", {})),
                income=FinancialIncome(**financial_data.get("income", {})),
                expenses=FinancialExpenses(**financial_data.get("expenses", {})),
            )
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Financial data parse error: {e}")

        # 2. 計算退休缺口
        ret_analysis = None
        if retirement_plan:
            try:
                ret_analysis = retirement_planner.calculate_retirement_analysis(RetirementGoal(**retirement_plan))
            except:
                pass

        # 3. 計算保險缺口
        # 壽險分析
        ins_analysis = None
        life_plan = insurance_plan.get("life", {}) if isinstance(insurance_plan, dict) and "life" in insurance_plan else insurance_plan
        if life_plan:
            try:
                ins_analysis = insurance_planner.calculate_insurance_gap(InsuranceNeeds(**life_plan))
            except:
                pass

        # 失能分析
        disability_analysis = None
        disability_plan = insurance_plan.get("disability", {}) if isinstance(insurance_plan, dict) else {}
        if disability_plan:
            try:
                disability_analysis = insurance_planner.calculate_disability_gap(DisabilityGapRequest(**disability_plan))
            except:
                pass

        # 醫療分析
        medical_analysis = None
        medical_plan = insurance_plan.get("medical", {}) if isinstance(insurance_plan, dict) else {}
        if medical_plan:
            try:
                medical_analysis = insurance_planner.calculate_medical_gap(MedicalGapRequest(**medical_plan))
            except:
                pass

        # 意外分析
        accident_analysis = None
        accident_plan = insurance_plan.get("accident", {}) if isinstance(insurance_plan, dict) else {}
        if accident_plan:
            try:
                accident_analysis = insurance_planner.calculate_accident_gap(AccidentGapRequest(**accident_plan))
            except:
                pass

        # 4. 載入子女教育目標並分析
        edu_analyses = []
        try:
            db_goals = session.query(models.ClientEducationGoal)\
                .filter(models.ClientEducationGoal.client_id == client_id)\
                .order_by(models.ClientEducationGoal.sort_order).all()
            for g in db_goals:
                goal_data = ChildEducationGoal(
                    child_name=g.child_name,
                    current_age=g.current_age,
                    start_college_age=g.start_college_age,
                    years_in_college=g.years_in_college,
                    annual_cost_today=g.annual_cost_today,
                    education_inflation=g.education_inflation,
                    investment_return_rate=g.investment_return_rate,
                    current_savings=g.current_savings,
                )
                edu_analyses.append(education_planner.calculate_education_analysis(goal_data))
        except:
            pass

        # 計算流動資產與月支出（用於報告第一層數字顯示）
        assets_data    = financial_data.get("assets", {})
        expenses_data  = financial_data.get("expenses", {})
        
        liquid_assets = (
            assets_data.get("cash_savings", 0) +
            assets_data.get("stocks", 0) * 0.8 +
            assets_data.get("mutual_funds", 0) * 0.9 +
            assets_data.get("bonds", 0) * 0.95
        )
        monthly_expenses = sum([
            expenses_data.get("housing", 0),
            expenses_data.get("food", 0),
            expenses_data.get("transportation", 0),
            expenses_data.get("entertainment", 0),
            expenses_data.get("insurance", 0),
            expenses_data.get("education", 0),
            expenses_data.get("healthcare", 0),
            expenses_data.get("other_expenses", 0),
        ])

        # 退休現有準備金（從 retirement_plan 輸入參數取得）
        current_retirement_savings = retirement_plan.get("current_savings", 0) if retirement_plan else 0

        return advisor_report.generate_report(
            client_name=client.name,
            metrics=metrics,
            retirement=ret_analysis,
            insurance=ins_analysis,
            education_list=edu_analyses,
            disability=disability_analysis,
            medical=medical_analysis,
            accident=accident_analysis,
            liquid_assets=liquid_assets,
            monthly_expenses=monthly_expenses,
            current_retirement_savings=current_retirement_savings,
        )
