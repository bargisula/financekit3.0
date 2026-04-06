import axios from 'axios';
import { toast } from 'react-hot-toast';

const API_BASE_URL = 'http://localhost:8080';

const api = axios.create({
  baseURL: API_BASE_URL,
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    let message = '發生未知錯誤';
    
    if (error.response) {
      message = error.response.data?.detail || `伺服器錯誤 (${error.response.status})`;
    } else if (error.request) {
      message = '無法連接至伺服器，請檢查後端服務是否啟動';
    } else {
      message = error.message;
    }
    
    console.error('API Error:', message);
    toast.error(message);
    return Promise.reject(new Error(message));
  }
);

// --- TVM Interfaces ---
export interface TvmRequest {
  rate: number;
  nper: number;
  pmt: number;
  pv: number;
  fv: number;
  end_of_period: boolean;
}

// --- Financial Statement Interfaces ---
export interface FinancialAssets {
  cash_savings: number;
  stocks: number;
  mutual_funds: number;
  bonds: number;
  real_estate: number;
  insurance_cash_value: number;
  retirement_accounts: number;
  other_assets: number;
}

export interface FinancialLiabilities {
  mortgage: number;
  car_loan: number;
  credit_card_debt: number;
  student_loan: number;
  personal_loan: number;
  other_debt: number;
}

export interface FinancialIncome {
  monthly_salary: number;
  bonus_annual: number;
  spouse_income: number;
  investment_income: number;
  rental_income: number;
  other_income: number;
}

export interface FinancialExpenses {
  housing: number;
  food: number;
  transportation: number;
  entertainment: number;
  insurance: number;
  education: number;
  healthcare: number;
  other_expenses: number;
}

export interface FinancialReportRequest {
  assets: FinancialAssets;
  liabilities: FinancialLiabilities;
  income: FinancialIncome;
  expenses: FinancialExpenses;
}

export interface FinancialMetrics {
  total_assets: number;
  total_liabilities: number;
  net_worth: number;
  debt_to_asset_ratio: number;
  liquidity_ratio: number;
  savings_rate: number;
  monthly_surplus: number;
  financial_freedom_ratio: number;
}

// --- Wealth Projection Interfaces ---
export interface ProjectionParams {
  current_age: number;
  retirement_age: number;
  current_assets: number;
  monthly_investment: number;
  expected_return_rate: number;
  inflation_rate: number;
  monthly_retirement_spending: number;
}

export interface YearData {
  year: number;
  age: number;
  total_assets: number;
  passive_income_monthly: number;
  annual_spending: number;
  is_retired: boolean;
}

export interface ProjectionResponse {
  timeline: YearData[];
  financial_freedom_age: number | null;
  total_assets_at_retirement: number;
  monthly_pension_est: number;
}

// --- Retirement Planning ---
export interface RetirementGoal {
  current_age: number;
  retirement_age: number;
  life_expectancy: number;
  monthly_spending_today: number;
  inflation_rate: number;
  investment_return_rate: number;
  current_savings: number;
  labor_insurance_monthly: number;
  labor_pension_monthly: number;
}

export interface RetirementAnalysis {
  required_fund_at_retirement: number;
  monthly_savings_needed: number;
  gap_total: number;
  replacement_rate: number;
  suggested_return_rate: number;
  timeline: YearData[];
}

export interface LaborPensionEstimate {
  current_monthly_salary: number;
  years_of_service: number;
  years_to_retirement: number;
  salary_growth_rate: number;
  employer_contribution_rate: number;
  employee_contribution_rate: number;
  guaranteed_return: number;
  payout_years: number;
  annuity_return: number;
}

export interface LaborPensionResult {
  total_accumulated: number;
  monthly_pension: number;
  past_contribution_value: number;
  future_contribution_value: number;
}

export interface LaborInsuranceEstimate {
  monthly_insured_salary: number;
  total_insured_years: number;
}

