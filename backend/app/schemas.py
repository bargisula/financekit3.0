from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class TvmRequest(BaseModel):
    rate: float
    nper: int
    pmt: float = 0
    pv: float = 0
    fv: float = 0
    end_of_period: bool = True

# --- 財務報表核心模型 ---

class FinancialAssets(BaseModel):
    cash_savings: float = Field(0, description="現金存款")
    stocks: float = Field(0, description="股票投資")
    mutual_funds: float = Field(0, description="基金投資")
    bonds: float = Field(0, description="債券投資")
    real_estate: float = Field(0, description="不動產價值")
    insurance_cash_value: float = Field(0, description="保險現金價值")
    retirement_accounts: float = Field(0, description="退休金帳戶")
    other_assets: float = Field(0, description="其他資產")

class FinancialLiabilities(BaseModel):
    mortgage: float = Field(0, description="房貸餘額")
    car_loan: float = Field(0, description="車貸餘額")
    credit_card_debt: float = Field(0, description="信用卡債務")
    student_loan: float = Field(0, description="學貸餘額")
    personal_loan: float = Field(0, description="個人信貸")
    other_debt: float = Field(0, description="其他債務")

class FinancialIncome(BaseModel):
    monthly_salary: float = Field(0, description="月薪")
    bonus_annual: float = Field(0, description="年終/獎金")
    spouse_income: float = Field(0, description="配偶收入")
    investment_income: float = Field(0, description="月度投資收入")
    rental_income: float = Field(0, description="月度租金收入")
    other_income: float = Field(0, description="其他月收入")

class FinancialExpenses(BaseModel):
    housing: float = Field(0, description="月度居住支出")
    food: float = Field(0, description="月度伙食支出")
    transportation: float = Field(0, description="月度交通支出")
    entertainment: float = Field(0, description="月度娛樂支出")
    insurance: float = Field(0, description="月度保險支出")
    education: float = Field(0, description="月度教育支出")
    healthcare: float = Field(0, description="月度醫療支出")
    other_expenses: float = Field(0, description="其他月度支出")

class FinancialReportRequest(BaseModel):
    assets: FinancialAssets
    liabilities: FinancialLiabilities
    income: FinancialIncome
    expenses: FinancialExpenses

class FinancialMetrics(BaseModel):
    total_assets: float
    total_liabilities: float
    net_worth: float
    debt_to_asset_ratio: float
    liquidity_ratio: float
    savings_rate: float
    monthly_surplus: float
    financial_freedom_ratio: float

# --- 財富增長預測模型 ---

class ProjectionParams(BaseModel):
    current_age: int = Field(30, ge=18, le=100)
    retirement_age: int = Field(65, ge=50, le=100)
    current_assets: float = Field(0)
    monthly_investment: float = Field(0, description="每月新增投資金額")
    expected_return_rate: float = Field(5.0, description="預期年化報酬率(%)")
    inflation_rate: float = Field(2.0, description="預期通膨率(%)")
    monthly_retirement_spending: float = Field(50000, description="退休後每月預期支出")

class YearData(BaseModel):
    year: int
    age: int
    total_assets: float
    passive_income_monthly: float
    annual_spending: float = 0
    is_retired: bool

class ProjectionResponse(BaseModel):
    timeline: List[YearData]
    financial_freedom_age: Optional[int]
    total_assets_at_retirement: float
    monthly_pension_est: float

# --- 退休金規劃模型 ---

class RetirementGoal(BaseModel):
    current_age: int = Field(35, ge=18, le=90)
    retirement_age: int = Field(65, ge=50, le=100)
    life_expectancy: int = Field(90, ge=65, le=110)
    monthly_spending_today: float = Field(50000, description="現值計算的退休後月支出")
    inflation_rate: float = Field(2.0, description="通膨率(%)")
    investment_return_rate: float = Field(6.0, description="投資報酬率(%)")
    current_savings: float = Field(0, description="現有可用於退休的資產")
    labor_insurance_monthly: float = Field(0, description="預估每月勞保年金")
    labor_pension_monthly: float = Field(0, description="預估每月勞退年金")

