import React, { useState } from 'react';
import { calcApi, TvmRequest } from '../../api/calcApi';
import { TrendingUp, Wallet, Clock, ArrowRight, Zap, Target, PieChart, ShieldCheck, Activity, Save } from 'lucide-react';
import { useClient } from '../../context/ClientContext';
import { toast } from 'react-hot-toast';

const TvmCalculator: React.FC = () => {
  const [formData, setFormData] = useState<TvmRequest>({
    rate: 5, // User enters 5 for 5%
    nper: 10,
    pmt: 0,
    pv: -1000000,
    fv: 0,
    end_of_period: true,
  });
  const [result, setResult] = useState<number | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const { selectedClient } = useClient();

  const handleSave = async () => {
    if (!selectedClient) { toast.error('請先選擇客戶'); return; }
    try {
      await calcApi.updateClient(selectedClient.id, { tvm_plan: formData });
      toast.success('TVM 試算已儲存至客戶檔案');
    } catch { toast.error('儲存失敗'); }
  };

  const calculate = async () => {
    setIsLoading(true);
    try {
      // BUG-08: Divide rate by 100 before sending to backend
      const payload = {
        ...formData,
        rate: formData.rate / 100
      };
      const response = await calcApi.calculateFv(payload);
      setResult(response.data.future_value);
    } catch (error) { 
      console.error("TVM calculation failed", error);
    }
    finally { setIsLoading(false); }
  };

  return (
    <div className="space-y-8 pb-20">
      
      {/* Header Area */}
      <div className="flex flex-col xl:flex-row xl:items-end justify-between gap-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 bg-royal-500/10 border border-royal-500/20 rounded-full text-royal-600 text-[10px] font-black uppercase tracking-[0.2em] mb-4">
            <ShieldCheck size={14} /> Wealth Vision Pro v3.0
          </div>
          <h1 className="text-3xl font-black text-surface-900 tracking-tight flex items-center gap-3">
            <TrendingUp className="text-royal-600" size={32} /> 資產現值與複利規劃
          </h1>
          <p className="text-sm font-bold text-surface-400 uppercase tracking-widest mt-2">Time Value of Money & Future Projections</p>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-8">
        
        {/* Left Column: Inputs */}
        <div className="xl:col-span-4 space-y-6">
          <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card">
            <div className="flex items-center gap-3 mb-10">
              <div className="p-2 bg-navy-950 rounded-xl text-white">
                <Target size={20} />
              </div>
              <h3 className="text-sm font-black text-surface-800 uppercase tracking-widest">配置參數設定</h3>
            </div>

            <div className="space-y-6">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <DenseInput 
                  label="規劃年限" value={formData.nper} 
                  onChange={(v: any) => setFormData({...formData, nper: parseFloat(v) || 0})}
                  unit="YEARS" icon={<Clock size={14} />}
                />
                <DenseInput 
                  label="年化投報率" value={formData.rate} 
                  onChange={(v: any) => setFormData({...formData, rate: parseFloat(v) || 0})}
                  unit="%" icon={<Activity size={14} />}
                />
              </div>

              <DenseInput 
                label="初始投入資產 (PV)" value={formData.pv} 
                onChange={(v: any) => setFormData({...formData, pv: parseFloat(v) || 0})}
                unit="TWD" icon={<Wallet size={14} />}
              />

              <DenseInput 
                label="年度追加投入 (PMT)" value={formData.pmt} 
                onChange={(v: any) => setFormData({...formData, pmt: parseFloat(v) || 0})}
                unit="TWD" icon={<Zap size={14} />}
              />

              <button 
                onClick={calculate} 
                disabled={isLoading} 
                className="w-full bg-royal-600 hover:bg-royal-700 text-white font-black py-4 rounded-2xl shadow-xl shadow-royal-600/20 transition-all active:scale-95 flex items-center justify-center gap-3 text-xs uppercase tracking-widest mt-4 disabled:opacity-50"
              >
                {isLoading ? "核心邏輯運算中..." : "執行模擬運算"}
                <ArrowRight size={18} />
              </button>

              <button
                onClick={handleSave}
                disabled={!selectedClient}
                className="w-full flex items-center justify-center gap-2 px-4 py-4 text-xs font-black uppercase tracking-widest border border-surface-200 text-surface-600 rounded-2xl hover:bg-surface-50 transition-all shadow-sm disabled:opacity-40"
              >
                <Save size={14} />
                儲存至客戶檔案
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Results */}
        <div className="xl:col-span-8 space-y-8">
          
          {/* Main Result Display */}
          <div className="bg-white rounded-3xl shadow-card border border-surface-200 p-12 relative overflow-hidden">
             <div className="relative z-10">
                <p className="text-surface-400 text-[10px] font-black uppercase tracking-[0.3em] mb-8">期末預期淨資產總額 (Future Value)</p>
                <div className="flex flex-col md:flex-row md:items-baseline gap-4">
                  <span className="text-6xl md:text-7xl font-black text-surface-900 tracking-tighter">
                    {result ? new Intl.NumberFormat('en-US').format(Math.round(Math.abs(result))) : "---"}
                  </span>
                  <span className="text-surface-400 font-bold text-xl uppercase tracking-widest italic">TWD</span>
                </div>
                
                <div className="mt-12 flex flex-wrap gap-4">
                   <div className="bg-success-50 text-success-600 px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest flex items-center gap-2 border border-success-100">
                      <TrendingUp size={14} /> 資產複利成長中
                   </div>
                   <div className="bg-royal-50 text-royal-600 px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest flex items-center gap-2 border border-royal-100">
                      <PieChart size={14} /> 配置比例最佳化
                   </div>
                </div>
             </div>
             {/* Decorative Background */}
             <div className="absolute top-0 right-0 p-8 opacity-[0.03]">
                <TrendingUp size={300} strokeWidth={3} />
             </div>
          </div>

          {/* Insights Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="bg-navy-950 rounded-3xl p-8 text-white relative overflow-hidden">
              <h4 className="text-royal-400 text-[10px] font-black uppercase tracking-widest mb-4">流動性分析報告</h4>
              <p className="text-surface-300 text-xs leading-relaxed font-medium italic">
                根據您的規劃年限 {formData.nper} 年，我們建議資產的流動性配比應維持在 15-20% 區間，以確保財務計畫的韌性與緊急預備金的充足性。
              </p>
              <div className="absolute -bottom-4 -right-4 opacity-5">
                 <ShieldCheck size={120} />
              </div>
            </div>
            <div className="bg-white rounded-3xl p-8 border border-surface-200">
              <h4 className="text-surface-400 text-[10px] font-black uppercase tracking-widest mb-4 text-center border-b border-surface-100 pb-4">市場敏感度提醒</h4>
              <div className="space-y-4">
                 <div className="flex justify-between items-center">
                    <span className="text-[10px] font-bold text-surface-500 uppercase">預期報酬設定</span>
                    <span className="text-xs font-black text-royal-600">{formData.rate}%</span>
                 </div>
                 <div className="flex justify-between items-center">
                    <span className="text-[10px] font-bold text-surface-500 uppercase">複利次數</span>
                    <span className="text-xs font-black text-surface-700">年度 (Annual)</span>
                 </div>
                 <p className="text-surface-400 text-[10px] leading-relaxed font-medium italic mt-4 border-t border-surface-50 pt-4">
                   ※ 請定期檢視投資組合之 Standard Deviation，確保風險波動符合您的資產承受等級。
                 </p>
              </div>
            </div>
          </div>
        </div>

      </div>
    </div>
  );
};

// --- Helper Component ---

const DenseInput = ({ label, value, onChange, unit, icon }: any) => {
  const [isFocused, setIsFocused] = useState(false);
  const displayValue = isFocused ? (value === 0 ? '' : value.toString()) : (value === 0 ? '0' : new Intl.NumberFormat('en-US').format(value));

  return (
    <div className="space-y-1.5 group">
      <label className="text-[10px] font-black text-surface-400 uppercase tracking-widest ml-1">{label}</label>
      <div className={`relative flex items-center border border-surface-200 bg-surface-50/50 rounded-xl px-4 py-2.5 transition-all focus-within:border-royal-500`}>
        {icon && <span className="text-surface-300 mr-2">{icon}</span>}
        <input 
          type="text"
          value={displayValue}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setIsFocused(false)}
          onChange={(e) => {
            const val = e.target.value.replace(/,/g, '');
            if (val === '' || /^\d*\.?\d*$/.test(val) || (val.startsWith('-') && /^-?\d*\.?\d*$/.test(val))) {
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

export default TvmCalculator;
