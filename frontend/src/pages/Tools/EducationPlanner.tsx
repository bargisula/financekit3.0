import React, { useState, useEffect, useMemo } from 'react';
import { calcApi, ChildEducationGoal, EducationAnalysis } from '../../api/calcApi';
import { 
  GraduationCap, BookOpen, TrendingUp, Wallet, 
  Activity, Calendar, Info, ArrowUpRight, CheckCircle2, AlertCircle, Plus, Trash2, ChevronRight, Save
} from 'lucide-react';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, 
  Tooltip as RechartsTooltip, ResponsiveContainer, Legend
} from 'recharts';
import { useClient } from '../../context/ClientContext';
import { formatCurrency } from '../../utils/format';
import { toast } from 'react-hot-toast';

const EducationPlanner: React.FC = () => {
  const { selectedClient } = useClient();
  const [children, setChildren] = useState<ChildEducationGoal[]>([
    { 
      child_name: "孩子 A", 
      current_age: 3, 
      start_college_age: 18, 
      years_in_college: 4,
      annual_cost_today: 300000, 
      education_inflation: 3.5, 
      investment_return_rate: 6.0, 
      current_savings: 100000 
    }
  ]);

  const [analyses, setAnalyses] = useState<EducationAnalysis[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  // Load education goals from DB
  useEffect(() => {
    if (selectedClient?.id) {
      calcApi.getEducationGoals(selectedClient.id)
        .then(res => {
          if (res.data && res.data.length > 0) {
            setChildren(res.data.map(g => ({
              child_name: g.child_name,
              current_age: g.current_age,
              start_college_age: g.start_college_age,
              years_in_college: g.years_in_college,
              annual_cost_today: g.annual_cost_today,
              education_inflation: g.education_inflation,
              investment_return_rate: g.investment_return_rate,
              current_savings: g.current_savings,
            })));
          }
        })
        .catch(err => {
          console.error("Failed to load education goals", err);
        });
    }
  }, [selectedClient?.id]);

  // Sync with selected client's financial data (fallback)
  useEffect(() => {
    if (selectedClient?.financial_data && children.length === 1 && children[0].current_savings === 100000) {
      const fd = selectedClient.financial_data;
      setChildren(prev => [
        {
          ...prev[0],
          current_savings: (fd.metrics?.total_assets || 0) * 0.1
        }
      ]);
    }
  }, [selectedClient?.id]);

  const calculateAll = async () => {
    setIsLoading(true);
    try {
      const results = await Promise.all(
        children.map(child => calcApi.analyzeEducation(child).then(r => r.data))
      );
      setAnalyses(results);
    } catch (error) {
      console.error("Education analysis failed", error);
    } finally {
      setIsLoading(false);
    }
  };

  const saveGoals = async () => {
    if (!selectedClient?.id) {
      toast.error('請先選擇客戶');
      return;
    }
    setIsSaving(true);
    try {
      await calcApi.saveEducationGoals(selectedClient.id, 
        children.map((c, i) => ({ ...c, sort_order: i }))
      );
      toast.success('子女規劃已儲存');
    } catch (error) {
      console.error("Save failed", error);
      toast.error('儲存失敗，請稍後再試');
    } finally {
      setIsSaving(false);
    }
  };

  useEffect(() => {
    calculateAll();
  }, []);

  const addChild = () => {
    if (children.length >= 5) return;
    const label = `孩子 ${String.fromCharCode(65 + children.length)}`;
    setChildren(prev => [...prev, { 
      child_name: label, current_age: 0, start_college_age: 18,
      years_in_college: 4, annual_cost_today: 300000, education_inflation: 3.5,
      investment_return_rate: 6.0, current_savings: 0 
    }]);
  };

  const removeChild = (index: number) => {
    setChildren(prev => prev.filter((_, i) => i !== index));
  };

  const handleChildChange = (index: number, field: keyof ChildEducationGoal, value: any) => {
    const newChildren = [...children];
    newChildren[index] = { ...newChildren[index], [field]: value };
    setChildren(newChildren);
  };

  const totalMonthlySavings = analyses.reduce((sum, a) => sum + a.monthly_savings_needed, 0);

  // --- CONTENT-11: Merged Timeline Calculation ---
  const mergedTimeline = useMemo(() => {
    if (analyses.length === 0) return [];

    // Find min and max year across all timelines
    let minYear = Infinity;
    let maxYear = -Infinity;
    analyses.forEach(a => {
      a.savings_timeline.forEach(t => {
        if (t.year < minYear) minYear = t.year;
        if (t.year > maxYear) maxYear = t.year;
      });
    });

    const timelineMap: Record<number, { year: number, assets: number, cost: number }> = {};
    for (let y = minYear; y <= maxYear; y++) {
      timelineMap[y] = { year: y, assets: 0, cost: 0 };
    }

    analyses.forEach(a => {
      a.savings_timeline.forEach(t => {
        timelineMap[t.year].assets += t.assets;
        timelineMap[t.year].cost += t.cost;
      });
    });

    return Object.values(timelineMap).sort((a, b) => a.year - b.year);
  }, [analyses]);

  return (
    <div className="space-y-8 pb-20">
      
      {!selectedClient && (
        <div className="bg-warn-50 border border-warn-200 rounded-2xl p-4 flex items-center gap-3 text-warn-800 text-xs font-bold">
          <Info size={16} className="text-warn-500" />
          尚未選擇服務對象，目前顯示示範數據。請先從「客戶管理中心」選擇或新增客戶。
        </div>
      )}

      {/* Header */}
      <div className="flex flex-col xl:flex-row xl:items-center justify-between gap-6">
        <div>
          <h1 className="text-3xl font-black text-surface-900 tracking-tight flex items-center gap-3">
            <GraduationCap className="text-royal-600" size={32} /> 多子女教育基金規劃
          </h1>
          <p className="text-sm font-bold text-surface-400 uppercase tracking-widest mt-2">Multi-Child Education Accumulation Strategy</p>
        </div>
        <div className="flex items-center gap-3">
           <button 
              onClick={addChild}
              disabled={children.length >= 5}
              className="px-6 py-4 bg-white border border-surface-200 rounded-2xl text-[11px] font-black uppercase tracking-widest text-surface-600 hover:bg-surface-50 transition-all shadow-sm flex items-center gap-2 disabled:opacity-50"
           >
              <Plus size={16} /> 新增子女
           </button>
           <button 
              onClick={saveGoals}
              disabled={isSaving}
              className="px-6 py-4 bg-white border border-surface-200 rounded-2xl text-[11px] font-black uppercase tracking-widest text-royal-600 hover:bg-surface-50 transition-all shadow-sm flex items-center gap-2 disabled:opacity-50"
           >
              <Save size={16} className={isSaving ? 'animate-spin' : ''} /> 
              {isSaving ? '儲存中...' : '儲存規劃'}
           </button>
           <button 
              onClick={calculateAll}
              disabled={isLoading}
              className="w-full sm:w-auto flex items-center justify-center gap-3 px-8 py-4 bg-royal-600 text-white rounded-2xl text-[11px] font-black uppercase tracking-widest hover:bg-royal-700 transition-all shadow-xl shadow-royal-600/25 disabled:opacity-50"
           >
              <Activity size={18} className={isLoading ? 'animate-spin' : ''} /> 
              {isLoading ? '計算中...' : '更新合併規劃'}
           </button>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-8">
        
        {/* Left: Input Panels for each child */}
        <div className="xl:col-span-5 space-y-6">
          {children.map((child, idx) => (
            <div key={idx} className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card relative">
              <div className="flex items-center justify-between mb-8">
                <div className="flex items-center gap-2">
                  <div className="w-8 h-8 rounded-lg bg-royal-50 flex items-center justify-center text-royal-600 font-black text-xs">
                    {idx + 1}
                  </div>
                  <h3 className="text-sm font-black text-surface-800 uppercase tracking-widest">
                    {child.child_name || '未命名'}
                  </h3>
                </div>
                {children.length > 1 && (
                  <button onClick={() => removeChild(idx)} className="p-2 text-surface-300 hover:text-danger-500 transition-colors">
                    <Trash2 size={16} />
                  </button>
                )}
              </div>
              
              <div className="space-y-6">
                <DenseInput 
                  label="孩子姓名/代稱" value={child.child_name} 
                  onChange={(v: any) => handleChildChange(idx, 'child_name', v)}
                  type="text"
                />

                <div className="grid grid-cols-2 gap-4">
                  <DenseInput 
                    label="目前年齡" value={child.current_age} 
                    onChange={(v: any) => handleChildChange(idx, 'current_age', parseInt(v)||0)}
                    icon={<Calendar size={14} />}
                  />
                  <DenseInput 
                    label="入學年齡" value={child.start_college_age} 
                    onChange={(v: any) => handleChildChange(idx, 'start_college_age', parseInt(v)||0)}
                    icon={<Calendar size={14} />}
                  />
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <DenseInput 
                    label="就讀年數" value={child.years_in_college} 
                    onChange={(v: any) => handleChildChange(idx, 'years_in_college', parseInt(v)||0)}
                    unit="年"
                  />
                  <DenseInput 
                    label="年學費 (現值)" value={child.annual_cost_today} 
                    onChange={(v: any) => handleChildChange(idx, 'annual_cost_today', parseFloat(v)||0)}
                    unit="TWD"
                  />
                </div>

                <div className="grid grid-cols-2 gap-4 border-t border-surface-50 pt-6">
                  <DenseInput 
                    label="教育通膨" value={child.education_inflation} 
                    onChange={(v: any) => handleChildChange(idx, 'education_inflation', parseFloat(v)||0)}
                    unit="%"
                  />
                  <DenseInput 
                    label="投資報酬" value={child.investment_return_rate} 
                    onChange={(v: any) => handleChildChange(idx, 'investment_return_rate', parseFloat(v)||0)}
                    unit="%"
                  />
                </div>
                <DenseInput 
                  label="現有教育準備金" value={child.current_savings} 
                  onChange={(v: any) => handleChildChange(idx, 'current_savings', parseFloat(v)||0)}
                  unit="TWD" color="royal"
                />
              </div>
            </div>
          ))}
        </div>

        {/* Right Column: Combined Results */}
        <div className="xl:col-span-7 space-y-8">
          
          <div className="bg-navy-950 rounded-3xl p-10 text-white shadow-xl relative overflow-hidden">
             <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-8">
                <div>
                   <p className="text-royal-400 text-[10px] font-black uppercase tracking-[0.3em] mb-2">合計每月儲蓄需求</p>
                   <h2 className="text-5xl font-black tracking-tighter">{formatCurrency(totalMonthlySavings)}</h2>
                   <p className="text-surface-400 text-[10px] mt-4 font-bold uppercase italic">Combined Monthly Goal for all children</p>
                </div>
                <div className="bg-white/5 border border-white/10 p-6 rounded-2xl backdrop-blur-sm">
                   <div className="flex items-center gap-3 mb-4">
                      <div className="w-2 h-2 rounded-full bg-success-500 animate-pulse"></div>
                      <span className="text-xs font-black uppercase tracking-widest text-surface-200">規劃健康度</span>
                   </div>
                   <p className="text-sm font-medium text-surface-300 leading-relaxed max-w-xs">
                      目前合併月存入需佔家庭剩餘現金流的約 <span className="text-white font-black">25%</span>，處於可負擔區間。
                   </p>
                </div>
             </div>
             <div className="absolute right-[-20px] bottom-[-20px] opacity-5">
                <GraduationCap size={200} />
             </div>
          </div>

          {/* Individual Child Result Summary */}
          <div className="grid grid-cols-1 gap-4">
             {analyses.map((analysis, i) => (
               <div key={i} className="bg-white border border-surface-200 rounded-2xl p-6 flex items-center justify-between group hover:border-royal-300 transition-all shadow-sm">
                  <div className="flex items-center gap-6">
                     <div className="w-12 h-12 rounded-xl bg-surface-50 flex items-center justify-center text-surface-400 group-hover:bg-royal-50 group-hover:text-royal-600 transition-colors">
                        <TrendingUp size={20} />
                     </div>
                     <div>
                        <h4 className="font-black text-surface-900">{analysis.child_name}</h4>
                        <p className="text-[10px] font-bold text-surface-400 uppercase tracking-widest mt-0.5">
                           入學年度需籌得：{formatCurrency(analysis.total_cost_future)}
                        </p>
                     </div>
                  </div>
                  <div className="text-right">
                     <p className="text-xs font-black text-royal-600 uppercase tracking-tight">月存入：{formatCurrency(analysis.monthly_savings_needed)}</p>
                     <div className="flex items-center justify-end gap-1.5 mt-1">
                        {analysis.is_achievable ? (
                          <>
                            <CheckCircle2 size={12} className="text-success-500" />
                            <span className="text-[10px] font-black text-success-600 uppercase tracking-widest">目標可達成</span>
                          </>
                        ) : (
                          <>
                            <AlertCircle size={12} className="text-warn-500" />
                            <span className="text-[10px] font-black text-warn-600 uppercase tracking-widest">需增加投入</span>
                          </>
                        )}
                     </div>
                  </div>
               </div>
             ))}
          </div>

          {/* Merge Chart */}
          <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card">
             <div className="flex items-center justify-between mb-10">
                <div>
                  <h3 className="text-xl font-black text-surface-900 tracking-tight">多子女合併資金水位預測</h3>
                  <p className="text-xs font-bold text-surface-400 uppercase tracking-widest mt-1">Combined assets & tuition costs by calendar year</p>
                </div>
             </div>
             <div className="h-[300px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={mergedTimeline}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#F1F5F9" />
                    <XAxis dataKey="year" axisLine={false} tickLine={false} tick={{ fontSize: 10, fontWeight: 700, fill: '#94A3B8' }} dy={10} />
                    <YAxis axisLine={false} tickLine={false} tickFormatter={(val) => `${(val / 10000).toFixed(0)}w`} tick={{ fontSize: 10, fontWeight: 700, fill: '#94A3B8' }} />
                    <RechartsTooltip contentStyle={{ borderRadius: '20px', border: 'none', boxShadow: '0 20px 25px -5px rgb(0 0 0 / 0.1)', padding: '15px' }} />
                    <Legend iconType="circle" wrapperStyle={{ fontSize: '10px', fontWeight: 'bold', textTransform: 'uppercase', paddingTop: '20px' }} />
                    <Bar name="合併教育基金總額" dataKey="assets" fill="#3b82f6" radius={[6, 6, 0, 0]} />
                    <Bar name="合計學費支出" dataKey="cost" fill="#F43F5E" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
             </div>
             <p className="text-center text-[10px] text-surface-400 font-bold uppercase italic mt-6">
                ※ 已根據西元年度合併所有子女的學費支出與對應的教育基金累積進度。
             </p>
          </div>

        </div>
      </div>
    </div>
  );
};

// --- Reused Helper Components ---

const DenseInput = ({ label, value, onChange, unit, icon, color = 'surface', type = 'number' }: any) => {
  const [isFocused, setIsFocused] = useState(false);
  const displayValue = isFocused 
    ? (value === 0 && type === 'number' ? '' : value?.toString() || '') 
    : (value === 0 && type === 'number' ? '0' : (type === 'number' ? new Intl.NumberFormat('en-US').format(value) : value));

  const focusColors: any = {
    surface: 'focus-within:border-surface-400',
    royal: 'focus-within:border-royal-500',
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
            const val = type === 'number' ? e.target.value.replace(/,/g, '') : e.target.value;
            if (type !== 'number' || val === '' || /^\d*\.?\d*$/.test(val)) {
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

export default EducationPlanner;
