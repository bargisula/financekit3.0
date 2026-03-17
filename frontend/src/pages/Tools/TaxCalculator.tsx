import React, { useState } from 'react';
import { Landmark, Receipt, Calendar, Info, Calculator, ArrowRight } from 'lucide-react';

const TaxCalculator: React.FC = () => {
  const [taxType, setTaxType] = useState<'house_land' | 'gift_estate'>('house_land');
  
  // 房地合一稅狀態
  const [houseLandData, setHouseLandData] = useState({
    sellPrice: 20000000,
    buyPrice: 15000000,
    expenses: 500000,
    holdingYears: 2,
    landValueIncrement: 100000,
  });

  const calculateHouseLandTax = () => {
    const profit = houseLandData.sellPrice - houseLandData.buyPrice - houseLandData.expenses - houseLandData.landValueIncrement;
    let rate = 0.45;
    if (houseLandData.holdingYears > 10) rate = 0.15;
    else if (houseLandData.holdingYears > 5) rate = 0.20;
    else if (houseLandData.holdingYears > 2) rate = 0.35;
    
    return Math.max(0, profit * rate);
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <div className="mb-8 flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-primary flex items-center gap-2">
            <Receipt className="text-accent" /> 專業稅務試算
          </h1>
          <p className="text-slate-500 mt-2 italic text-sm">精準掌握各項賦稅成本，優化資產配置</p>
        </div>
        
        {/* 分頁切換 */}
        <div className="flex bg-slate-200 p-1 rounded-lg self-start">
          <button 
            onClick={() => setTaxType('house_land')}
            className={`px-4 py-1.5 rounded-md text-sm font-medium transition-all ${taxType === 'house_land' ? 'bg-white shadow-sm text-primary' : 'text-slate-600'}`}
          >
            房地合一稅
          </button>
          <button 
            onClick={() => setTaxType('gift_estate')}
            className={`px-4 py-1.5 rounded-md text-sm font-medium transition-all ${taxType === 'gift_estate' ? 'bg-white shadow-sm text-primary' : 'text-slate-600'}`}
          >
            遺產與贈與
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {/* 輸入區域 */}
        <div className="card space-y-4">
          <div className="flex items-center gap-2 border-b pb-3 mb-2">
            <Landmark size={18} className="text-slate-400" />
            <span className="font-semibold text-slate-700">交易資訊</span>
          </div>

          <div className="input-group">
            <label className="label italic">出售總價 (A)</label>
            <input 
              type="number" value={houseLandData.sellPrice}
              onChange={(e) => setHouseLandData({...houseLandData, sellPrice: Number(e.target.value)})}
              className="input text-lg font-semibold" 
            />
          </div>

          <div className="input-group">
            <label className="label italic">取得成本 (B)</label>
            <input 
              type="number" value={houseLandData.buyPrice}
              onChange={(e) => setHouseLandData({...houseLandData, buyPrice: Number(e.target.value)})}
              className="input" 
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="input-group">
              <label className="label flex items-center gap-1">
                <Calendar size={14} /> 持有期間 (年)
              </label>
              <input 
                type="number" value={houseLandData.holdingYears}
                onChange={(e) => setHouseLandData({...houseLandData, holdingYears: Number(e.target.value)})}
                className="input" 
              />
            </div>
            <div className="input-group">
              <label className="label">改良費用</label>
              <input 
                type="number" value={houseLandData.expenses}
                onChange={(e) => setHouseLandData({...houseLandData, expenses: Number(e.target.value)})}
                className="input" 
              />
            </div>
          </div>

          <div className="p-3 bg-blue-50 border border-blue-100 rounded-lg">
             <div className="flex items-center gap-2 text-blue-700 text-xs font-bold mb-1">
                <Info size={14} /> 稅率參考
             </div>
             <p className="text-[11px] text-blue-600 leading-relaxed">
                2年內: 45% | 2-5年: 35% | 5-10年: 20% | 10年以上: 15%
             </p>
          </div>
        </div>

        {/* 結果區域 */}
        <div className="flex flex-col gap-4">
          <div className="card bg-white border-l-4 border-l-accent flex-1">
            <p className="text-slate-500 text-sm mb-1 uppercase tracking-wider">應納稅額預估</p>
            <div className="text-4xl font-black text-primary mb-2">
              ${calculateHouseLandTax().toLocaleString()}
            </div>
            <div className="flex items-center gap-2 text-green-600 text-xs font-medium">
               預估獲利: ${(houseLandData.sellPrice - houseLandData.buyPrice).toLocaleString()}
            </div>
          </div>

          <div className="card bg-slate-900 text-white flex-1 relative overflow-hidden">
             <div className="relative z-10">
                <h4 className="text-slate-400 text-xs mb-4 flex items-center gap-1">
                  <Calculator size={12} /> 稅務建議
                </h4>
                <ul className="space-y-3">
                  <li className="flex gap-2 text-sm items-start">
                    <ArrowRight size={16} className="text-accent flex-shrink-0 mt-0.5" />
                    <span>持有期間已達 {houseLandData.holdingYears} 年，適用稅率 {houseLandData.holdingYears <= 2 ? '45%' : houseLandData.holdingYears <= 5 ? '35%' : '20%'}。</span>
                  </li>
                  <li className="flex gap-2 text-sm items-start">
                    <ArrowRight size={16} className="text-accent flex-shrink-0 mt-0.5" />
                    <span>建議保留所有裝修與仲介費用收據，可有效降低稅基。</span>
                  </li>
                </ul>
             </div>
             {/* 裝飾背景 */}
             <div className="absolute -bottom-4 -right-4 text-white/5">
                <Landmark size={120} />
             </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TaxCalculator;
