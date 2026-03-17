import React, { useState } from 'react';
import { calcApi, TvmRequest } from '../../api/calcApi';
import { Calculator, TrendingUp, Wallet, Clock, Info } from 'lucide-react';

const TvmCalculator: React.FC = () => {
  const [formData, setFormData] = useState<TvmRequest>({
    rate: 0.05,
    nper: 10,
    pmt: 0,
    pv: -100000,
    fv: 0,
    end_of_period: true,
  });

  const [result, setResult] = useState<number | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? (e.target as HTMLInputElement).checked : parseFloat(value) || 0
    }));
  };

  const calculateFV = async () => {
    setIsLoading(true);
    try {
      const response = await calcApi.calculateFv(formData);
      setResult(response.data.future_value);
    } catch (error) {
      console.error("Calculation Error:", error);
      alert("計算失敗，請確認後端服務是否已啟動。");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      {/* 標題區域 */}
      <div className="mb-8 text-center sm:text-left">
        <h1 className="text-3xl font-bold text-primary flex items-center justify-center sm:justify-start gap-2">
          <Calculator className="text-accent" /> 終值計算機 (TVM)
        </h1>
        <p className="text-slate-500 mt-2 italic text-sm">
          透過複利效果，幫您算出財富的未來增值潛力
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {/* 輸入區域 (卡片 1) */}
        <div className="card space-y-6">
          <div className="flex items-center gap-2 border-b pb-3 mb-4">
            <TrendingUp size={18} className="text-slate-400" />
            <span className="font-semibold text-slate-700">輸入參數</span>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="input-group col-span-2 sm:col-span-1">
              <label className="label flex items-center gap-1">
                <Clock size={14} /> 投資期間 (年)
              </label>
              <input 
                type="number" name="nper" value={formData.nper} 
                onChange={handleInputChange} className="input" 
              />
            </div>
            
            <div className="input-group col-span-2 sm:col-span-1">
              <label className="label flex items-center gap-1">
                年報酬率 (%)
              </label>
              <input 
                type="number" name="rate" step="0.01" 
                value={formData.rate} onChange={handleInputChange} className="input" 
              />
              <p className="text-[10px] text-slate-400 mt-1 italic leading-tight">
                * 請輸入小數 (例如 0.05 代表 5%)
              </p>
            </div>
          </div>

          <div className="input-group">
            <label className="label flex items-center gap-1">
              <Wallet size={14} /> 初始投入 (PV)
            </label>
            <input 
              type="number" name="pv" value={formData.pv} 
              onChange={handleInputChange} className="input" 
            />
            <p className="text-[10px] text-slate-400 mt-1 italic">
              * 通常為負值，代表您的錢「流出」到投資帳戶
            </p>
          </div>

          <div className="input-group">
            <label className="label">每年投入金額 (PMT)</label>
            <input 
              type="number" name="pmt" value={formData.pmt} 
              onChange={handleInputChange} className="input" 
            />
          </div>

          <button 
            onClick={calculateFV}
            disabled={isLoading}
            className="btn-primary mt-4 flex items-center justify-center gap-2 h-12"
          >
            {isLoading ? "計算中..." : "開始試算"}
          </button>
        </div>

        {/* 結果區域 (卡片 2) */}
        <div className="card bg-primary text-white border-none flex flex-col justify-center text-center p-10 min-h-[300px]">
          <div className="mb-6 opacity-80 flex justify-center flex-col items-center">
             <div className="bg-white/10 p-3 rounded-full mb-4">
                <TrendingUp size={32} className="text-accent" />
             </div>
             <p className="text-sm tracking-widest uppercase">您的預期財富 (FV)</p>
          </div>
          
          <div className="text-4xl md:text-5xl font-black text-accent drop-shadow-lg mb-2">
            ${result !== null ? result.toLocaleString() : "---"}
          </div>
          
          <div className="mt-8 pt-8 border-t border-white/10 text-left">
            <div className="flex items-start gap-2 text-xs text-slate-400 italic">
               <Info size={14} className="flex-shrink-0 mt-0.5" />
               <p>
                 這代表在 {formData.nper} 年後，基於 {formData.rate * 100}% 的年化報酬率，您的資產總額。
               </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TvmCalculator;