class RetirementAnalysis(BaseModel):
    required_fund_at_retirement: float = Field(..., description="退休時需要的總金額(考慮通膨)")
    monthly_savings_needed: float = Field(..., description="從現在起到退休每月需存入金額")
    gap_total: float = Field(..., description="退休總缺口")
    replacement_rate: float = Field(..., description="所得替代率(相對於退休前支出)")
    suggested_return_rate: float = Field(0, description="達成目標所需的建議報酬率(%)")
    timeline: List[YearData]

class LaborPensionEstimate(BaseModel):
    current_monthly_salary: float
    years_of_service: int
    years_to_retirement: int
    salary_growth_rate: float = 2.0
    employer_contribution_rate: float = 6.0
    employee_contribution_rate: float = 0.0
    guaranteed_return: float = 2.0
    payout_years: int = 20
    annuity_return: float = 2.0

class LaborPensionResult(BaseModel):
    total_accumulated: float
    monthly_pension: float
    past_contribution_value: float
    future_contribution_value: float

class LaborInsuranceEstimate(BaseModel):
    monthly_insured_salary: float
    total_insured_years: int

class LaborInsuranceResult(BaseModel):
    formula1_monthly: float
    formula2_monthly: float
    monthly_pension: float
    note: str

class AssetAllocationNote(BaseModel):
    tw_etf: float = 0
    us_etf: float = 0
    fund: float = 0
    bond: float = 0
    cash: float = 0
    real_estate: float = 0
    other: float = 0

# --- 子女教育金規劃模型 ---

class ChildEducationGoal(BaseModel):
    child_name: str = "孩子 A"
    current_age: int = Field(0, ge=0, le=25)
    start_college_age: int = Field(18, ge=16, le=30)
    years_in_college: int = Field(4, ge=1, le=10)
    annual_cost_today: float = Field(250000, description="現值計算的每年學雜生活費")
    education_inflation: float = Field(3.0, description="教育通膨率(%)")
    investment_return_rate: float = Field(6.0, description="投資報酬率(%)")
    current_savings: float = Field(0)

class EducationAnalysis(BaseModel):
    child_name: str
    total_cost_future: float = Field(..., description="未來受教期間總支出(已考慮通膨)")
    monthly_savings_needed: float = Field(..., description="每月需存入金額")
    is_achievable: bool
    savings_timeline: List[Dict[str, float]]

class EducationGoalDB(BaseModel):
    id: Optional[int] = None
    child_name: str = "孩子"
    current_age: int = 0
    start_college_age: int = 18
    years_in_college: int = 4
    annual_cost_today: float = 300000
    education_inflation: float = 3.5
    investment_return_rate: float = 6.0
    current_savings: float = 0
    sort_order: int = 0

    class Config:
        from_attributes = True

class EducationGoalList(BaseModel):
    goals: List[EducationGoalDB]

# --- 稅務優化模型 ---

class TaxBrackets(BaseModel):
    max_income: float
    rate: float
    cumulative_tax: float

class TaxConfig(BaseModel):
    exemption_per_person: float = 92000
    standard_deduction_single: float = 124000
    standard_deduction_married: float = 248000
    salary_deduction_max: float = 207000
    overseas_threshold: float = 1000000
    basic_tax_exemption: float = 7800000
    basic_tax_rate: float = 0.20

class TaxReportRequest(BaseModel):
    annual_income: float
    overseas_income: float = 0
    dependents: int = 0
    marital_status: str = "單身" # 單身, 已婚
    house_value: float = 0
    land_value: float = 0
    land_usage: str = "自用住宅"
    car_engine_cc: int = 0
    config: Optional[TaxConfig] = None

class TaxBreakdownItem(BaseModel):
    range_desc: str
    rate: str
    taxable_amount: float
    tax_amount: float

class TaxReportResponse(BaseModel):
    income_tax: float
    property_tax: float
    land_tax: float
    vehicle_tax: float
    total_tax: float
    tax_rate_overall: float
    income_tax_breakdown: List[TaxBreakdownItem]
    suggestions: List[str]

# --- 保險缺口分析模型 ---

