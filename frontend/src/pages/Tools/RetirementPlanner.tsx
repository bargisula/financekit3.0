import React, { useState, useEffect } from 'react';
import { 
  calcApi, RetirementGoal, RetirementAnalysis, 
  LaborPensionResult, LaborInsuranceResult, AssetAllocationNote 
} from '../../api/calcApi';
import { 
  TrendingUp, Wallet, PieChart, Info, Landmark, 
  Activity, Calendar, PiggyBank, Briefcase,
  CheckCircle2, ChevronDown, ChevronUp, Play, Check, Save
} from 'lucide-react';
import { 
  AreaChart, Area, Line, XAxis, YAxis, CartesianGrid, 
  Tooltip as RechartsTooltip, ResponsiveContainer, ReferenceLine
} from 'recharts';
import { formatCurrency, formatCurrencyShort } from '../../utils/format';
import { useClient } from '../../context/ClientContext';
import { toast } from 'react-hot-toast';

const RetirementPlanner: React.FC = () => {
  const { selectedClient } = useClient();
  const [goal, setGoal] = useState<RetirementGoal>({
    current_age: 35,
    retirement_age: 65,
    life_expectancy: 90,
    monthly_spending_today: 50000,
    inflation_rate: 2.0,
    investment_return_rate: 6.0,
    current_savings: 1000000,
    labor_insurance_monthly: 18000,
    labor_pension_monthly: 12000
  });

  const [analysis, setAnalysis] = useState<RetirementAnalysis | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // --- Labor Helper States ---
  const [showLaborHelper, setShowLaborHelper] = useState(false);
  const [laborInput, setLaborInput] = useState({
    current_monthly_salary: 60000,
    years_of_service: 10,
    salary_growth_rate: 0.5,
    employer_contribution_rate: 6.0,
    employee_contribution_rate: 0.0,
    guaranteed_return: 2.0,
    payout_years: 20,
    annuity_return: 2.0,
  });
  const [laborResult, setLaborResult] = useState<LaborPensionResult | null>(null);
  const [isLaborLoading, setIsLaborLoading] = useState(false);

  // --- Labor Insurance States (CONTENT-10) ---
  const [showInsHelper, setShowInsHelper] = useState(false);
  const [insInput, setInsInput] = useState({
    monthly_insured_salary: 45800,
    total_insured_years: 30,
  });
  const [insResult, setInsResult] = useState<LaborInsuranceResult | null>(null);
  const [isInsLoading, setIsInsLoading] = useState(false);

  // Sync with selected client
  useEffect(() => {
    if (selectedClient?.financial_data) {
      const fd = selectedClient.financial_data;
      const currentAssets = fd.metrics?.total_assets || 0;
      const monthlySpending = (fd.expenses?.housing || 0) + (fd.expenses?.food || 0) + (fd.expenses?.transportation || 0) + (fd.expenses?.entertainment || 0) + (fd.expenses?.other_expenses || 0);

      setGoal(prev => ({
        ...prev,
        current_savings: currentAssets,
        monthly_spending_today: monthlySpending || 50000
      }));
      
      setLaborInput(prev => ({
        ...prev,
        current_monthly_salary: fd.income?.monthly_salary || 60000
      }));
    }
  }, [selectedClient?.id]);

  const handleSave = async () => {
    if (!selectedClient) {
      toast.error('請先選擇客戶');
      return;
    }
    try {
      await calcApi.updateClient(selectedClient.id, { retirement_plan: goal });
      toast.success('退休規劃已儲存至客戶檔案');
    } catch {
      toast.error('儲存失敗');
    }
  };

  const calculateRetirement = async () => {
    setIsLoading(true);
    try {
      const response = await calcApi.analyzeRetirement(goal);
      setAnalysis(response.data);
    } catch (error) {
      console.error("Analysis failed", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleLaborEstimate = async () => {
    setIsLaborLoading(true);
    try {
      const years_to_retirement = goal.retirement_age - goal.current_age;
      const response = await calcApi.estimateLaborPension({
        ...laborInput,
        years_to_retirement,
      });
      setLaborResult(response.data);
    } catch (error) {
      console.error("Labor estimate failed", error);
    } finally {
      setIsLaborLoading(false);
    }
  };

  const applyLaborPension = () => {
    if (laborResult) {
      setGoal(prev => ({ ...prev, labor_pension_monthly: laborResult.monthly_pension }));
      setShowLaborHelper(false);
    }
  };

  const handleInsEstimate = async () => {
    setIsInsLoading(true);
    try {
      const response = await calcApi.estimateLaborInsurance(insInput);
      setInsResult(response.data);
    } catch (error) {
      console.error("Labor insurance estimate failed", error);
    } finally {
      setIsInsLoading(false);
    }
  };

  const applyLaborInsurance = () => {
    if (insResult) {
      setGoal(prev => ({ ...prev, labor_insurance_monthly: insResult.monthly_pension }));
      setShowInsHelper(false);
    }
  };

  useEffect(() => {
    calculateRetirement();
  }, []);

  const handleInputChange = (field: keyof RetirementGoal, value: string | number) => {
    const numValue = typeof value === 'string' ? parseFloat(value.replace(/,/g, '')) || 0 : value;
    setGoal(prev => ({ ...prev, [field]: numValue }));
  };

  // Find the age when passive income exceeds spending (Financial Freedom)
  const financialFreedomAge = analysis?.timeline.find(d => d.passive_income_monthly * 12 >= d.annual_spending)?.age;
  const yearsToRetirement = goal.retirement_age - goal.current_age;

  return (
    <div className="space-y-8 pb-20 font-sans">
      
      {/* Empty State Warning */}
      {!selectedClient && (
        <div className="bg-warn-50 border border-warn-200 rounded-2xl p-4 flex items-center gap-3 text-warn-800 text-xs font-bold">
          <Info size={16} className="text-warn-500" />
          尚未選擇服務對象，目前顯示示範數據。請先從「客戶管理中心」選擇或新增客戶。
        </div>
      )}

      {/* Page Header */}
      <div className="flex flex-col xl:flex-row xl:items-center justify-between gap-6">
        <div>
          <h1 className="text-3xl font-black text-surface-900 tracking-tight flex items-center gap-3">
            <Landmark className="text-royal-600" size={32} /> 退休缺口與金流規劃
          </h1>
          <p className="text-sm font-bold text-surface-400 uppercase tracking-widest mt-2">Retirement Gap & Cashflow Strategy</p>
        </div>
        <div className="flex flex-col sm:flex-row gap-3">
          <button 
            onClick={handleSave}
            disabled={!selectedClient}
            className="flex items-center justify-center gap-2 px-6 py-4 bg-white border border-surface-200 text-surface-600 rounded-2xl text-[11px] font-black uppercase tracking-widest hover:bg-surface-50 transition-all shadow-sm disabled:opacity-50"
          >
            <Save size={16} /> 儲存至客戶檔案
          </button>
          <button 
            onClick={calculateRetirement}
            disabled={isLoading}
            className="flex items-center justify-center gap-3 px-8 py-4 bg-royal-600 text-white rounded-2xl text-[11px] font-black uppercase tracking-widest hover:bg-royal-700 transition-all shadow-xl shadow-royal-600/25 disabled:opacity-50"
          >
            <Activity size={18} className={isLoading ? 'animate-spin' : ''} /> 
            {isLoading ? '分析中...' : '重新計算退休路徑'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-8">
        
        {/* Left Column: Input Controls */}
        <div className="xl:col-span-4 space-y-6">
          <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card">
            <h3 className="text-xs font-black text-surface-400 uppercase tracking-widest mb-8 flex items-center gap-2">
              <Briefcase size={16} className="text-royal-500" /> 基本參數設定
            </h3>
            
            <div className="space-y-6">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <DenseInput 
                  label="目前年齡" value={goal.current_age} 
                  onChange={(v: any) => handleInputChange('current_age', v)} 
                  icon={<Calendar size={14} />}
                />
                <DenseInput 
                  label="退休年齡" value={goal.retirement_age} 
                  onChange={(v: any) => handleInputChange('retirement_age', v)}
                  icon={<Calendar size={14} />}
                />
              </div>

              <DenseInput 
                label="預計領取至幾歲" value={goal.life_expectancy} 
                onChange={(v: any) => handleInputChange('life_expectancy', v)}
                icon={<Calendar size={14} />}
              />

              <div className="h-px bg-surface-100 my-2"></div>

              <DenseInput 
                label="退休後每月支出 (現值)" value={goal.monthly_spending_today} 
                onChange={(v: any) => handleInputChange('monthly_spending_today', v)}
                unit="TWD"
              />

              <div className="grid grid-cols-2 gap-4">
                <DenseInput 
                  label="預期通膨 (%)" value={goal.inflation_rate} 
                  onChange={(v: any) => handleInputChange('inflation_rate', v)}
                  unit="%"
                />
                <DenseInput 
                  label="投資報酬 (%)" value={goal.investment_return_rate} 
                  onChange={(v: any) => handleInputChange('investment_return_rate', v)}
                  unit="%"
                />
              </div>

              <div className="h-px bg-surface-100 my-2"></div>

              <h3 className="text-[10px] font-black text-surface-400 uppercase tracking-widest mb-2">政府年金估計 (每月)</h3>
              <div className="space-y-3">
                <DenseInput 
                  label="勞保年金" value={goal.labor_insurance_monthly} 
                  onChange={(v: any) => handleInputChange('labor_insurance_monthly', v)}
                  unit="TWD" color="success"
                />
                
                {/* Labor Insurance Helper (CONTENT-10) */}
                <div 
                  onClick={() => setShowInsHelper(!showInsHelper)}
                  className="flex items-center justify-between p-3 bg-surface-50 border border-surface-200 rounded-xl cursor-pointer hover:border-royal-300 transition-all group"
                >
                  <div className="flex items-center gap-2">
                    <Activity size={14} className="text-royal-500" />
                    <span className="text-[10px] font-black text-surface-700 uppercase tracking-widest">勞保老年年金試算</span>
                  </div>
                  {showInsHelper ? <ChevronUp size={14} className="text-surface-400" /> : <ChevronDown size={14} className="text-surface-400" />}
                </div>

                {showInsHelper && (
                  <div className="p-5 bg-surface-50/50 border border-surface-200 rounded-2xl space-y-4 animate-in slide-in-from-top-2 duration-200">
                    <DenseInput label="月投保薪資" value={insInput.monthly_insured_salary} onChange={(v: any) => setInsInput({...insInput, monthly_insured_salary: parseFloat(v)||0})} unit="TWD" />
                    <DenseInput label="預計總投保年資" value={insInput.total_insured_years} onChange={(v: any) => setInsInput({...insInput, total_insured_years: parseInt(v)||0})} unit="年" />
                    <button 
                      onClick={handleInsEstimate}
                      disabled={isInsLoading}
                      className="w-full py-2.5 bg-navy-950 text-white rounded-xl text-[10px] font-black uppercase tracking-widest hover:bg-black transition-all flex items-center justify-center gap-2"
                    >
                      {isInsLoading ? <Activity size={12} className="animate-spin" /> : <Play size={12} />} 執行試算
                    </button>

                    {insResult && (
                      <div className="pt-4 border-t border-surface-200 space-y-3">
                        <div className="flex justify-between items-center text-[10px] font-bold text-surface-500">
                          <span>公式一: {formatCurrency(insResult.formula1_monthly)}</span>
                          <span>公式二: {formatCurrency(insResult.formula2_monthly)}</span>
                        </div>
                        <div className="flex justify-between items-center">
                          <span className="text-[10px] font-bold text-surface-500">每月可領 (取高)</span>
                          <span className="text-xs font-black text-royal-600">{formatCurrency(insResult.monthly_pension)}</span>
                        </div>
                        <p className="text-[9px] text-surface-400 italic leading-tight">{insResult.note}</p>
                        <button 
                          onClick={applyLaborInsurance}
                          className="w-full py-2 bg-royal-100 text-royal-600 rounded-xl text-[10px] font-black uppercase tracking-widest hover:bg-royal-200 transition-all flex items-center justify-center gap-2"
                        >
                          <Check size={12} /> 套用至退休規劃
                        </button>
                      </div>
                    )}
                  </div>
                )}
              </div>

              {/* Labor Helper (CONTENT-07) */}
              <div className="space-y-3">
                <div 
                  onClick={() => setShowLaborHelper(!showLaborHelper)}
                  className="flex items-center justify-between p-3 bg-surface-50 border border-surface-200 rounded-xl cursor-pointer hover:border-royal-300 transition-all group"
                >
                  <div className="flex items-center gap-2">
                    <Activity size={14} className="text-royal-500" />
                    <span className="text-[10px] font-black text-surface-700 uppercase tracking-widest">勞退新制試算輔助</span>
                  </div>
                  {showLaborHelper ? <ChevronUp size={14} className="text-surface-400" /> : <ChevronDown size={14} className="text-surface-400" />}
                </div>

                {showLaborHelper && (
                  <div className="p-5 bg-surface-50/50 border border-surface-200 rounded-2xl space-y-4 animate-in slide-in-from-top-2 duration-200">
                    <p className="text-[10px] text-surface-400 leading-relaxed mb-3">
                      ※「現在月薪」為目前薪資，系統將回推歷史提撥並推算未來提撥。
                      總計算年數 = 已工作年資 + 距退休年數。
                      若與勞動部試算比較，請設已工作年資為 0，距退休年數為預計總年資。
                    </p>
                    <div className="grid grid-cols-2 gap-3">
                      <DenseInput label="現在月薪" value={laborInput.current_monthly_salary} onChange={(v: any) => setLaborInput({...laborInput, current_monthly_salary: parseFloat(v)||0})} unit="TWD" />
                      <DenseInput label="已工作年資" value={laborInput.years_of_service} onChange={(v: any) => setLaborInput({...laborInput, years_of_service: parseInt(v)||0})} unit="年" />
                    </div>
                    <p className="text-[10px] text-royal-500 font-bold mt-1">
                      合計試算年數：{laborInput.years_of_service + yearsToRetirement} 年
                    </p>
                    <div className="grid grid-cols-2 gap-3">
                      <DenseInput label="薪資成長" value={laborInput.salary_growth_rate} onChange={(v: any) => setLaborInput({...laborInput, salary_growth_rate: parseFloat(v)||0})} unit="%" />
                      <DenseInput label="領取年數" value={laborInput.payout_years} onChange={(v: any) => setLaborInput({...laborInput, payout_years: parseInt(v)||0})} unit="年" />
                    </div>
                    <button 
                      onClick={handleLaborEstimate}
                      disabled={isLaborLoading}
                      className="w-full py-2.5 bg-navy-950 text-white rounded-xl text-[10px] font-black uppercase tracking-widest hover:bg-black transition-all flex items-center justify-center gap-2"
                    >
                      {isLaborLoading ? <Activity size={12} className="animate-spin" /> : <Play size={12} />} 執行試算
                    </button>

                    {laborResult && (
                      <div className="pt-4 border-t border-surface-200 space-y-3">
                        <div className="flex justify-between items-center">
                          <span className="text-[10px] font-bold text-surface-500">退休時帳戶總額</span>
                          <span className="text-xs font-black text-surface-900">{formatCurrency(laborResult.total_accumulated)}</span>
                        </div>
                        <div className="flex justify-between items-center">
                          <span className="text-[10px] font-bold text-surface-500">年金每月可領</span>
                          <span className="text-xs font-black text-royal-600">{formatCurrency(laborResult.monthly_pension)}</span>
                        </div>
                        <button 
                          onClick={applyLaborPension}
                          className="w-full py-2 bg-royal-100 text-royal-600 rounded-xl text-[10px] font-black uppercase tracking-widest hover:bg-royal-200 transition-all flex items-center justify-center gap-2"
                        >
                          <Check size={12} /> 套用至退休規劃
                        </button>
                      </div>
                    )}
                  </div>
                )}
              </div>

              <DenseInput 
                label="勞退年金" value={goal.labor_pension_monthly} 
                onChange={(v: any) => handleInputChange('labor_pension_monthly', v)}
                unit="TWD" color="success"
              />

              <DenseInput 
                label="現有退休準備金" value={goal.current_savings} 
                onChange={(v: any) => handleInputChange('current_savings', v)}
                unit="TWD" color="royal"
              />
            </div>
          </div>
        </div>

        {/* Right Column: Results & Visualization */}
        <div className="xl:col-span-8 space-y-8">
          
          {/* Key Metric Cards */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <ResultCard 
              label="退休金總需求" 
              value={formatCurrency(analysis?.required_fund_at_retirement || 0)}
              desc="考慮退休時點的通膨現值"
              status="royal"
              icon={<TrendingUp size={20} />}
            />
            <ResultCard 
              label="預估資金缺口" 
              value={formatCurrency(analysis?.gap_total || 0)}
              desc={analysis && analysis.gap_total > 0 ? "需補足之資本額" : "目標已達成"}
              status={analysis && analysis.gap_total > 0 ? "danger" : "success"}
              icon={<PieChart size={20} />}
            />
            <ResultCard 
              label="每月需存入" 
              value={formatCurrency(analysis?.monthly_savings_needed || 0)}
              desc="達成目標所需的投資儲蓄"
              status="warn"
              icon={<PiggyBank size={20} />}
            />
          </div>

          {/* Chart Section */}
          <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card relative overflow-hidden">
            <div className="flex flex-col md:flex-row md:items-center justify-between mb-10 gap-4">
              <div>
                <h3 className="text-xl font-black text-surface-900 tracking-tight">退休資產水位預測</h3>
                <p className="text-xs font-bold text-surface-400 uppercase tracking-widest mt-1">Wealth accumulation & Decumulation</p>
              </div>
              <div className="flex flex-wrap gap-x-6 gap-y-2">
                 <div className="flex items-center gap-2">
                    <div className="w-3 h-1 rounded-full bg-royal-500"></div>
                    <span className="text-[10px] font-black text-surface-500 uppercase">總資產價值</span>
                 </div>
                 <div className="flex items-center gap-2">
                    <div className="w-3 h-1 border-t-2 border-dashed border-danger-500"></div>
                    <span className="text-[10px] font-black text-surface-500 uppercase">年度支出水位</span>
                 </div>
              </div>
            </div>

            <div className="h-[260px] sm:h-[350px] xl:h-[450px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={analysis?.timeline} margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
                  <defs>
                    <linearGradient id="colorAssets" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.2}/>
                      <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                  <XAxis 
                    dataKey="age" 
                    axisLine={false} 
                    tickLine={false} 
                    tick={{ fontSize: 10, fontWeight: 700, fill: '#94a3b8' }}
                    dy={10}
                    label={{ value: '年齡', position: 'insideBottomRight', offset: -10, fontSize: 10, fontWeight: 700, fill: '#94a3b8' }}
                  />
                  <YAxis 
                    axisLine={false} 
                    tickLine={false} 
                    tickFormatter={(val) => formatCurrencyShort(val)}
                    tick={{ fontSize: 10, fontWeight: 700, fill: '#94a3b8' }}
                  />
                  <RechartsTooltip 
                    content={<CustomTooltip />}
                  />
                  
                  <ReferenceLine 
                    x={goal.retirement_age} 
                    stroke="#64748b" 
                    strokeDasharray="5 5" 
                    label={{ position: 'top', value: `退休點 (${goal.retirement_age}歲)`, fill: '#64748b', fontSize: 10, fontWeight: 800 }} 
                  />

                  {financialFreedomAge && (
                    <ReferenceLine 
                      x={financialFreedomAge} 
                      stroke="#10b981" 
                      strokeDasharray="3 3" 
                      label={{ position: 'bottom', value: '財務自由點', fill: '#10b981', fontSize: 10, fontWeight: 800 }} 
                    />
                  )}

                  <Area 
                    type="monotone" 
                    dataKey="total_assets" 
                    name="總資產"
                    stroke="#2563eb" 
                    strokeWidth={3}
                    fillOpacity={1} 
                    fill="url(#colorAssets)" 
                  />
                  
                  <Line
                    type="monotone"
                    dataKey="annual_spending"
                    name="年度支出"
                    stroke="#ef4444"
                    strokeWidth={2}
                    strokeDasharray="6 3"
                    dot={false}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>

            {/* Advisory Insights */}
            <div className="mt-10 pt-10 border-t border-surface-100 grid grid-cols-1 md:grid-cols-2 gap-10">
              <div className="space-y-4">
                 <h4 className="text-[11px] font-black text-surface-900 uppercase tracking-widest flex items-center gap-2">
                    <Activity size={16} className="text-royal-600" /> 核心診斷意見
                 </h4>
                 <div className="bg-surface-50 p-6 rounded-2xl border border-surface-100">
                    <p className="text-sm text-surface-600 leading-relaxed italic">
                      您的所得替代率約為 <span className="text-royal-600 font-black">{analysis?.replacement_rate}%</span>。
                      {analysis && analysis.gap_total > 0 
                        ? `目前仍有約 ${formatCurrencyShort(analysis.gap_total)} 的缺口。建議可適度提升投資報酬率預期，或每個月增加 ${formatCurrency(analysis.monthly_savings_needed)} 的定期定額投資。`
                        : "目前的資產配置與儲蓄進度足以支撐您的退休理想生活。建議可考慮更穩健的資產配置以防禦通膨風險。"}
                    </p>
                    <p className="text-[10px] text-surface-400 mt-4 leading-relaxed">
                      ※ 被動收入為估算值，實際金額隨每年資產餘額而變動。
                    </p>
                 </div>
              </div>
              <div className="space-y-4">
                 <h4 className="text-[11px] font-black text-surface-900 uppercase tracking-widest flex items-center gap-2">
                    <Info size={16} className="text-royal-600" /> 風險與變數提示
                 </h4>
                 <ul className="space-y-3">
                   <li className="flex gap-3 text-xs text-surface-500 font-medium">
                     <CheckCircle2 size={14} className="text-royal-400 mt-0.5 shrink-0" />
                     若通膨率每上升 0.5%，退休金需求將增加約 12-15%。
                   </li>
                   <li className="flex gap-3 text-xs text-surface-500 font-medium">
                     <CheckCircle2 size={14} className="text-royal-400 mt-0.5 shrink-0" />
                     勞保年金估計值可能隨政策調整，建議保持 20% 的安全邊際。
                   </li>
                 </ul>
              </div>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
};

// --- Sub-components ---

const CustomTooltip = ({ active, payload, label }: any) => {
  if (active && payload && payload.length) {
    const data = payload[0].payload;
    return (
      <div className="bg-white p-4 rounded-2xl border border-surface-200 shadow-panel">
        <p className="text-xs font-black text-surface-900 mb-3 border-b border-surface-100 pb-2">{label} 歲 ({data.year} 年)</p>
        <div className="space-y-2">
          <div className="flex items-center justify-between gap-8">
            <span className="text-[10px] font-black text-surface-400 uppercase">總資產價值</span>
            <span className="text-xs font-black text-royal-600">{formatCurrency(data.total_assets)}</span>
          </div>
          <div className="flex items-center justify-between gap-8">
            <span className="text-[10px] font-black text-surface-400 uppercase">預估年支出</span>
            <span className="text-xs font-black text-danger-600">{formatCurrency(data.annual_spending)}</span>
          </div>
          {data.is_retired && (
            <div className="flex items-center justify-between gap-8">
              <span className="text-[10px] font-black text-surface-400 uppercase">本年資產理論孳息</span>
              <span className="text-xs font-black text-success-600">{formatCurrency(data.passive_income_monthly * 12)}</span>
            </div>
          )}
        </div>
      </div>
    );
  }
  return null;
};

const DenseInput = ({ label, value, onChange, unit, icon, color = 'surface' }: any) => {
  const [isFocused, setIsFocused] = useState(false);
  const displayValue = isFocused ? (value === 0 ? '' : value.toString()) : (value === 0 ? '0' : new Intl.NumberFormat('en-US').format(value));

  const focusColors: any = {
    surface: 'focus-within:border-surface-400',
    royal: 'focus-within:border-royal-500',
    success: 'focus-within:border-success-500',
  };

  return (
    <div className="space-y-1.5 group">
      <label className="text-[10px] font-black text-surface-500 uppercase tracking-widest ml-1">{label}</label>
      <div className={`relative flex items-center border border-surface-200 bg-surface-50/50 rounded-xl px-4 py-2.5 transition-all ${focusColors[color]}`}>
        {icon && <span className="text-surface-300 mr-2">{icon}</span>}
        <input 
          type="text"
          value={displayValue}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          onChange={(e) => {
            const val = e.target.value.replace(/,/g, '');
            if (val === '' || /^\d*\.?\d*$/.test(val)) {
              onChange(val);
            }
          }}
          className="w-full bg-transparent text-xs font-black outline-none text-surface-800 placeholder:text-surface-200"
        />
        {unit && <span className="text-[10px] font-black text-surface-300 ml-2 uppercase">{unit}</span>}
      </div>
    </div>
  );
};


const ResultCard = ({ label, value, desc, status, icon }: any) => {
  const stripeColors: any = {
    royal: 'border-royal-500',
    success: 'border-success-500',
    warn: 'border-warn-500',
    danger: 'border-danger-500',
  };

  const badgeStyles: any = {
    royal: 'bg-royal-50 text-royal-600',
    success: 'bg-success-50 text-success-600',
    warn: 'bg-warn-50 text-warn-600',
    danger: 'bg-danger-50 text-danger-600',
  };

  return (
    <div className={`p-6 rounded-2xl border border-surface-200 bg-white shadow-card hover:shadow-card-hover border-l-[3px] ${stripeColors[status]} transition-all group`}>
      <div className="flex justify-between items-start mb-4">
        <div className="p-2 bg-surface-50 border border-surface-100 rounded-xl text-surface-400 group-hover:text-royal-500 transition-colors">
          {icon}
        </div>
      </div>
      <div>
        <p className="text-[10px] font-black text-surface-500 uppercase tracking-widest mb-1">{label}</p>
        <p className={`text-2xl font-black tracking-tight ${status === 'danger' ? 'text-danger-600' : 'text-surface-900'}`}>{value}</p>
      </div>
      <div className="mt-4 flex items-center">
        <span className={`text-[10px] font-black px-2 py-0.5 rounded-full uppercase tracking-tighter ${badgeStyles[status]}`}>
          {desc}
        </span>
      </div>
    </div>
  );
};


export default RetirementPlanner;
