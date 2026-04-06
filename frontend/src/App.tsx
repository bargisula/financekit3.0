import { useState } from 'react'
import TvmCalculator from './pages/Tools/TvmCalculator'
import AssetProjection from './pages/Tools/AssetProjection'
import TaxCalculator from './pages/Tools/TaxCalculator'
import RetirementPlanner from './pages/Tools/RetirementPlanner'
import EducationPlanner from './pages/Tools/EducationPlanner'
import InsurancePlanner from './pages/Tools/InsurancePlanner'
import ClientManager from './pages/Tools/ClientManager'
import FinancialDashboard from './pages/Client/FinancialDashboard'
import ReportPage from './pages/Tools/ReportPage'
import { ClientProvider, useClient } from './context/ClientContext'
import { Toaster } from 'react-hot-toast'
import { 
  LayoutDashboard, Receipt, ShieldCheck, UserCircle, 
  Menu, X, PieChart, ChevronRight, Settings, LogOut, Bell,
  Landmark, GraduationCap, ShieldAlert, Users, UserCheck, TrendingUp, FileText
} from 'lucide-react'

// --- Layout Wrapper ---
const AppLayout = () => {
  const [currentTab, setCurrentTab] = useState<'clients' | 'financials' | 'insurance' | 'retirement' | 'education' | 'tvm' | 'asset-projection' | 'tax' | 'report'>('clients');
  const [isSidebarOpen, setIsSidebarOpen] = useState(
    typeof window !== 'undefined' ? window.innerWidth >= 1024 : true
  );
  const { selectedClient, setSelectedClient } = useClient();

  const menuItems = [
    { id: 'clients', label: '客戶管理中心', icon: Users, desc: 'CRM 與規劃檔案存儲' },
    { id: 'financials', label: '財務分析核心', icon: PieChart, desc: '資產負債與收支診斷' },
    { id: 'insurance', label: '保險缺口分析', icon: ShieldCheck, desc: '風險責任與保障診斷' },
    { id: 'retirement', label: '退休金規劃', icon: Landmark, desc: '金流缺口與年金估計' },
    { id: 'education', label: '子女教育規劃', icon: GraduationCap, desc: '升學預算與目標儲蓄' },
    { id: 'tvm', label: '資產現值規劃', icon: LayoutDashboard, desc: '複利與貨幣時間價值' },
    { id: 'asset-projection', label: '資產增值規劃', icon: TrendingUp, desc: '多資產終值試算' },
    { id: 'report', label: '客戶規劃報告', icon: FileText, desc: '七層優先邏輯 · 理專建議' },
    { id: 'tax', label: '稅務優化工具', icon: Receipt, desc: '所得稅與節稅試算' },
  ];

  return (
    <div className="flex min-h-screen bg-surface-50 font-sans">
      
      {/* --- Mobile Sidebar Backdrop --- */}
      {isSidebarOpen && (
        <div 
          className="fixed inset-0 z-40 bg-navy-950/60 backdrop-blur-sm lg:hidden transition-opacity"
          onClick={() => setIsSidebarOpen(false)}
        />
      )}

      {/* --- Sidebar --- */}
      <aside className={`fixed inset-y-0 left-0 z-50 bg-navy-950 text-white transition-all duration-300 ease-in-out ${isSidebarOpen ? 'w-72 translate-x-0' : 'w-20 lg:translate-x-0 -translate-x-full'} flex flex-col border-r border-white/5 shadow-2xl lg:shadow-none`}>
        <div className="h-20 flex items-center px-6 gap-4 border-b border-white/5 overflow-hidden whitespace-nowrap">
          <div className="bg-gradient-to-br from-royal-600 to-royal-500 p-2 rounded-xl shrink-0 shadow-lg shadow-royal-600/20 border-l-2 border-royal-400">
            <ShieldCheck size={24} />
          </div>
          <div className={`${!isSidebarOpen && 'lg:opacity-0'} transition-opacity`}>
            <span className="font-black text-xl tracking-tighter block leading-none">FinanceKit</span>
            <span className="text-[10px] font-black text-royal-400 uppercase tracking-widest">Institutional 3.0</span>
          </div>
          <button onClick={() => setIsSidebarOpen(false)} className="ml-auto p-2 lg:hidden text-surface-400 hover:text-white">
            <X size={20} />
          </button>
        </div>

        {selectedClient && (
          <div className={`mx-4 mt-6 p-4 bg-royal-600/10 border border-royal-500/20 rounded-2xl flex items-center gap-3 ${!isSidebarOpen && 'lg:hidden'}`}>
             <div className="w-8 h-8 rounded-lg bg-royal-600/20 flex items-center justify-center text-royal-400 text-xs font-black shrink-0">
                {selectedClient.name.substring(0, 2)}
             </div>
             <div className={`overflow-hidden transition-all ${!isSidebarOpen && 'lg:w-0 lg:opacity-0'}`}>
                <p className="text-[10px] font-black text-royal-400 uppercase tracking-widest leading-none mb-1">正在服務</p>
                <p className="text-xs font-black truncate">{selectedClient.name}</p>
             </div>
             <button onClick={() => setSelectedClient(null)} className={`ml-auto text-surface-500 hover:text-white ${!isSidebarOpen && 'lg:hidden'}`}>
                <X size={14} />
             </button>
          </div>
        )}

        <nav className="flex-1 py-8 px-4 space-y-2 overflow-y-auto">
          {menuItems.map((item) => (
            <button
              key={item.id}
              onClick={() => {
                setCurrentTab(item.id as any);
                if (window.innerWidth < 1024) setIsSidebarOpen(false);
              }}
              className={`w-full flex items-center gap-4 px-4 py-3.5 rounded-xl transition-all group relative ${
                currentTab === item.id 
                ? 'bg-royal-600/15 text-royal-400 border-l-2 border-royal-500' 
                : 'text-surface-400 hover:bg-navy-800 hover:text-white'
              }`}
            >
              <item.icon size={20} className="shrink-0" />
              <div className={`text-left overflow-hidden whitespace-nowrap transition-all ${!isSidebarOpen && 'lg:opacity-0 lg:w-0'}`}>
                <p className="font-bold text-[10px] uppercase tracking-widest leading-none mb-1">{item.label}</p>
                <p className="text-[11px] opacity-50 font-medium truncate">{item.desc}</p>
              </div>
            </button>
          ))}
        </nav>

        <div className="p-4 border-t border-white/5 space-y-2">
          <button className="w-full flex items-center gap-4 px-4 py-3 text-surface-400 hover:text-white transition-colors">
            <Settings size={20} />
            {isSidebarOpen && <span className="text-[10px] font-black uppercase tracking-widest">系統設定</span>}
          </button>
          <div className={`flex items-center gap-4 px-4 py-4 rounded-2xl bg-white/5 border border-white/5 ${!isSidebarOpen && 'lg:justify-center'}`}>
            <div className="w-8 h-8 rounded-lg bg-royal-600/20 flex items-center justify-center text-royal-400 shrink-0">
              <UserCircle size={20} />
            </div>
            {isSidebarOpen && (
              <div className="overflow-hidden whitespace-nowrap">
                <p className="text-xs font-black leading-none mb-1 text-white">Advisor Mode</p>
                <p className="text-[10px] text-surface-500 font-bold uppercase tracking-tighter">Premium Access</p>
              </div>
            )}
          </div>
        </div>
      </aside>

      {/* --- Main Content Area --- */}
      <main className={`flex-1 transition-all duration-300 ${isSidebarOpen ? 'lg:pl-72' : 'lg:pl-20'} pb-24 lg:pb-0`}>
        <header className="h-20 bg-white border-b border-surface-200 sticky top-0 z-40 px-4 lg:px-8 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button onClick={() => setIsSidebarOpen(!isSidebarOpen)} className="p-2 hover:bg-surface-100 rounded-xl transition-colors text-surface-500">
              <Menu size={20} />
            </button>
            <h2 className="text-xs font-black text-surface-400 uppercase tracking-[0.2em] truncate max-w-[150px] sm:max-w-none">
              {menuItems.find(i => i.id === currentTab)?.label}
            </h2>
          </div>

          <div className="flex items-center gap-2 sm:gap-6">
            {selectedClient && (
              <div className="flex items-center gap-2 px-3 py-1.5 sm:px-4 sm:py-2 bg-royal-50 text-royal-600 rounded-xl border border-royal-100">
                 <UserCheck size={16} className="shrink-0" />
                 <span className="text-xs font-black uppercase tracking-widest truncate max-w-[80px] sm:max-w-none">{selectedClient.name}</span>
              </div>
            )}
            <button className="relative text-surface-400 hover:text-surface-600 transition-colors p-2">
              <Bell size={20} />
              <span className="absolute top-2 right-2 w-2 h-2 bg-danger-500 rounded-full border-2 border-white"></span>
            </button>
            <div className="h-8 w-px bg-surface-200 hidden sm:block"></div>
            <div className="flex items-center gap-3 hidden sm:flex">
              <div className="text-right hidden md:block">
                <p className="text-xs font-black text-surface-900 leading-none mb-0.5">Alpha User</p>
                <p className="text-[10px] text-surface-400 font-bold uppercase tracking-tight">Finance Consultant</p>
              </div>
              <div className="w-10 h-10 rounded-xl bg-surface-50 border border-surface-200 flex items-center justify-center text-surface-600 font-black text-xs shadow-sm">
                AU
              </div>
            </div>
          </div>
        </header>

        <div className="p-4 sm:p-8 lg:p-12">
          <div className="max-w-[1600px] mx-auto">
            {currentTab === 'clients' && <ClientManager onOpenClient={() => setCurrentTab('financials')} />}
            {currentTab === 'financials' && <FinancialDashboard onNavigate={setCurrentTab} />}
            {currentTab === 'insurance' && <InsurancePlanner />}
            {currentTab === 'retirement' && <RetirementPlanner />}
            {currentTab === 'education' && <EducationPlanner />}
            {currentTab === 'tvm' && <TvmCalculator />}
            {currentTab === 'asset-projection' && <AssetProjection />}
            {currentTab === 'report' && <ReportPage />}
            {currentTab === 'tax' && <TaxCalculator />}
          </div>
        </div>

        <footer className="px-8 lg:px-12 py-8 border-t border-surface-200 text-surface-400 text-xs font-bold uppercase tracking-[0.2em] flex flex-col sm:flex-row justify-between items-center gap-4">
          <span>© 2026 FinanceKit Institutional 3.0</span>
          <div className="flex gap-8">
            <a href="#" className="hover:text-surface-600 transition-colors">System Status</a>
            <a href="#" className="hover:text-surface-600 transition-colors">Security Audit</a>
          </div>
        </footer>
      </main>

      {/* --- Mobile Bottom Navigation --- */}
      <nav className="fixed bottom-0 inset-x-0 bg-white border-t border-surface-200 lg:hidden z-50 px-2 py-1 flex items-center justify-around shadow-[0_-10px_20px_rgba(0,0,0,0.05)]">
        {[
          { id: 'clients', label: '客戶', icon: Users },
          { id: 'financials', label: '財務', icon: PieChart },
          { id: 'retirement', label: '退休', icon: Landmark },
          { id: 'report', label: '報告', icon: FileText },
          { id: 'insurance', label: '保險', icon: ShieldCheck },
          { id: 'tax', label: '稅務', icon: Receipt },
        ].map((item) => (
          <button
            key={item.id}
            onClick={() => setCurrentTab(item.id as any)}
            className={`flex flex-col items-center gap-1 p-2 rounded-xl transition-all ${
              currentTab === item.id ? 'text-royal-600' : 'text-surface-400'
            }`}
          >
            <item.icon size={20} />
            <span className="text-[10px] font-black uppercase tracking-tighter">{item.label}</span>
          </button>
        ))}
        <button
          onClick={() => setIsSidebarOpen(true)}
          className="flex flex-col items-center gap-1 p-2 text-surface-400 rounded-xl"
        >
          <Menu size={20} />
          <span className="text-[10px] font-black uppercase tracking-tighter">更多</span>
        </button>
      </nav>

      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            borderRadius: '12px',
            fontSize: '13px',
            fontWeight: '600',
          },
        }}
      />
    </div>
  )
}

function App() {
  return (
    <ClientProvider>
      <AppLayout />
    </ClientProvider>
  )
}

export default App
