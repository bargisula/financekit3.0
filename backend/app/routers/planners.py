from fastapi import APIRouter, HTTPException
from app.schemas import (
    RetirementGoal, RetirementAnalysis, ChildEducationGoal,
    EducationAnalysis, InsuranceNeeds, InsuranceGapAnalysis,
    LaborPensionEstimate, LaborPensionResult,
    LaborInsuranceEstimate, LaborInsuranceResult,
    DisabilityGapRequest, MedicalGapRequest, AccidentGapRequest
)
from app.core.calculators import retirement_planner, education_planner, insurance_planner

router = APIRouter(prefix="/planners", tags=["Financial Planners"])

@router.post("/retirement", response_model=RetirementAnalysis)
def analyze_retirement(goal: RetirementGoal):
    try:
        return retirement_planner.calculate_retirement_analysis(goal)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/labor-pension/estimate", response_model=LaborPensionResult)
def estimate_labor_pension(data: LaborPensionEstimate):
    try:
        return retirement_planner.calculate_labor_pension_new(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/labor-insurance/estimate", response_model=LaborInsuranceResult)
def estimate_labor_insurance(data: LaborInsuranceEstimate):
    try:
        return retirement_planner.calculate_labor_insurance_pension(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/education", response_model=EducationAnalysis)
def analyze_education(goal: ChildEducationGoal):
    try:
        return education_planner.calculate_education_analysis(goal)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/insurance", response_model=InsuranceGapAnalysis)
def analyze_insurance_gap(data: InsuranceNeeds):
    try:
        return insurance_planner.calculate_insurance_gap(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/insurance/disability")
def analyze_disability_gap(data: DisabilityGapRequest):
    try:
        return insurance_planner.calculate_disability_gap(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/insurance/medical")
def analyze_medical_gap(data: MedicalGapRequest):
    try:
        return insurance_planner.calculate_medical_gap(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/insurance/accident")
def analyze_accident_gap(data: AccidentGapRequest):
    try:
        return insurance_planner.calculate_accident_gap(data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
