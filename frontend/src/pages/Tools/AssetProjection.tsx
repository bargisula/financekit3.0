import React, { useState } from 'react';
import { calcApi, AssetItem, AssetProjectionResponse } from '../../api/calcApi';
import { 
  TrendingUp, Plus, Trash2, Activity, PieChart, 
  Wallet, BarChart3, ArrowUpRight, CheckCircle2, Info, Save
} from 'lucide-react';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, 
  Tooltip as RechartsTooltip, ResponsiveContainer, Legend, AreaChart, Area
} from 'recharts';
import { formatCurrency, formatCurrencyShort } from '../../utils/format';
import { useClient } from '../../context/ClientContext';
import { toast } from 'react-hot-toast';

const ASSET_TYPES = [
  { value: 'stock',       label: '股票' },
  { value: 'etf',         label: 'ETF' },
  { value: 'fund',        label: '基金' },
  { value: 'bond',        label: '債券' },
  { value: 'cash',        label: '定存/現金' },
  { value: 'real_estate', label: '不動產' },
  { value: 'other',       label: '其他' },
];

const AssetProjection: React.FC = () => {
  const [years, setYears] = useState(20);
  const [assets, setAssets] = useState<AssetItem[]>([
    { name: '台股 ETF', asset_type: 'etf', current_value: 500000, annual_return_rate: 7.0, monthly_addition: 5000 }
  ]);
  const [result, setResult] = useState<AssetProjectionResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const { selectedClient } = useClient();

  const handleSave = async () => {
    if (!selectedClient) { toast.error('請先選擇客戶'); return; }
    try {
      await calcApi.updateClient(selectedClient.id, { asset_plan: { assets, years } });
      toast.success('資產規劃已儲存至客戶檔案');
    } catch { toast.error('儲存失敗'); }
  };

  const addAsset = () => {
    setAssets([...assets, { name: '新資產', asset_type: 'stock', current_value: 0, annual_return_rate: 5.0, monthly_addition: 0 }]);
  };

  const removeAsset = (index: number) => {
    setAssets(assets.filter((_, i) => i !== index));
  };

  const updateAsset = (index: number, field: keyof AssetItem, value: any) => {
    const newAssets = [...assets];
    newAssets[index] = { ...newAssets[index], [field]: value };
    setAssets(newAssets);
  };

  const handleCalculate = async () => {
    setIsLoading(true);
    try {
      const response = await calcApi.projectAssets({ assets, years });
      setResult(response.data);
    } catch (error) {
      console.error("Projection failed", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="space-y-8 pb-20 font-sans">
      
      {/* Page Header */}
      <div className="flex flex-col xl:flex-row xl:items-center justify-between gap-6">
        <div>
          <h1 className="text-3xl font-black text-surface-900 tracking-tight flex items-center gap-3">
            <TrendingUp className="text-royal-600" size={32} /> 資產增值規劃
          </h1>
          <p className="text-sm font-bold text-surface-400 uppercase tracking-widest mt-2">Multi-Asset Wealth Projection</p>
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
            onClick={handleCalculate}
            disabled={isLoading}
            className="w-full sm:w-auto flex items-center justify-center gap-3 px-8 py-4 bg-royal-600 text-white rounded-2xl text-[11px] font-black uppercase tracking-widest hover:bg-royal-700 transition-all shadow-xl shadow-royal-600/25 disabled:opacity-50"
          >
            <Activity size={18} className={isLoading ? 'animate-spin' : ''} /> 
            {isLoading ? '計算中...' : '開始試算'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-8">
        
        {/* Left Column: Asset Inputs */}
        <div className="xl:col-span-5 space-y-6">
          <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card">
            <div className="flex items-center justify-between mb-8">
               <h3 className="text-xs font-black text-surface-400 uppercase tracking-widest flex items-center gap-2">
                 <Wallet size={16} className="text-royal-500" /> 資產清單與預期投報
               </h3>
               <div className="flex items-center gap-2">
                  <span className="text-[10px] font-black text-surface-400 uppercase">試算年數</span>
                  <input 
                    type="number" 
                    value={years} 
                    onChange={(e) => setYears(parseInt(e.target.value)||0)}
                    className="w-16 bg-surface-50 border border-surface-200 rounded-lg px-2 py-1 text-xs font-black text-surface-800 outline-none focus:border-royal-500"
                  />
               </div>
            </div>
            
            <div className="space-y-6">
              {assets.map((asset, idx) => (
                <div key={idx} className="p-6 bg-surface-50/50 border border-surface-200 rounded-2xl space-y-4 relative group">
                  <button 
                    onClick={() => removeAsset(idx)}
                    className="absolute top-4 right-4 p-2 text-surface-300 hover:text-danger-500 opacity-0 group-hover:opacity-100 transition-all"
                  >
                    <Trash2 size={16} />
                  </button>

                  <div className="grid grid-cols-2 gap-4">
                    <DenseInput 
                      label="資產名稱" value={asset.name} 
                      onChange={(v: any) => updateAsset(idx, 'name', v)} 
                      type="text"
                    />
                    <div className="space-y-1.5">
                      <label className="text-[10px] font-black text-surface-500 uppercase tracking-widest ml-1">資產類型</label>
                      <select 
                        value={asset.asset_type}
                        onChange={(e) => updateAsset(idx, 'asset_type', e.target.value)}
                        className="w-full bg-surface-50 border border-surface-200 rounded-xl px-4 py-2.5 text-xs font-black text-surface-800 outline-none focus:border-royal-500 appearance-none"
                      >
                        {ASSET_TYPES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
                      </select>
                    </div>
                  </div>

                  <div className="grid grid-cols-3 gap-3">
                    <DenseInput 
                      label="現值 (TWD)" value={asset.current_value} 
                      onChange={(v: any) => updateAsset(idx, 'current_value', parseFloat(v)||0)}
                      unit=""
                    />
                    <DenseInput 
                      label="投報率 (%)" value={asset.annual_return_rate} 
                      onChange={(v: any) => updateAsset(idx, 'annual_return_rate', parseFloat(v)||0)}
                      unit="%"
                    />
                    <DenseInput 
                      label="每月加碼" value={asset.monthly_addition} 
                      onChange={(v: any) => updateAsset(idx, 'monthly_addition', parseFloat(v)||0)}
                      unit=""
                    />
                  </div>
                </div>
              ))}

              <button 
                onClick={addAsset}
                className="w-full py-4 border-2 border-dashed border-surface-200 rounded-2xl text-[11px] font-black uppercase tracking-widest text-surface-400 hover:border-royal-300 hover:text-royal-500 transition-all flex items-center justify-center gap-2"
              >
                <Plus size={16} /> 新增資產項目
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Projection Results */}
        <div className="xl:col-span-7 space-y-8">
          
          {/* Result Cards */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <ResultCard 
              label="預估終值總計" 
              value={formatCurrency(result?.final_total || 0)}
              desc={`經過 ${years} 年增值後`}
              status="royal"
              icon={<TrendingUp size={20} />}
            />
            <ResultCard 
              label="總投入本金" 
              value={formatCurrency(result?.total_principal || 0)}
              desc="包含現值與加碼總和"
              status="surface"
              icon={<Wallet size={20} />}
            />
            <ResultCard 
              label="預估獲利總額" 
              value={formatCurrency(result?.total_return || 0)}
              desc={`獲利率約 ${result ? ((result.total_return / result.total_principal) * 100).toFixed(1) : 0}%`}
              status="success"
              icon={<ArrowUpRight size={20} />}
            />
          </div>

          {/* Chart Section */}
          <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card">
            <div className="flex items-center justify-between mb-10">
              <div>
                <h3 className="text-xl font-black text-surface-900 tracking-tight">財富成長趨勢預測</h3>
                <p className="text-xs font-bold text-surface-400 uppercase tracking-widest mt-1">Growth projection over {years} years</p>
              </div>
            </div>

            <div className="h-[400px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={result?.timeline} margin={{ top: 10, right: 30, left: 0, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorValue" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.2}/>
                      <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                  <XAxis 
                    dataKey="year" 
                    axisLine={false} 
                    tickLine={false} 
                    tick={{ fontSize: 10, fontWeight: 700, fill: '#94a3b8' }}
                    label={{ value: '年份', position: 'insideBottomRight', offset: -10, fontSize: 10, fontWeight: 700, fill: '#94a3b8' }}
                  />
                  <YAxis 
                    axisLine={false} 
                    tickLine={false} 
                    tickFormatter={(val) => formatCurrencyShort(val)}
                    tick={{ fontSize: 10, fontWeight: 700, fill: '#94a3b8' }}
                  />
                  <RechartsTooltip 
                    contentStyle={{ borderRadius: '20px', border: 'none', boxShadow: '0 20px 25px -5px rgb(0 0 0 / 0.1)', padding: '15px' }}
                    formatter={(value: number) => [formatCurrency(value), "總資產"]}
                  />
                  <Area 
                    type="monotone" 
                    dataKey="total_value" 
                    stroke="#2563eb" 
                    strokeWidth={3}
                    fillOpacity={1} 
                    fill="url(#colorValue)" 
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>

            <div className="mt-8 pt-8 border-t border-surface-100">
               <div className="flex items-center gap-2 mb-4 text-royal-600">
                  <Info size={16} />
                  <span className="text-xs font-black uppercase tracking-widest">試算說明</span>
               </div>
               <p className="text-xs text-surface-500 leading-relaxed">
                 本試算採簡化年複利模型。每月加碼金額假設於年中平均投入。
                 預期投報率為假設值，實際市場表現可能有所不同。
                 試算結果未考慮稅負及各類管理手續費，僅供長期資產增值趨勢參考。
               </p>
            </div>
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

const ResultCard = ({ label, value, desc, status, icon }: any) => {
  const stripeColors: any = {
    royal: 'border-royal-500',
    surface: 'border-surface-300',
    success: 'border-success-500',
  };

  const badgeStyles: any = {
    royal: 'bg-royal-50 text-royal-600',
    surface: 'bg-surface-50 text-surface-600',
    success: 'bg-success-50 text-success-600',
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
        <p className="text-2xl font-black tracking-tight text-surface-900">{value}</p>
      </div>
      <div className="mt-4 flex items-center">
        <span className={`text-[10px] font-black px-2 py-0.5 rounded-full uppercase tracking-tighter ${badgeStyles[status]}`}>
          {desc}
        </span>
      </div>
    </div>
  );
};

export default AssetProjection;