export interface LaborInsuranceResult {
  formula1_monthly: number;
  formula2_monthly: number;
  monthly_pension: number;
  note: string;
}

export interface AssetAllocationNote {
  tw_etf: number;
  us_etf: number;
  fund: number;
  bond: number;
  cash: number;
  real_estate: number;
  other: number;
}

// --- Education Planning ---
export interface ChildEducationGoal {
  child_name: string;
  current_age: number;
  start_college_age: number;
  years_in_college: number;
  annual_cost_today: number;
  education_inflation: number;
  investment_return_rate: number;
  current_savings: number;
}

export interface EducationAnalysis {
  child_name: string;
  total_cost_future: number;
  monthly_savings_needed: number;
  is_achievable: boolean;
  savings_timeline: any[];
}

export interface EducationGoalDB {
  id?: number;
  child_name: string;
  current_age: number;
  start_college_age: number;
  years_in_college: number;
  annual_cost_today: number;
  education_inflation: number;
  investment_return_rate: number;
  current_savings: number;
  sort_order: number;
}

// --- Insurance Planning ---
export interface InsuranceNeeds {
  debt_clearance: number;
  family_support_monthly: number;
  support_years: number;
  education_reserve: number;
  final_expenses: number;
  existing_life_insurance: number;
  existing_accident_insurance: number;
  other_liquid_assets: number;
}

export interface InsuranceGapAnalysis {
  total_needs: number;
  total_resources: number;
  gap: number;
  needs_breakdown: Record<string, number>;
  is_secure: boolean;
  suggested_coverage_increase: number;
}

export interface DisabilityGapRequest {
  monthly_income: number;
  disability_replace_rate: number;
  disability_years: number;
  existing_disability_monthly: number;
}

export interface MedicalGapRequest {
  annual_medical_needed: number;
  cancer_lump_needed: number;
  existing_medical_annual: number;
  existing_cancer_lump: number;
}

export interface AccidentGapRequest {
  accident_death_needed: number;
  accident_disability_needed: number;
  existing_accident_death: number;
  existing_accident_disability: number;
}

// --- Tax Optimization ---
export interface TaxConfig {
  exemption_per_person: number;
  standard_deduction_single: number;
  standard_deduction_married: number;
  salary_deduction_max: number;
  overseas_threshold: number;
  basic_tax_exemption: number;
  basic_tax_rate: number;
}

export interface TaxReportRequest {
  annual_income: number;
  overseas_income: number;
  dependents: number;
  marital_status: string;
  house_value: number;
  land_value: number;
  land_usage: string;
  car_engine_cc: number;
  config?: TaxConfig;
}

export interface TaxBreakdownItem {
  range_desc: string;
  rate: string;
  taxable_amount: number;
  tax_amount: number;
}

export interface TaxReportResponse {
  income_tax: number;
  property_tax: number;
  land_tax: number;
  vehicle_tax: number;
  total_tax: number;
  tax_rate_overall: number;
  income_tax_breakdown: TaxBreakdownItem[];
  suggestions: string[];
}

// --- Advisor Report ---
export interface ReportSection {
  category: string;
  title: string;
  status: 'success' | 'warning' | 'danger';
  content: string;
  suggestions: string[];
  current_value?: number | null;   // ← 新增
  required_value?: number | null;  // ← 新增
  gap_value?: number | null;       // ← 新增
  unit?: string;                   // ← 新增
}

export interface AdvisorReport {
  client_name: string;
  generated_at: string;
  overall_health_score: number;
  summary: string;
  sections: ReportSection[];
}

// --- Asset Projection (ASSET-01) ---
export interface AssetItem {
  name: string;
  asset_type: 'stock' | 'bond' | 'etf' | 'fund' | 'cash' | 'real_estate' | 'other';
  current_value: number;
  annual_return_rate: number;
  monthly_addition: number;
}

export interface AssetYearData {
  year: number;
  total_value: number;
  by_type: Record<string, number>;
}

