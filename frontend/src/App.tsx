import { useState } from 'react'
import TvmCalculator from './pages/Tools/TvmCalculator'
import TaxCalculator from './pages/Tools/TaxCalculator'
import { Calculator, Receipt } from 'lucide-react'

function App() {
  const [currentTab, setCurrentTab] = useState<'tvm' | 'tax'>('tvm');

  return (
    <div className="min-h-screen bg-slate-50">
      {/* 簡單的導覽列 */}
      <nav className="bg-white border-b border-slate-200 sticky top-0 z-50">
        <div className="max-w-4xl mx-auto px-4 flex justify-between h-14 items-center">
          <span className="font-bold text-primary tracking-tight">FinanceKit 3.0</span>
          <div className="flex gap-1">
            <button 
              onClick={() => setCurrentTab('tvm')}
              className={`p-2 rounded-lg transition-colors ${currentTab === 'tvm' ? 'bg-accent/10 text-accent' : 'text-slate-500 hover:bg-slate-100'}`}
              title="TVM 計算機"
            >
              <Calculator size={20} />
            </button>
            <button 
              onClick={() => setCurrentTab('tax')}
              className={`p-2 rounded-lg transition-colors ${currentTab === 'tax' ? 'bg-accent/10 text-accent' : 'text-slate-500 hover:bg-slate-100'}`}
              title="稅務試算"
            >
              <Receipt size={20} />
            </button>
          </div>
        </div>
      </nav>

      <main>
        {currentTab === 'tvm' ? <TvmCalculator /> : <TaxCalculator />}
      </main>
    </div>
  )
}

export default App