class InsuranceNeeds(BaseModel):
    debt_clearance: float = Field(0, description="債務清償需求(房貸、信貸等)")
    family_support_monthly: float = Field(0, description="家庭生活責任需求(每月)")
    support_years: int = Field(0, description="預計照顧年數")
    education_reserve: float = Field(0, description="子女教育預備金需求")
    final_expenses: float = Field(300000, description="最後費用預算")
    existing_life_insurance: float = Field(0, description="現有壽險保額")
    existing_accident_insurance: float = Field(0, description="現有意外險身故保額")
    other_liquid_assets: float = Field(0, description="可用於風險抵禦的流動資產")

class InsuranceGapAnalysis(BaseModel):
    total_needs: float
    total_resources: float
    gap: float
    needs_breakdown: Dict[str, float]
    is_secure: bool
    suggested_coverage_increase: float

class DisabilityGapRequest(BaseModel):
    monthly_income: float = 60000
    disability_replace_rate: float = 70
    disability_years: int = 5
    existing_disability_monthly: float = 0

class MedicalGapRequest(BaseModel):
    annual_medical_needed: float = 300000
    cancer_lump_needed: float = 1000000
    existing_medical_annual: float = 0
    existing_cancer_lump: float = 0

class AccidentGapRequest(BaseModel):
    accident_death_needed: float = 3000000
    accident_disability_needed: float = 2000000
    existing_accident_death: float = 0
    existing_accident_disability: float = 0

# --- Client CRM 模型 ---

class ClientBase(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    notes: Optional[str] = None

class ClientCreate(ClientBase):
    pass

class ClientUpdate(ClientBase):
    name: Optional[str] = None
    financial_data: Optional[Dict] = None
    retirement_plan: Optional[Dict] = None
    education_plan: Optional[Dict] = None
    insurance_plan: Optional[Dict] = None
    tvm_plan:   Optional[Dict] = None
    asset_plan: Optional[Dict] = None
    tax_plan:   Optional[Dict] = None

class ClientResponse(ClientBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    financial_data: Optional[Dict] = None
    retirement_plan: Optional[Dict] = None
    education_plan: Optional[Dict] = None
    insurance_plan: Optional[Dict] = None
    tvm_plan:   Optional[Dict] = None
    asset_plan: Optional[Dict] = None
    tax_plan:   Optional[Dict] = None

    class Config:
        from_attributes = True

# --- 理專建議報告模型 (REPORT-01) ---

class ReportSection(BaseModel):
    category: str  # "financial", "insurance", "retirement", "education", "tax"
    title: str
    status: str  # "success", "warning", "danger"
    content: str
    suggestions: List[str]
    # 新增以下四個欄位（可為 None 代表無資料，顯示 "-"）
    current_value:  Optional[float] = None   # 目前金額/數量
    required_value: Optional[float] = None   # 應有金額/數量
    gap_value:      Optional[float] = None   # 缺口（正數=不足，0=達標）
    unit:           str = "元"               # 單位，例如 "元" / "個月" / "元/月"

class AdvisorReport(BaseModel):
    client_name: str
    generated_at: str = ""
    overall_health_score: int
    summary: str
    sections: List[ReportSection]

# --- 資產增值規劃模型 (ASSET-01) ---

class AssetItem(BaseModel):
    name: str                    # 資產名稱，例如「台積電 ETF」
    asset_type: str              # 類型：stock / bond / etf / fund / cash / real_estate / other
    current_value: float         # 現值（元）
    annual_return_rate: float    # 預估年化投報率（%，例如 6.0）
    monthly_addition: float = 0  # 每月定期加碼（元，可填 0）

class AssetProjectionRequest(BaseModel):
    assets: List[AssetItem]
    years: int = 20              # 試算年數

class AssetYearData(BaseModel):
    year: int                    # 第幾年
    total_value: float           # 該年總資產
    by_type: Dict[str, float]    # 各類型小計

class AssetProjectionResponse(BaseModel):
    final_total: float           # 終值總計
    total_principal: float       # 總投入本金
    total_return: float          # 總獲利
    timeline: List[AssetYearData]
