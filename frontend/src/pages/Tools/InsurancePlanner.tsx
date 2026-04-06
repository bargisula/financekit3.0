import React, { useState, useEffect } from 'react';
import { calcApi, InsuranceNeeds, InsuranceGapAnalysis, DisabilityGapRequest, MedicalGapRequest, AccidentGapRequest } from '../../api/calcApi';
import { 
  ShieldCheck, AlertTriangle, ShieldAlert, Landmark, 
  Home, Users, GraduationCap, Heart, Info, Activity, ArrowRight, XCircle, Save
} from 'lucide-react';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, 
  Tooltip as RechartsTooltip, ResponsiveContainer, Cell
} from 'recharts';
import { useClient } from '../../context/ClientContext';
import { formatCurrency } from '../../utils/format';
import { toast } from 'react-hot-toast';

const InsurancePlanner: React.FC = () => {
  const { selectedClient } = useClient();
  const [activeTab, setActiveTab] = useState<'life' | 'disability' | 'medical' | 'accident'>('life');
  const [isLoading, setIsLoading] = useState(false);

  // --- States for each gap type ---
  const [lifeData, setLifeData] = useState<InsuranceNeeds>({
    debt_clearance: 8000000, family_support_monthly: 40000, support_years: 15,
    education_reserve: 2000000, final_expenses: 500000,
    existing_life_insurance: 3000000, existing_accident_insurance: 5000000, other_liquid_assets: 500000
  });
  const [lifeResult, setLifeResult] = useState<InsuranceGapAnalysis | null>(null);

  const [disabilityData, setDisabilityData] = useState<DisabilityGapRequest>({
    monthly_income: 60000, disability_replace_rate: 70, disability_years: 5, existing_disability_monthly: 0
  });
  const [disabilityResult, setDisabilityResult] = useState<any>(null);

  const [medicalData, setMedicalData] = useState<MedicalGapRequest>({
    annual_medical_needed: 300000, cancer_lump_needed: 1000000, existing_medical_annual: 0, existing_cancer_lump: 0
  });
  const [medicalResult, setMedicalResult] = useState<any>(null);

  const [accidentData, setAccidentData] = useState<AccidentGapRequest>({
    accident_death_needed: 3000000, accident_disability_needed: 5000000, existing_accident_death: 0, existing_accident_disability: 0
  });
  const [accidentResult, setAccidentResult] = useState<any>(null);

  // Sync with selected client
  useEffect(() => {
    if (selectedClient?.financial_data) {
      const fd = selectedClient.financial_data;
      const totalDebt = (fd.liabilities?.mortgage || 0) + (fd.liabilities?.car_loan || 0) + (fd.liabilities?.personal_loan || 0) + (fd.liabilities?.student_loan || 0);
      const liquidAssets = (fd.assets?.cash_savings || 0) + (fd.assets?.stocks || 0) + (fd.assets?.mutual_funds || 0) + (fd.assets?.bonds || 0);

      setLifeData(prev => ({
        ...prev,
        debt_clearance: totalDebt || 8000000,
        other_liquid_assets: liquidAssets || 500000,
        family_support_monthly: (fd.expenses?.housing || 0) + (fd.expenses?.food || 0) || 40000
      }));
      setDisabilityData(prev => ({ ...prev, monthly_income: fd.income?.monthly_salary || 60000 }));
    }
  }, [selectedClient?.id]);

  const handleSave = async () => {
    if (!selectedClient) {
      toast.error('請先選擇客戶');
      return;
    }
    try {
      await calcApi.updateClient(selectedClient.id, { 
        insurance_plan: {
          life:       lifeData,
          disability: disabilityData,
          medical:    medicalData,
          accident:   accidentData,
        }
      });
      toast.success('保險規劃已儲存至客戶檔案');
    } catch {
      toast.error('儲存失敗');
    }
  };

  const calculateActiveGap = async () => {
    setIsLoading(true);
    try {
      if (activeTab === 'life') {
        const res = await calcApi.analyzeInsuranceGap(lifeData);
        setLifeResult(res.data);
      } else if (activeTab === 'disability') {
        const res = await calcApi.analyzeDisabilityGap(disabilityData);
        setDisabilityResult(res.data);
      } else if (activeTab === 'medical') {
        const res = await calcApi.analyzeMedicalGap(medicalData);
        setMedicalResult(res.data);
      } else if (activeTab === 'accident') {
        const res = await calcApi.analyzeAccidentGap(accidentData);
        setAccidentResult(res.data);
      }
    } catch (error) {
      console.error("Gap analysis failed", error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => { calculateActiveGap(); }, [activeTab]);

  return (
    <div className="space-y-8 pb-20">
      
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
            <ShieldCheck className="text-royal-600" size={32} /> 全方位風險缺口診斷
          </h1>
          <p className="text-xs font-bold text-surface-400 uppercase tracking-widest mt-2">Comprehensive Risk & Coverage Analysis</p>
        </div>
        
        <div className="flex items-center gap-4">
          <button 
            onClick={handleSave}
            disabled={!selectedClient}
            className="flex items-center justify-center gap-2 px-6 py-3 bg-white border border-surface-200 text-surface-600 rounded-2xl text-[11px] font-black uppercase tracking-widest hover:bg-surface-50 transition-all shadow-sm disabled:opacity-50"
          >
            <Save size={16} /> 儲存至客戶檔案
          </button>
          <div className="flex bg-surface-100 p-1 rounded-2xl">
             {(['life', 'disability', 'medical', 'accident'] as const).map(tab => (
               <button
                 key={tab}
                 onClick={() => setActiveTab(tab)}
                 className={`px-6 py-2.5 rounded-xl text-[10px] font-black uppercase tracking-widest transition-all ${activeTab === tab ? 'bg-white shadow-lg text-royal-600' : 'text-surface-500 hover:text-surface-700'}`}
               >
                 {tab === 'life' ? '壽險' : tab === 'disability' ? '失能' : tab === 'medical' ? '醫療' : '意外'}缺口
               </button>
             ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-8">
        
        {/* Left: Input Controls */}
        <div className="xl:col-span-4 space-y-6">
          <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card">
            <h3 className="text-xs font-black text-surface-400 uppercase tracking-widest mb-8 flex items-center gap-2">
               <ShieldAlert size={16} className="text-royal-500" /> 
               {activeTab === 'life' ? '家庭責任設定' : activeTab === 'disability' ? '所得替代設定' : activeTab === 'medical' ? '醫療支出預估' : '意外風險設定'}
            </h3>
            
            <div className="space-y-6">
              {activeTab === 'life' && (
                <>
                  <DenseInput label="債務清償需求" value={lifeData.debt_clearance} onChange={(v: any) => setLifeData({...lifeData, debt_clearance: parseFloat(v)||0})} unit="TWD" />
                  <div className="grid grid-cols-2 gap-4">
                    <DenseInput label="家庭月生活費" value={lifeData.family_support_monthly} onChange={(v: any) => setLifeData({...lifeData, family_support_monthly: parseFloat(v)||0})} unit="TWD" />
                    <DenseInput label="照顧年數" value={lifeData.support_years} onChange={(v: any) => setLifeData({...lifeData, support_years: parseInt(v)||0})} unit="年" />
                  </div>
                  <div className="h-px bg-surface-50"></div>
                  <DenseInput label="現有壽險總額" value={lifeData.existing_life_insurance} onChange={(v: any) => setLifeData({...lifeData, existing_life_insurance: parseFloat(v)||0})} unit="TWD" color="success" />
                  <DenseInput label="現有意外險" value={lifeData.existing_accident_insurance} onChange={(v: any) => setLifeData({...lifeData, existing_accident_insurance: parseFloat(v)||0})} unit="TWD" color="success" />
                </>
              )}

              {activeTab === 'disability' && (
                <>
                  <DenseInput label="目前月收入" value={disabilityData.monthly_income} onChange={(v: any) => setDisabilityData({...disabilityData, monthly_income: parseFloat(v)||0})} unit="TWD" />
                  <div className="grid grid-cols-2 gap-4">
                    <DenseInput label="替代率目標 (%)" value={disabilityData.disability_replace_rate} onChange={(v: any) => setDisabilityData({...disabilityData, disability_replace_rate: parseFloat(v)||0})} unit="%" />
                    <DenseInput label="預估失能年數" value={disabilityData.disability_years} onChange={(v: any) => setDisabilityData({...disabilityData, disability_years: parseInt(v)||0})} unit="年" />
                  </div>
                  <div className="h-px bg-surface-50"></div>
                  <DenseInput label="現有失能月給付" value={disabilityData.existing_disability_monthly} onChange={(v: any) => setDisabilityData({...disabilityData, existing_disability_monthly: parseFloat(v)||0})} unit="TWD" color="success" />
                </>
              )}

              {activeTab === 'medical' && (
                <>
                  <DenseInput label="年預估醫療費" value={medicalData.annual_medical_needed} onChange={(v: any) => setMedicalData({...medicalData, annual_medical_needed: parseFloat(v)||0})} unit="TWD" />
                  <DenseInput label="重大傷病一次金需求" value={medicalData.cancer_lump_needed} onChange={(v: any) => setMedicalData({...medicalData, cancer_lump_needed: parseFloat(v)||0})} unit="TWD" />
                  <div className="h-px bg-surface-50"></div>
                  <DenseInput label="現有實支實付年限額" value={medicalData.existing_medical_annual} onChange={(v: any) => setMedicalData({...medicalData, existing_medical_annual: parseFloat(v)||0})} unit="TWD" color="success" />
                  <DenseInput label="現有一次金保額" value={medicalData.existing_cancer_lump} onChange={(v: any) => setMedicalData({...medicalData, existing_cancer_lump: parseFloat(v)||0})} unit="TWD" color="success" />
                </>
              )}

              {activeTab === 'accident' && (
                <>
                  <DenseInput label="意外身故需求" value={accidentData.accident_death_needed} onChange={(v: any) => setAccidentData({...accidentData, accident_death_needed: parseFloat(v)||0})} unit="TWD" />
                  <DenseInput label="意外失能最高需求" value={accidentData.accident_disability_needed} onChange={(v: any) => setAccidentData({...accidentData, accident_disability_needed: parseFloat(v)||0})} unit="TWD" />
                  <div className="h-px bg-surface-50"></div>
                  <DenseInput label="現有意外身故保額" value={accidentData.existing_accident_death} onChange={(v: any) => setAccidentData({...accidentData, existing_accident_death: parseFloat(v)||0})} unit="TWD" color="success" />
                  <DenseInput label="現有意外失能保額" value={accidentData.existing_accident_disability} onChange={(v: any) => setAccidentData({...accidentData, existing_accident_disability: parseFloat(v)||0})} unit="TWD" color="success" />
                </>
              )}

              <button 
                onClick={calculateActiveGap}
                disabled={isLoading}
                className="w-full py-4 bg-royal-600 text-white rounded-2xl text-[10px] font-black uppercase tracking-widest hover:bg-royal-700 transition-all shadow-xl shadow-royal-600/20 disabled:opacity-50 flex items-center justify-center gap-2"
              >
                <Activity size={16} className={isLoading ? 'animate-spin' : ''} /> 執行診斷運算
              </button>
            </div>
          </div>
        </div>

        {/* Right: Results */}
        <div className="xl:col-span-8 space-y-8">
          
          {activeTab === 'life' && lifeResult && (
            <>
              <div className={`p-8 rounded-3xl border flex items-center justify-between overflow-hidden relative ${lifeResult.is_secure ? 'bg-success-50 border-success-100 text-success-800' : 'bg-danger-50 border-danger-100 text-danger-800'}`}>
                 <div className="relative z-10">
                    <h2 className="text-2xl font-black tracking-tight mb-2">
                      {lifeResult.is_secure ? '壽險保障充足' : '偵測到壽險保障缺口'}
                    </h2>
                    <p className="text-sm font-bold opacity-70">
                       {lifeResult.is_secure 
                         ? '目前的保險金額與資產足以支撐家庭各項責任。' 
                         : `您的家庭目前曝露在 ${formatCurrency(lifeResult.gap)} 的未受保護風險中。`}
                    </p>
                 </div>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                 <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card">
                    <h3 className="text-[10px] font-black text-surface-400 uppercase tracking-widest mb-6">責任結構拆解</h3>
                    <div className="space-y-4">
                       {Object.entries(lifeResult.needs_breakdown).map(([name, val], i) => (
                         <div key={i} className="space-y-2">
                            <div className="flex justify-between text-[10px] font-bold">
                               <span className="text-surface-500">{name}</span>
                               <span className="text-surface-900">{formatCurrency(val)}</span>
                            </div>
                            <div className="w-full h-1.5 bg-surface-50 rounded-full overflow-hidden">
                               <div className="h-full bg-royal-500 rounded-full" style={{ width: `${(val/lifeResult.total_needs)*100}%` }}></div>
                            </div>
                         </div>
                       ))}
                    </div>
                 </div>
                 <div className="bg-navy-950 rounded-3xl p-8 text-white flex flex-col justify-center">
                    <p className="text-royal-400 text-[10px] font-black uppercase tracking-widest mb-2">建議補足保額</p>
                    <h3 className="text-4xl font-black tracking-tighter">{formatCurrency(lifeResult.gap)}</h3>
                    <p className="text-surface-500 text-[10px] mt-6 leading-relaxed italic">
                       ※ 建議優先透過「定期壽險」以最低成本覆蓋責任高峰期。
                    </p>
                 </div>
              </div>
            </>
          )}

          {activeTab === 'disability' && disabilityResult && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
               <ResultCard label="每月失能所需金流" value={formatCurrency(disabilityResult.monthly_need)} status="royal" icon={<Activity size={20} />} desc="所得替代目標金額" />
               <ResultCard label="每月保障缺口" value={formatCurrency(disabilityResult.gap_monthly)} status={disabilityResult.is_secure ? "success" : "danger"} icon={<AlertTriangle size={20} />} desc={disabilityResult.is_secure ? "保障已達標" : "每月尚欠缺金額"} />
               <div className="md:col-span-2 bg-white border border-surface-200 rounded-3xl p-10 shadow-card">
                  <h3 className="text-lg font-black text-surface-900 mb-6">專業規劃建議</h3>
                  <p className="text-sm text-surface-600 leading-relaxed font-medium italic">
                     失能風險是家庭財務最沉重的負擔。您目前的缺口為每月 <span className="text-danger-600 font-black">{formatCurrency(disabilityResult.gap_monthly)}</span>。若不幸發生失能，在預估的 {disabilityData.disability_years} 年內，總計缺口將達 <span className="text-danger-600 font-black">{formatCurrency(disabilityResult.gap_total)}</span>。
                  </p>
               </div>
            </div>
          )}

          {activeTab === 'medical' && medicalResult && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
               <ResultCard label="年度醫療預算缺口" value={formatCurrency(medicalResult.annual_gap)} status={medicalResult.annual_gap > 0 ? "danger" : "success"} icon={<Heart size={20} />} desc="實支實付年限額不足部分" />
               <ResultCard label="重大傷病一次金缺口" value={formatCurrency(medicalResult.cancer_gap)} status={medicalResult.cancer_gap > 0 ? "danger" : "success"} icon={<ShieldAlert size={20} />} desc="重大疾病/癌症一次金需求" />
               <div className="md:col-span-2 bg-white border border-surface-200 rounded-3xl p-10 shadow-card">
                  <h3 className="text-lg font-black text-surface-900 mb-6 flex items-center gap-2">
                     <Info size={18} className="text-royal-500" /> 醫療保障強化策略
                  </h3>
                  <p className="text-sm text-surface-600 leading-relaxed font-medium italic">
                     {medicalResult.is_secure 
                       ? "恭喜！您目前的醫療保障計畫已能覆蓋預期的醫療與重大疾病風險。" 
                       : "建議優先補強「實支實付」醫療險以應對二代健保下的自費項目。若一次金保障不足，可考慮增加定期險性質的重大傷病或癌症險。"}
                  </p>
               </div>
            </div>
          )}

          {activeTab === 'accident' && accidentResult && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
               <ResultCard label="意外身故保障缺口" value={formatCurrency(accidentResult.death_gap)} status={accidentResult.death_gap > 0 ? "danger" : "success"} icon={<XCircle size={20} />} desc="意外死亡補償金不足部分" />
               <ResultCard label="意外失能最高保障缺口" value={formatCurrency(accidentResult.disability_gap)} status={accidentResult.disability_gap > 0 ? "danger" : "success"} icon={<ShieldAlert size={20} />} desc="依等級比例給付之最高限額" />
               <div className="md:col-span-2 bg-white border border-surface-200 rounded-3xl p-10 shadow-card">
                  <h3 className="text-lg font-black text-surface-900 mb-6 flex items-center gap-2">
                     <Info size={18} className="text-royal-500" /> 意外風險防護建議
                  </h3>
                  <p className="text-sm text-surface-600 leading-relaxed font-medium italic">
                     意外險具有高槓桿特性。{accidentResult.is_secure 
                       ? "您的意外保障規劃完整，包含身故與失能均已達標。" 
                       : "意外險保費低廉，建議至少維持身故 300 萬、失能 500 萬以上的基礎保障。"}
                  </p>
               </div>
            </div>
          )}

          {/* Fallback for empty results */}
          {((activeTab === 'medical' && !medicalResult) || (activeTab === 'accident' && !accidentResult)) && (
             <div className="h-full flex items-center justify-center p-20 bg-surface-50 rounded-3xl border border-dashed border-surface-200">
                <div className="text-center max-w-sm">
                   <div className="w-16 h-16 bg-white rounded-2xl shadow-sm flex items-center justify-center mx-auto mb-6 text-surface-300">
                      <ShieldAlert size={32} />
                   </div>
                   <h3 className="text-lg font-black text-surface-800 mb-2 tracking-tight">診斷報表生成中</h3>
                   <p className="text-[10px] text-surface-400 font-bold uppercase tracking-widest leading-relaxed">
                      正在針對您的保障數據進行精細化分析...
                   </p>
                </div>
             </div>
          )}

        </div>
      </div>
    </div>
  );
};

// --- Specialized Components ---

const DenseInput = ({ label, value, onChange, unit, icon, color = 'surface' }: any) => {
  const [isFocused, setIsFocused] = useState(false);
  const displayValue = isFocused ? (value === 0 ? '' : value.toString()) : (value === 0 ? '0' : new Intl.NumberFormat('en-US').format(value));

  const focusColors: any = {
    surface: 'focus-within:border-surface-400',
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
  const styles: any = {
    royal: 'bg-royal-50 border-royal-100 text-royal-700',
    success: 'bg-success-50 border-success-100 text-success-700',
    danger: 'bg-danger-50 border-danger-100 text-danger-700',
  };

  return (
    <div className={`p-8 rounded-3xl border bg-white shadow-card transition-all`}>
      <div className="flex justify-between items-start mb-6">
        <div className={`p-3 rounded-2xl ${styles[status].split(' ')[0]} border ${styles[status].split(' ')[1]}`}>
          {icon}
        </div>
      </div>
      <div>
        <p className="text-[10px] font-black text-surface-400 uppercase tracking-widest mb-1">{label}</p>
        <p className={`text-2xl font-black tracking-tight leading-none mb-3 ${styles[status].split(' ')[2]}`}>{value}</p>
        <p className="text-[10px] font-bold text-surface-400 italic uppercase">{desc}</p>
      </div>
    </div>
  );
};

export default InsurancePlanner;
