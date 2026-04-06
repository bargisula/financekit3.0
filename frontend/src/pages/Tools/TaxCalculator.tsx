import React, { useState, useEffect } from 'react';
import { 
  Landmark, Receipt, Calendar, Info, Calculator, 
  ArrowRight, Activity, Wallet, Percent, Car, Home,
  UserCheck, Users, Heart
} from 'lucide-react';
import { calcApi, TaxReportRequest, TaxReportResponse } from '../../api/calcApi';
import { useClient } from '../../context/ClientContext';
import { formatCurrency } from '../../utils/format';

const TaxCalculator: React.FC = () => {
  const { selectedClient } = useClient();
  const [taxType, setTaxType] = useState<'general' | 'house_land' | 'gift_estate'>('general');
  const [isLoading, setIsLoading] = useState(false);
  
  // --- General Tax Analysis State (Backend) ---
  const [generalData, setGeneralData] = useState<TaxReportRequest>({
    annual_income: 1200000,
    overseas_income: 0,
    dependents: 0,
    marital_status: "單身",
    house_value: 0,
    land_value: 0,
    land_usage: "自用住宅",
    car_engine_cc: 1800
  });
  const [generalResult, setGeneralResult] = useState<TaxReportResponse | null>(null);

  // --- House and Land Gain Tax State (Client-side + CONTENT-01) ---
  const [houseLandData, setHouseLandData] = useState({
    sellPrice: 20000000,
    buyPrice: 15000000,
    expenses: 500000,
    holdingYears: 6,
    landValueIncrement: 100000,
    isSelfUsed: true, // CONTENT-01: 自用住宅優惠
  });

  // Sync with selected client if available
  useEffect(() => {
    if (selectedClient?.financial_data) {
      const fd = selectedClient.financial_data;
      setGeneralData(prev => ({
        ...prev,
        annual_income: ((fd.income?.monthly_salary || 0) * 12) + (fd.income?.bonus_annual || 0),
        house_value: fd.assets?.real_estate || 0,
      }));
    }
  }, [selectedClient?.id]);

  const calculateGeneralTax = async () => {
    setIsLoading(true);
    try {
      const response = await calcApi.analyzeTax(generalData);
      setGeneralResult(response.data);
    } catch (error) {
      console.error("General tax calculation failed", error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (taxType === 'general') calculateGeneralTax();
  }, [taxType]);

  const calculateHouseLandTax = () => {
    const { sellPrice, buyPrice, expenses, landValueIncrement, holdingYears, isSelfUsed } = houseLandData;
    let profit = sellPrice - buyPrice - expenses - landValueIncrement;
    
    let taxAmount = 0;
    let taxableProfit = profit;
    let appliedRate = 0;

    if (isSelfUsed && holdingYears >= 6) {
      taxableProfit = Math.max(0, profit - 4000000);
      appliedRate = 0.10; 
    } else {
      if (holdingYears > 10) appliedRate = 0.15;
      else if (holdingYears > 5) appliedRate = 0.20;
      else if (holdingYears > 2) appliedRate = 0.35;
      else appliedRate = 0.45;
    }

    taxAmount = Math.max(0, taxableProfit * appliedRate);
    return { taxAmount, profit, taxableProfit, appliedRate };
  };

  const hlResult = calculateHouseLandTax();

  return (
    <div className="space-y-8 pb-20">
      
      {/* Page Header */}
      <div className="flex flex-col xl:flex-row xl:items-end justify-between gap-6">
        <div>
          <h1 className="text-3xl font-black text-surface-900 tracking-tight flex items-center gap-3">
            <Receipt className="text-royal-600" size={32} /> 專業稅務試算與優化
          </h1>
          <p className="text-sm font-bold text-surface-400 uppercase tracking-[0.2em] mt-2">Tax Optimization & Strategic Planning</p>
        </div>
        
        {/* Tab Switcher */}
        <div className="flex bg-surface-100 p-1.5 rounded-2xl self-start">
          <button 
            onClick={() => setTaxType('general')}
            className={`px-6 py-2.5 rounded-xl text-[11px] font-black uppercase tracking-widest transition-all ${taxType === 'general' ? 'bg-white shadow-lg text-royal-600' : 'text-surface-500 hover:text-surface-700'}`}
          >
            綜合稅務分析
          </button>
          <button 
            onClick={() => setTaxType('house_land')}
            className={`px-6 py-2.5 rounded-xl text-[11px] font-black uppercase tracking-widest transition-all ${taxType === 'house_land' ? 'bg-white shadow-lg text-royal-600' : 'text-surface-500 hover:text-surface-700'}`}
          >
            房地合一稅
          </button>
          <button 
            onClick={() => setTaxType('gift_estate')}
            className={`px-6 py-2.5 rounded-xl text-[11px] font-black uppercase tracking-widest transition-all ${taxType === 'gift_estate' ? 'bg-white shadow-lg text-royal-600' : 'text-surface-500 hover:text-surface-700'}`}
          >
            遺產與贈與
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-8">
        
        <div className="xl:col-span-4 space-y-6">
          <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-sm">
            <h3 className="text-xs font-black text-surface-400 uppercase tracking-widest mb-8 flex items-center gap-2">
              <Calculator size={16} className="text-royal-500" /> 
              {taxType === 'general' ? '年度所得與資產' : taxType === 'house_land' ? '不動產交易資訊' : '傳承規劃參數'}
            </h3>

            {taxType === 'general' && (
              <div className="space-y-6">
                <DenseInput 
                  label="年度總收入 (年薪+獎金)" value={generalData.annual_income} 
                  onChange={(v: any) => setGeneralData({...generalData, annual_income: parseFloat(v) || 0})}
                  unit="TWD" icon={<Wallet size={14} />}
                />
                <DenseInput 
                  label="海外所得" value={generalData.overseas_income} 
                  onChange={(v: any) => setGeneralData({...generalData, overseas_income: parseFloat(v) || 0})}
                  unit="TWD" icon={<Info size={14} />}
                />
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <label className="text-xs font-black text-surface-400 uppercase tracking-widest ml-1">婚姻狀況</label>
                    <select 
                      value={generalData.marital_status}
                      onChange={(e) => setGeneralData({...generalData, marital_status: e.target.value})}
                      className="w-full bg-surface-50 border border-surface-200 rounded-2xl px-4 py-3 text-sm font-black text-surface-800 outline-none focus:border-royal-500 transition-all appearance-none"
                    >
                      <option value="單身">單身</option>
                      <option value="已婚">已婚</option>
                    </select>
                  </div>
                  <DenseInput 
                    label="扶養人數" value={generalData.dependents} 
                    onChange={(v: any) => setGeneralData({...generalData, dependents: parseInt(v) || 0})}
                    icon={<Users size={14} />}
                  />
                </div>
                
                <div className="h-px bg-surface-100 my-2"></div>
                
                <div className="grid grid-cols-2 gap-4">
                  <DenseInput 
                    label="房屋現值" value={generalData.house_value} 
                    onChange={(v: any) => setGeneralData({...generalData, house_value: parseFloat(v) || 0})}
                    unit="TWD" icon={<Home size={14} />}
                  />
                  <DenseInput 
                    label="土地現值" value={generalData.land_value} 
                    onChange={(v: any) => setGeneralData({...generalData, land_value: parseFloat(v) || 0})}
                    unit="TWD" icon={<Landmark size={14} />}
                  />
                </div>
                
                <div className="space-y-2">
                  <label className="text-xs font-black text-surface-400 uppercase tracking-widest ml-1">土地用途</label>
                  <select 
                    value={generalData.land_usage}
                    onChange={(e) => setGeneralData({...generalData, land_usage: e.target.value})}
                    className="w-full bg-surface-50 border border-surface-200 rounded-2xl px-4 py-3 text-sm font-black text-surface-800 outline-none focus:border-royal-500 transition-all appearance-none"
                  >
                    <option value="自用住宅">自用住宅 (0.2%)</option>
                    <option value="一般用地">一般用地 (1.0% 起)</option>
                  </select>
                </div>

                <DenseInput 
                  label="汽車排氣量 (cc)" value={generalData.car_engine_cc} 
                  onChange={(v: any) => setGeneralData({...generalData, car_engine_cc: parseInt(v) || 0})}
                  unit="CC" icon={<Car size={14} />}
                />

                <button 
                  onClick={calculateGeneralTax}
                  disabled={isLoading}
                  className="w-full py-4 bg-royal-600 text-white rounded-2xl text-[11px] font-black uppercase tracking-widest hover:bg-royal-700 transition-all flex items-center justify-center gap-2"
                >
                  <Activity size={16} className={isLoading ? 'animate-spin' : ''} /> 執行分析
                </button>
              </div>
            )}

            {taxType === 'house_land' && (
              <div className="space-y-6">
                <DenseInput 
                  label="預計出售總價" value={houseLandData.sellPrice} 
                  onChange={(v: any) => setHouseLandData({...houseLandData, sellPrice: parseFloat(v) || 0})}
                  unit="TWD"
                />
                <DenseInput 
                  label="原始取得成本" value={houseLandData.buyPrice} 
                  onChange={(v: any) => setHouseLandData({...houseLandData, buyPrice: parseFloat(v) || 0})}
                  unit="TWD"
                />
                <div className="grid grid-cols-2 gap-4">
                  <DenseInput 
                    label="持有年數" value={houseLandData.holdingYears} 
                    onChange={(v: any) => setHouseLandData({...houseLandData, holdingYears: parseFloat(v) || 0})}
                    icon={<Calendar size={14} />}
                  />
                  <DenseInput 
                    label="改良與交易費" value={houseLandData.expenses} 
                    onChange={(v: any) => setHouseLandData({...houseLandData, expenses: parseFloat(v) || 0})}
                    unit="TWD"
                  />
                </div>
                <DenseInput 
                  label="土地漲價總數額" value={houseLandData.landValueIncrement} 
                  onChange={(v: any) => setHouseLandData({...houseLandData, landValueIncrement: parseFloat(v) || 0})}
                  unit="TWD"
                />
                
                <div className="p-4 bg-royal-50 rounded-2xl border border-royal-100 flex items-center justify-between">
                   <div className="flex items-center gap-3">
                      <div className="p-2 bg-royal-600 rounded-lg text-white">
                         <Home size={16} />
                      </div>
                      <div>
                         <p className="text-xs font-black text-royal-900 uppercase tracking-tight">符合自用住宅優惠</p>
                         <p className="text-xs text-royal-600 font-bold italic">持有並設籍滿 6 年</p>
                      </div>
                   </div>
                   <input 
                     type="checkbox" 
                     checked={houseLandData.isSelfUsed}
                     onChange={(e) => setHouseLandData({...houseLandData, isSelfUsed: e.target.checked})}
                     className="w-5 h-5 accent-royal-600"
                   />
                </div>

                <div className="bg-surface-50 p-6 rounded-2xl border border-surface-100">
                  <h4 className="text-xs font-black text-surface-400 uppercase tracking-widest mb-3">稅率速查表</h4>
                  <ul className="space-y-2">
                    <li className="flex justify-between text-xs font-bold">
                       <span className="text-surface-500">2 年內</span>
                       <span className="text-danger-500 font-black">45%</span>
                    </li>
                    <li className="flex justify-between text-xs font-bold">
                       <span className="text-surface-500">2 - 5 年</span>
                       <span className="text-warn-500 font-black">35%</span>
                    </li>
                    <li className="flex justify-between text-xs font-bold">
                       <span className="text-surface-500">自用住宅 (滿6年)</span>
                       <span className="text-royal-600 font-black">10% (免稅額 400 萬)</span>
                    </li>
                  </ul>
                </div>
              </div>
            )}

            {taxType === 'gift_estate' && (
              <div className="py-12 flex flex-col items-center justify-center text-center space-y-4">
                 <Activity size={40} className="text-surface-200 animate-pulse" />
                 <div>
                    <p className="text-sm font-black text-surface-600">傳承稅務模組規劃中</p>
                    <p className="text-xs font-bold text-surface-400 uppercase tracking-widest mt-1">Available in Next Update</p>
                 </div>
              </div>
            )}
          </div>
        </div>

        <div className="xl:col-span-8 space-y-8">
          
          {taxType === 'general' && (
            <>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <ResultCard 
                  label="綜合所得稅預估" 
                  value={formatCurrency(generalResult?.income_tax || 0)}
                  desc="包含薪資、海外所得合併計算"
                  status="royal"
                  icon={<Receipt size={20} />}
                />
                <ResultCard 
                  label="不動產持有稅額" 
                  value={formatCurrency((generalResult?.property_tax || 0) + (generalResult?.land_tax || 0))}
                  desc="房屋稅與地價稅總計"
                  status="warn"
                  icon={<Home size={20} />}
                />
                <ResultCard 
                  label="總賦稅負擔" 
                  value={formatCurrency(generalResult?.total_tax || 0)}
                  desc={`實質稅率預估: ${generalResult?.tax_rate_overall || 0}%`}
                  status="danger"
                  icon={<Percent size={20} />}
                />
              </div>

              <div className="bg-white border border-surface-200 rounded-3xl p-10 shadow-sm relative overflow-hidden">
                <div className="absolute -top-12 -right-12 text-surface-50 opacity-10">
                   <Landmark size={240} />
                </div>

                <div className="relative z-10 flex flex-col lg:flex-row gap-12">
                   <div className="lg:w-1/2 space-y-6">
                      <h3 className="text-xl font-black text-surface-900 tracking-tight flex items-center gap-3">
                         所得稅級距細目 <Info size={18} className="text-surface-300" />
                      </h3>
                      <div className="space-y-3">
                         {generalResult?.income_tax_breakdown.map((item, i) => (
                            <div key={i} className="flex items-center justify-between p-4 bg-surface-50 rounded-2xl border border-surface-100 group hover:border-royal-200 transition-all">
                               <div>
                                  <p className="text-xs font-black text-surface-400 uppercase tracking-widest mb-1">級距: {item.range_desc}</p>
                                  <p className="text-xs font-black text-surface-800">課稅額: {formatCurrency(item.taxable_amount)}</p>
                                </div>
                               <div className="text-right">
                                  <p className="text-sm font-black text-royal-600">{item.rate}</p>
                                  <p className="text-xs font-bold text-surface-400">稅額: {formatCurrency(item.tax_amount)}</p>
                               </div>
                            </div>
                         )) || (
                            <div className="py-20 text-center text-surface-400 font-bold italic text-sm">請在左側輸入數據並點擊「執行分析」</div>
                         )}
                      </div>
                   </div>

                   <div className="lg:w-1/2 space-y-8">
                      <div className="space-y-6">
                         <h4 className="text-[11px] font-black text-surface-900 uppercase tracking-[0.2em] flex items-center gap-2">
                            <Activity size={16} className="text-royal-600" /> 稅務優化建議
                         </h4>
                         <div className="space-y-3">
                            {generalResult?.suggestions.map((s, i) => (
                               <div key={i} className="flex gap-4 p-5 bg-royal-50/50 rounded-[24px] border border-royal-100">
                                  <div className="p-2 bg-white rounded-xl shadow-sm self-start text-royal-600">
                                     <ArrowRight size={14} />
                                  </div>
                                  <p className="text-[11px] font-bold text-surface-600 leading-relaxed">{s}</p>
                               </div>
                            ))}
                            {(!generalResult || generalResult.suggestions.length === 0) && (
                               <p className="text-xs text-surface-400 italic">目前尚無特定優化建議。</p>
                            )}
                         </div>
                      </div>

                      <div className="space-y-6">
                        <h4 className="text-[11px] font-black text-surface-900 uppercase tracking-[0.2em] flex items-center gap-2">
                            <Info size={16} className="text-royal-600" /> 法規變動提醒
                        </h4>
                        <div className="p-6 bg-navy-950 rounded-3xl text-white">
                           <ul className="space-y-4">
                             <li className="flex gap-3 items-start">
                                <div className="w-1.5 h-1.5 rounded-full bg-royal-500 mt-1.5 shrink-0"></div>
                                <p className="text-xs font-medium text-surface-300 italic leading-relaxed">2024 年度基本所得額(最低稅負制)免稅額調高至 750 萬元，海外所得規劃空間增加。</p>
                             </li>
                             <li className="flex gap-3 items-start">
                                <div className="w-1.5 h-1.5 rounded-full bg-royal-500 mt-1.5 shrink-0"></div>
                                <p className="text-xs font-medium text-surface-300 italic leading-relaxed">自用住宅地價稅優惠稅率(0.2%)需於每年 9 月 22 日前申請，逾期將延至次年適用。</p>
                             </li>
                           </ul>
                        </div>
                      </div>
                   </div>
                </div>
              </div>
            </>
          )}

          {taxType === 'house_land' && (
            <>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <ResultCard 
                  label="預估交易利得" 
                  value={formatCurrency(hlResult.profit)}
                  desc="售價 - 成本 - 費用 - 土地漲價"
                  status="royal"
                  icon={<TrendingUp size={20} />}
                />
                <ResultCard 
                  label="課稅所得額" 
                  value={formatCurrency(hlResult.taxableProfit)}
                  desc={houseLandData.isSelfUsed && houseLandData.holdingYears >= 6 ? "已扣除 400 萬免稅額" : "未符合自用免稅條件"}
                  status="warn"
                  icon={<Calculator size={20} />}
                />
                <ResultCard 
                  label="應納房地合一稅" 
                  value={formatCurrency(hlResult.taxAmount)}
                  desc={`適用稅率: ${(hlResult.appliedRate * 100).toFixed(0)}%`}
                  status="danger"
                  icon={<Receipt size={20} />}
                />
              </div>

              <div className="bg-navy-950 rounded-3xl p-12 text-white shadow-2xl relative overflow-hidden">
                 <div className="absolute top-0 right-0 p-10 opacity-5">
                    <Home size={280} />
                 </div>
                 <div className="relative z-10 max-w-2xl">
                    <h3 className="text-xs font-black uppercase tracking-[0.3em] text-royal-400 mb-8 flex items-center gap-2">
                       <Activity size={14} /> 交易策略與優化
                    </h3>
                    
                    <div className="space-y-8">
                       <div className="flex gap-6">
                          <div className="w-12 h-12 rounded-2xl bg-royal-600 flex items-center justify-center shrink-0 shadow-lg shadow-royal-600/20">
                             <Heart size={20} />
                          </div>
                          <div>
                             <h4 className="text-sm font-black mb-2 tracking-tight">自用住宅 400 萬免稅額優勢</h4>
                             <p className="text-xs text-surface-400 leading-relaxed font-medium">
                                {houseLandData.isSelfUsed && houseLandData.holdingYears >= 6 
                                  ? "恭喜！您已符合自用住宅優惠條件。目前試算已扣除 400 萬免稅額，並適用 10% 優惠稅率，這將為您省下可觀稅費。"
                                  : `若能持有並設籍滿 6 年，您將可享有 400 萬元的免稅額。以目前獲利試算，若符合條件稅金將從 ${formatCurrency(hlResult.taxAmount)} 大幅降低。`}
                             </p>
                          </div>
                       </div>

                       <div className="flex gap-6">
                          <div className="w-12 h-12 rounded-2xl bg-success-600 flex items-center justify-center shrink-0 shadow-lg shadow-success-600/20">
                             <TrendingUp size={20} />
                          </div>
                          <div>
                             <h4 className="text-sm font-black mb-2 tracking-tight">重購退稅規劃提示</h4>
                             <p className="text-xs text-surface-400 leading-relaxed font-medium">
                                若您在兩年內有換屋需求（不論先買後賣或先賣後買），只要符合自用住宅條件，可以申請「重購退稅」，按比例退還本次繳納的房地合一稅。
                             </p>
                          </div>
                       </div>
                    </div>

                    <div className="mt-12 pt-10 border-t border-white/10 flex items-center gap-4">
                       <div className="p-3 bg-white/5 rounded-xl text-royal-400">
                          <Info size={20} />
                       </div>
                       <p className="text-xs text-surface-500 font-bold italic leading-relaxed">
                          註：以上試算僅供參考。房地合一稅之「自用住宅」需滿足本人、配偶 or 未成年子女辦竣戶籍登記、居住連續滿 6 年，且 6 年內未曾適用此優惠之規定。
                       </p>
                    </div>
                 </div>
              </div>
            </>
          )}

          {taxType === 'gift_estate' && (
             <div className="h-full flex items-center justify-center p-20 bg-surface-50 rounded-3xl border border-dashed border-surface-200">
                <div className="text-center max-w-sm">
                   <div className="w-16 h-16 bg-white rounded-2xl shadow-sm flex items-center justify-center mx-auto mb-6 text-surface-300">
                      <Calculator size={32} />
                   </div>
                   <h3 className="text-lg font-black text-surface-800 mb-2 tracking-tight">傳承與節稅模組開發中</h3>
                   <p className="text-xs text-surface-400 font-medium leading-relaxed">
                      我們正在針對 2024 年最新的遺產與贈與稅免稅額（1,333 萬與 244 萬）開發更精準的對比試算工具。
                   </p>
                   <div className="mt-8 flex gap-2 justify-center">
                      <div className="px-3 py-1 bg-royal-100 text-royal-600 rounded-full text-xs font-black uppercase tracking-widest">Estate Tax</div>
                      <div className="px-3 py-1 bg-success-100 text-success-600 rounded-full text-xs font-black uppercase tracking-widest">Gift Tax</div>
                      <div className="px-3 py-1 bg-warn-100 text-warn-600 rounded-full text-xs font-black uppercase tracking-widest">Trusts</div>
                   </div>
                </div>
             </div>
          )}

        </div>
      </div>
    </div>
  );
};

const DenseInput = ({ label, value, onChange, unit, icon, color = 'surface' }: any) => {
  const [isFocused, setIsFocused] = useState(false);
  const displayValue = isFocused ? (value === 0 ? '' : value.toString()) : (value === 0 ? '0' : new Intl.NumberFormat('en-US').format(value));

  const borderColors: any = {
    surface: 'focus-within:border-surface-400',
    royal: 'focus-within:border-royal-500',
    success: 'focus-within:border-success-500',
  };

  return (
    <div className="space-y-2 group">
      <label className="text-xs font-black text-surface-400 uppercase tracking-widest ml-1">{label}</label>
      <div className={`relative flex items-center border border-surface-200 bg-surface-50/50 rounded-2xl px-4 py-3 transition-all ${borderColors[color]}`}>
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
          className="w-full bg-transparent text-sm font-black outline-none text-surface-800 placeholder:text-surface-200"
        />
        {unit && <span className="text-xs font-bold text-surface-300 ml-2 uppercase">{unit}</span>}
      </div>
    </div>
  );
};

const ResultCard = ({ label, value, desc, status, icon }: any) => {
  const styles: any = {
    royal: 'bg-royal-50 border-royal-100 text-royal-700',
    success: 'bg-success-50 border-success-100 text-success-700',
    danger: 'bg-danger-50 border-danger-100 text-danger-700',
    warn: 'bg-warn-50 border-warn-100 text-warn-700',
  };

  return (
    <div className={`p-8 rounded-2xl border bg-white shadow-sm hover:shadow-md transition-all`}>
      <div className="flex justify-between items-start mb-6">
        <div className={`p-3 rounded-2xl ${styles[status].split(' ')[0]} border ${styles[status].split(' ')[1]}`}>
          {icon}
        </div>
      </div>
      <div>
        <p className="text-xs font-black text-surface-400 uppercase tracking-widest mb-1">{label}</p>
        <p className={`text-2xl font-black tracking-tight leading-none mb-3 ${styles[status].split(' ')[2]}`}>{value}</p>
        <p className="text-xs font-bold text-surface-400 italic">{desc}</p>
      </div>
    </div>
  );
};

const TrendingUp = ({ size, className }: any) => (
  <svg 
    xmlns="http://www.w3.org/2000/svg" 
    width={size} height={size} 
    viewBox="0 0 24 24" fill="none" 
    stroke="currentColor" strokeWidth="2" 
    strokeLinecap="round" strokeLinejoin="round" 
    className={className}
  >
    <polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline>
    <polyline points="17 6 23 6 23 12"></polyline>
  </svg>
);

export default TaxCalculator;
