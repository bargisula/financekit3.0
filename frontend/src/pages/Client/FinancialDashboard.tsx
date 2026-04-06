import React, { useState, useEffect, useMemo } from 'react';
import { 
  Wallet, TrendingDown, Landmark, PieChart as PieChartIcon, 
  ArrowUpRight, Activity, Percent, Info, ChevronDown, Download,
  CheckCircle2, AlertTriangle, XCircle
} from 'lucide-react';
import { 
  PieChart, Pie, Cell, ResponsiveContainer, Tooltip as RechartsTooltip
} from 'recharts';
import {
  calcApi, FinancialAssets, FinancialLiabilities,
  FinancialIncome, FinancialExpenses, FinancialMetrics, ProjectionResponse
} from '../../api/calcApi';
import { useClient } from '../../context/ClientContext';
import { formatCurrency, formatPercent, formatRatio } from '../../utils/format';

interface Props {
  onNavigate?: (tab: 'clients' | 'financials' | 'insurance' | 'retirement' | 'education' | 'tvm' | 'tax') => void;
}

const FinancialDashboard: React.FC<Props> = ({ onNavigate }) => {
  const { selectedClient, setSelectedClient } = useClient();

  // --- States ---
  const [assets, setAssets] = useState<FinancialAssets>({
    cash_savings: 0,
    stocks: 0,
    mutual_funds: 0,
    bonds: 0,
    real_estate: 0,
    insurance_cash_value: 0,
    retirement_accounts: 0,
    other_assets: 0
  });

  const [liabilities, setLiabilities] = useState<FinancialLiabilities>({
    mortgage: 0,
    car_loan: 0,
    credit_card_debt: 0,
    student_loan: 0,
    personal_loan: 0,
    other_debt: 0
  });

  const [income, setIncome] = useState<FinancialIncome>({
    monthly_salary: 0,
    bonus_annual: 0,
    spouse_income: 0,
    investment_income: 0,
    rental_income: 0,
    other_income: 0
  });

  const [expenses, setExpenses] = useState<FinancialExpenses>({
    housing: 0,
    food: 0,
    transportation: 0,
    entertainment: 0,
    insurance: 0,
    education: 0,
    healthcare: 0,
    other_expenses: 0
  });

  const [metrics, setMetrics] = useState<FinancialMetrics | null>(null);
  const [projection, setProjection] = useState<ProjectionResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // Load data when selected client changes
  useEffect(() => {
    if (selectedClient?.financial_data) {
      const data = selectedClient.financial_data;
      if (data.assets) setAssets(data.assets);
      if (data.liabilities) setLiabilities(data.liabilities);
      if (data.income) setIncome(data.income);
      if (data.expenses) setExpenses(data.expenses);
    } else {
      // Default placeholder data if no client selected or no data
      setAssets({
        cash_savings: 500000, stocks: 1200000, mutual_funds: 300000, bonds: 200000,
        real_estate: 12000000, insurance_cash_value: 800000, retirement_accounts: 500000, other_assets: 0
      });
      setLiabilities({
        mortgage: 6500000, car_loan: 0, credit_card_debt: 12000, student_loan: 0, personal_loan: 0, other_debt: 0
      });
      setIncome({
        monthly_salary: 85000, bonus_annual: 250000, spouse_income: 65000, investment_income: 15000, rental_income: 0, other_income: 0
      });
      setExpenses({
        housing: 35000, food: 15000, transportation: 8000, entertainment: 10000, insurance: 12000, education: 5000, healthcare: 3000, other_expenses: 5000
      });
    }
  }, [selectedClient?.id]);

  const calculateMetrics = async () => {
    setIsLoading(true);
    try {
      const financial_data = { assets, liabilities, income, expenses };
      const response = await calcApi.analyzeFinancials(financial_data);
      setMetrics(response.data);

      // Save to backend if a client is selected
      if (selectedClient) {
        const updatedClient = await calcApi.updateClient(selectedClient.id, {
          financial_data: financial_data
        });
        setSelectedClient(updatedClient.data);
      }
    } catch (error) {
      console.error("Failed to analyze or save financials:", error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => { 
    if (assets.cash_savings > 0 || selectedClient) {
      calculateMetrics(); 
    }
  }, [selectedClient?.id]);

  // UI-02: Dynamic Scores (Updated for DESIGN-06)
  const dynamicScores = useMemo(() => {
    if (!metrics) return { growth: 0, protection: 0, tax: 0, total: 0 };
    
    // 資產增長動力: Based on savings rate
    let growth = Math.min(100, (metrics.savings_rate / 30) * 100);

    // 風險防護機制: Based on liquidity ratio
    let protection = Math.min(100, (metrics.liquidity_ratio / 3) * 100);

    // 稅務優化空間: Based on debt to asset ratio (placeholder logic)
    let tax = Math.max(0, 100 - (metrics.debt_to_asset_ratio));

    const total = Math.round((growth + protection + tax) / 3);

    return { growth: Math.round(growth), protection: Math.round(protection), tax: Math.round(tax), total };
  }, [metrics]);

  const handleInputChange = (setter: React.Dispatch<React.SetStateAction<any>>, field: string, value: string) => {
    const numValue = parseFloat(value.replace(/,/g, '')) || 0;
    setter((prev: any) => ({ ...prev, [field]: numValue }));
  };

  const assetData = [
    { name: '現金/存款', value: assets.cash_savings, color: '#3b82f6' }, // royal-500
    { name: '證券投資', value: assets.stocks + assets.mutual_funds + assets.bonds, color: '#10b981' }, // success-500
    { name: '不動產', value: assets.real_estate, color: '#6366f1' },
    { name: '其他資產', value: assets.insurance_cash_value + assets.retirement_accounts, color: '#94a3b8' }, // surface-400
  ].filter(d => d.value > 0);

  return (
    <div className="space-y-6">
      
      {!selectedClient && (
        <div className="bg-warn-50 border border-warn-200 rounded-2xl p-4 flex items-center gap-3 text-warn-800 text-xs font-bold">
          <Info size={16} className="text-warn-500" />
          尚未選擇服務對象，目前顯示示範數據。請先從「客戶管理中心」選擇或新增客戶。
        </div>
      )}

      {/* --- Top Bar: Summary & Actions --- */}
      <div className="flex flex-col xl:flex-row xl:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-black text-surface-900 tracking-tight">
            {selectedClient ? `${selectedClient.name} 的資產分析` : "資產負債分析中心"}
          </h1>
          <p className="text-xs font-bold text-surface-400 uppercase tracking-widest mt-1">Institutional Grade Financial Diagnostic</p>
        </div>
        <div className="flex items-center gap-3">
           <button className="flex items-center gap-2 px-4 py-2.5 bg-white border border-surface-200 rounded-xl text-xs font-bold uppercase tracking-widest text-surface-600 hover:bg-surface-50 hover:border-surface-300 transition-all shadow-sm">
              <Download size={14} /> 匯出報告
           </button>
           <button 
              onClick={calculateMetrics}
              disabled={isLoading}
              className="flex items-center gap-2 px-6 py-2.5 bg-royal-600 text-white rounded-xl text-xs font-bold uppercase tracking-widest hover:bg-royal-700 transition-all shadow-lg shadow-royal-600/20 disabled:opacity-50"
           >
              <Activity size={14} /> {isLoading ? '分析中...' : '執行即時診斷'}
           </button>
        </div>
      </div>

      {/* --- Key Performance Indicators --- */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPIBox 
          label="淨資產值 (Net Worth)" 
          value={metrics ? formatCurrency(metrics.net_worth) : "---"} 
          trend="正常增長中" 
          status="royal"
          icon={<Landmark size={16} />}
        />
        <KPIBox 
          label="月度儲蓄率" 
          value={metrics ? formatPercent(metrics.savings_rate) : "---"} 
          trend={metrics && metrics.savings_rate >= 30 ? "已達標 (>30%)" : "建議提升儲蓄"} 
          status={metrics && metrics.savings_rate >= 30 ? 'success' : 'warn'}
          icon={<Percent size={16} />}
        />
        <KPIBox 
          label="流動性比率" 
          value={metrics ? formatRatio(metrics.liquidity_ratio) : "---"} 
          trend={metrics && metrics.liquidity_ratio >= 1.5 ? "安全水位" : "流動性不足"} 
          status={metrics && metrics.liquidity_ratio >= 1.5 ? 'success' : 'danger'}
          icon={<Activity size={16} />}
        />
        <KPIBox 
          label="財務自由度" 
          value={metrics ? formatPercent(metrics.financial_freedom_ratio) : "---"} 
          trend="被動收入覆蓋率" 
          status="royal"
          icon={<ArrowUpRight size={16} />}
        />
      </div>

      {/* --- Main Diagnostic Workspace --- */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
        
        {/* Left Column: Asset & Liability Entry */}
        <div className="xl:col-span-8 space-y-6">
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Assets Card */}
            <div className="bg-white border border-surface-200 rounded-2xl overflow-hidden shadow-card">
              <div className="px-6 py-4 border-b border-surface-100 flex items-center justify-between bg-surface-50/50">
                <div className="flex items-center gap-2">
                  <Wallet className="text-royal-500" size={16} />
                  <span className="text-xs font-black uppercase tracking-widest text-surface-900">資產類別明細</span>
                </div>
                <span className="text-[10px] font-bold text-surface-400 bg-white px-2 py-0.5 rounded border border-surface-100 uppercase">Unit: TWD</span>
              </div>
              <div className="p-6 grid grid-cols-1 gap-4">
                <DenseInput label="現金與流動存款" value={assets.cash_savings} onChange={(v: any) => handleInputChange(setAssets, 'cash_savings', v)} />
                <div className="grid grid-cols-2 gap-4">
                  <DenseInput label="股票投資" value={assets.stocks} onChange={(v: any) => handleInputChange(setAssets, 'stocks', v)} />
                  <DenseInput label="基金投資" value={assets.mutual_funds} onChange={(v: any) => handleInputChange(setAssets, 'mutual_funds', v)} />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <DenseInput label="債券投資" value={assets.bonds} onChange={(v: any) => handleInputChange(setAssets, 'bonds', v)} />
                  <DenseInput label="不動產現值估計" value={assets.real_estate} onChange={(v: any) => handleInputChange(setAssets, 'real_estate', v)} />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <DenseInput label="保險現金價值" value={assets.insurance_cash_value} onChange={(v: any) => handleInputChange(setAssets, 'insurance_cash_value', v)} />
                  <DenseInput label="退休金帳戶" value={assets.retirement_accounts} onChange={(v: any) => handleInputChange(setAssets, 'retirement_accounts', v)} />
                </div>
              </div>
            </div>

            {/* Liabilities Card */}
            <div className="bg-white border border-surface-200 rounded-2xl overflow-hidden shadow-card">
              <div className="px-6 py-4 border-b border-surface-100 flex items-center justify-between bg-surface-50/50">
                <div className="flex items-center gap-2">
                  <TrendingDown className="text-danger-500" size={16} />
                  <span className="text-xs font-black uppercase tracking-widest text-surface-900">負債清單管理</span>
                </div>
                <span className="text-[10px] font-bold text-danger-400 bg-danger-50 px-2 py-0.5 rounded border border-danger-100 uppercase">Risk Tracking</span>
              </div>
              <div className="p-6 grid grid-cols-1 gap-4">
                <DenseInput label="房屋貸款餘額" value={liabilities.mortgage} onChange={(v: any) => handleInputChange(setLiabilities, 'mortgage', v)} color="danger" />
                <div className="grid grid-cols-2 gap-4">
                  <DenseInput label="信用貸款" value={liabilities.personal_loan} onChange={(v: any) => handleInputChange(setLiabilities, 'personal_loan', v)} color="danger" />
                  <DenseInput label="教育學貸" value={liabilities.student_loan} onChange={(v: any) => handleInputChange(setLiabilities, 'student_loan', v)} color="danger" />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <DenseInput label="信用卡未結帳款" value={liabilities.credit_card_debt} onChange={(v: any) => handleInputChange(setLiabilities, 'credit_card_debt', v)} color="danger" />
                  <DenseInput label="車貸餘額" value={liabilities.car_loan} onChange={(v: any) => handleInputChange(setLiabilities, 'car_loan', v)} color="danger" />
                </div>
                <DenseInput label="其他潛在債務" value={liabilities.other_debt} onChange={(v: any) => handleInputChange(setLiabilities, 'other_debt', v)} color="danger" />
              </div>
            </div>
          </div>

          {/* Cashflow Card (Wide) */}
          <div className="bg-white border border-surface-200 rounded-2xl overflow-hidden shadow-card">
            <div className="px-6 py-4 border-b border-surface-100 flex items-center gap-2 bg-surface-50/50">
              <ArrowUpRight className="text-success-500" size={16} />
              <span className="text-xs font-black uppercase tracking-widest text-surface-900">現金流量預測 (月度)</span>
            </div>
            <div className="p-6 grid grid-cols-1 lg:grid-cols-2 gap-10">
              <div className="space-y-4">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="text-xs font-black text-success-600 uppercase tracking-widest">收入來源分析</h4>
                  <span className="text-[10px] font-bold text-surface-400 italic uppercase">Expected monthly inflow</span>
                </div>
                <DenseInput label="主要薪資收入" value={income.monthly_salary} onChange={(v: any) => handleInputChange(setIncome, 'monthly_salary', v)} color="success" />
                <div className="grid grid-cols-2 gap-4">
                  <DenseInput label="獎金/年終(分攤)" value={income.bonus_annual / 12} onChange={(v: any) => handleInputChange(setIncome, 'bonus_annual', (parseFloat(v)*12).toString())} color="success" />
                  <DenseInput label="投資/租金收益" value={income.investment_income} onChange={(v: any) => handleInputChange(setIncome, 'investment_income', v)} color="success" />
                </div>
              </div>
              <div className="space-y-4 border-l border-surface-100 lg:pl-10">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="text-xs font-black text-warn-600 uppercase tracking-widest">支出結構分配</h4>
                  <span className="text-[10px] font-bold text-surface-400 italic uppercase">Mandatory & Discretionary</span>
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <DenseInput label="住房/水電支出" value={expenses.housing} onChange={(v: any) => handleInputChange(setExpenses, 'housing', v)} color="warn" />
                  <DenseInput label="保險費用" value={expenses.insurance} onChange={(v: any) => handleInputChange(setExpenses, 'insurance', v)} color="warn" />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <DenseInput label="飲食/生活" value={expenses.food} onChange={(v: any) => handleInputChange(setExpenses, 'food', v)} color="warn" />
                  <DenseInput label="交通/通訊" value={expenses.transportation} onChange={(v: any) => handleInputChange(setExpenses, 'transportation', v)} color="warn" />
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Visualizations & AI Insights */}
        <div className="xl:col-span-4 space-y-6">
          
          {/* Asset Allocation Chart */}
          <div className="bg-white border border-surface-200 rounded-2xl p-6 shadow-card">
            <h3 className="text-xs font-black uppercase tracking-widest text-surface-900 mb-6 flex items-center justify-between">
              資產配置權重 <PieChartIcon size={14} className="text-royal-500" />
            </h3>
            <div className="h-48 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={assetData}
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={70}
                    paddingAngle={4}
                    dataKey="value"
                  >
                    {assetData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} strokeWidth={0} />
                    ))}
                  </Pie>
                  <RechartsTooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-4 grid grid-cols-2 gap-x-4 gap-y-2">
              {assetData.map((item, i) => (
                <div key={i} className="flex items-center justify-between border-b border-surface-50 pb-1.5">
                  <div className="flex items-center gap-1.5">
                    <div className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: item.color }}></div>
                    <span className="text-xs font-bold text-surface-500">{item.name}</span>
                  </div>
                  <span className="text-xs font-black text-surface-800">{(item.value / (metrics?.total_assets || 1) * 100).toFixed(0)}%</span>
                </div>
              ))}
            </div>
          </div>

          {/* Scoreboard */}
          <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card overflow-hidden relative">
            <div className="relative z-10 flex flex-col items-center">
              <h3 className="text-xs font-black uppercase tracking-widest text-surface-500 mb-8 self-start">財務健康評分</h3>
              
              <div className="relative w-40 h-40 flex items-center justify-center mb-8">
                <svg className="w-full h-full -rotate-90">
                  <circle cx="80" cy="80" r="70" fill="none" stroke="#f1f5f9" strokeWidth="12" />
                  <circle
                    cx="80" cy="80" r="70" fill="none"
                    stroke={dynamicScores.total >= 80 ? '#10b981' : dynamicScores.total >= 60 ? '#3b82f6' : '#f59e0b'}
                    strokeWidth="12"
                    strokeDasharray={440}
                    strokeDashoffset={440 - (440 * dynamicScores.total) / 100}
                    strokeLinecap="round"
                    className="transition-all duration-1000 ease-out"
                  />
                </svg>
                <div className="absolute inset-0 flex flex-col items-center justify-center">
                  <span className="text-4xl font-black text-surface-900 tracking-tighter">{dynamicScores.total}</span>
                  <span className="text-[10px] font-black uppercase tracking-widest text-surface-400">
                    {dynamicScores.total >= 90 ? '卓越' : dynamicScores.total >= 70 ? '良好' : dynamicScores.total >= 50 ? '普通' : '待優化'}
                  </span>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3 w-full mb-8">
                <div className="bg-surface-50 rounded-2xl p-4 text-center border border-surface-100">
                  <p className="text-[10px] font-black text-surface-400 uppercase tracking-widest mb-1">資產增長</p>
                  <p className="text-lg font-black text-surface-900">{dynamicScores.growth}<span className="text-[10px] text-surface-400 ml-0.5">/100</span></p>
                </div>
                <div className="bg-surface-50 rounded-2xl p-4 text-center border border-surface-100">
                  <p className="text-[10px] font-black text-surface-400 uppercase tracking-widest mb-1">風險防護</p>
                  <p className="text-lg font-black text-surface-900">{dynamicScores.protection}<span className="text-[10px] text-surface-400 ml-0.5">/100</span></p>
                </div>
              </div>

              <div className="w-full bg-royal-50 border border-royal-100 rounded-2xl p-5 flex items-start gap-3">
                <div className="p-2 bg-white rounded-xl shadow-sm self-start text-royal-600 shrink-0">
                  <Info size={16} />
                </div>
                <p className="text-xs font-medium leading-relaxed text-royal-700 italic">
                  {metrics && metrics.debt_to_asset_ratio > 40 
                    ? "當前負債比率處於警戒水位，建議優先配置流動資產，以因應潛在波動。" 
                    : "資產結構極為健康。建議可適度提升投資資產權重，並針對高資產淨值進行稅務預先規劃。"}
                </p>
              </div>
            </div>
          </div>

          {/* Quick Tools Access */}
          <div className="bg-surface-100/50 border border-surface-200 rounded-2xl p-6">
            <h4 className="text-xs font-black text-surface-900 uppercase tracking-widest mb-4">後續建議操作</h4>
            <div className="space-y-2">
              <button 
                onClick={() => onNavigate?.('retirement')}
                className="w-full flex items-center justify-between p-4 bg-white border border-surface-200 rounded-xl hover:border-royal-300 transition-all group shadow-sm text-left"
              >
                <span className="text-xs font-black text-surface-700 uppercase tracking-tight">前往退休缺口試算</span>
                <ChevronDown size={14} className="-rotate-90 text-surface-300 group-hover:text-royal-600" />
              </button>
              <button 
                onClick={() => onNavigate?.('tvm')}
                className="w-full flex items-center justify-between p-4 bg-white border border-surface-200 rounded-xl hover:border-royal-300 transition-all group shadow-sm text-left"
              >
                <span className="text-xs font-black text-surface-700 uppercase tracking-tight">優化資產配置比例</span>
                <ChevronDown size={14} className="-rotate-90 text-surface-300 group-hover:text-royal-600" />
              </button>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
};