export interface AssetProjectionResponse {
  final_total: number;
  total_principal: number;
  total_return: number;
  timeline: AssetYearData[];
}

// --- Client CRM ---
export interface ClientBase {
  name: string;
  phone?: string;
  email?: string;
  notes?: string;
}

export interface ClientCreate extends ClientBase {}

export interface ClientUpdate extends Partial<ClientBase> {
  financial_data?: any;
  retirement_plan?: any;
  education_plan?: any;
  insurance_plan?: any;
  tvm_plan?: any;
  asset_plan?: any;
  tax_plan?: any;
}

export interface ClientResponse extends ClientBase {
  id: number;
  created_at: string;
  updated_at?: string;
  financial_data?: any;
  retirement_plan?: any;
  education_plan?: any;
  insurance_plan?: any;
  tvm_plan?: any;
  asset_plan?: any;
  tax_plan?: any;
}

export const calcApi = {
  // TVM Tools
  calculateFv: (data: TvmRequest) => 
    api.post('/tools/calculate/fv', data),
  calculatePv: (data: TvmRequest) => 
    api.post('/tools/calculate/pv', data),
  calculatePmt: (data: TvmRequest) => 
    api.post('/tools/calculate/pmt', data),

  projectAssets: (data: { assets: AssetItem[]; years: number }) =>
    api.post<AssetProjectionResponse>('/tools/asset-projection', data),
  
  // Financial Analysis
  analyzeFinancials: (data: FinancialReportRequest) =>
    api.post<FinancialMetrics>('/financials/analyze', data),
    
  // Wealth Projection
  getWealthProjection: (params: ProjectionParams) =>
    api.post<ProjectionResponse>('/projections/calculate', params),

  // Planners
  analyzeRetirement: (goal: RetirementGoal) =>
    api.post<RetirementAnalysis>('/planners/retirement', goal),
  
  estimateLaborPension: (data: LaborPensionEstimate) =>
    api.post<LaborPensionResult>('/planners/labor-pension/estimate', data),

  estimateLaborInsurance: (data: LaborInsuranceEstimate) =>
    api.post<LaborInsuranceResult>('/planners/labor-insurance/estimate', data),
    
  analyzeEducation: (goal: ChildEducationGoal) =>
    api.post<EducationAnalysis>('/planners/education', goal),

  getEducationGoals: (clientId: number) =>
    api.get<EducationGoalDB[]>(`/clients/${clientId}/education-goals`),

  saveEducationGoals: (clientId: number, goals: EducationGoalDB[]) =>
    api.put(`/clients/${clientId}/education-goals`, { goals }),

  analyzeInsuranceGap: (data: InsuranceNeeds) =>
    api.post<InsuranceGapAnalysis>('/planners/insurance', data),
  
  analyzeDisabilityGap: (data: DisabilityGapRequest) =>
    api.post('/planners/insurance/disability', data),
  
  analyzeMedicalGap: (data: MedicalGapRequest) =>
    api.post('/planners/insurance/medical', data),
  
  analyzeAccidentGap: (data: AccidentGapRequest) =>
    api.post('/planners/insurance/accident', data),

  // Tax
  analyzeTax: (data: TaxReportRequest) =>
    api.post<TaxReportResponse>('/tax/', data),

  // CRM
  listClients: () =>
    api.get<ClientResponse[]>('/clients/'),
  createClient: (data: ClientCreate) =>
    api.post<ClientResponse>('/clients/', data),
  getClient: (id: number) =>
    api.get<ClientResponse>(`/clients/${id}`),
  updateClient: (id: number, data: ClientUpdate) =>
    api.patch<ClientResponse>(`/clients/${id}`, data),
  deleteClient: (id: number) =>
    api.delete(`/clients/${id}`),

  getAdvisorReport: (clientId: number) =>
    api.get<AdvisorReport>(`/reports/client/${clientId}`),
};