// --- Specialized UI Components ---

const KPIBox = ({ label, value, trend, status, icon }: any) => {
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
        <p className="text-xs font-semibold text-surface-500 uppercase tracking-wider mb-1">{label}</p>
        <p className={`text-2xl font-black tracking-tight ${status === 'danger' ? 'text-danger-600' : 'text-surface-900'}`}>{value}</p>
      </div>
      <div className="mt-4 flex items-center">
        <span className={`text-[10px] font-black px-2 py-0.5 rounded-full uppercase tracking-tighter ${badgeStyles[status]}`}>
          {trend}
        </span>
      </div>
    </div>
  );
};

const DenseInput = ({ label, value, onChange, color = 'royal' }: any) => {
  const [isFocused, setIsFocused] = useState(false);
  const displayValue = isFocused ? (value === 0 ? '' : value.toString()) : (value === 0 ? '0' : new Intl.NumberFormat('en-US').format(value));

  const focusColors: any = {
    royal: 'group-focus-within:border-royal-500',
    danger: 'group-focus-within:border-danger-500',
    success: 'group-focus-within:border-success-500',
    warn: 'group-focus-within:border-warn-500',
  };

  return (
    <div className="space-y-1.5 group">
      <label className="text-xs font-semibold text-surface-500 uppercase tracking-wider ml-1">{label}</label>
      <div className={`relative flex items-center border border-surface-200 bg-surface-50/50 rounded-xl px-4 py-2.5 transition-all ${focusColors[color]}`}>
        <span className="text-xs font-black text-surface-300 mr-2">$</span>
        <input 
          type="text"
          value={displayValue}
          placeholder="0"
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          onChange={(e) => {
            const val = e.target.value.replace(/,/g, '');
            if (val === '' || /^\d*\.?\d*$/.test(val)) {
              onChange(val);
            }
          }}
          className={`w-full bg-transparent text-xs font-black outline-none text-surface-800 placeholder:text-surface-200`}
        />
        <span className="text-[10px] font-black text-surface-300 ml-2 uppercase">TWD</span>
      </div>
    </div>
  );
};

export default FinancialDashboard;
