import React, { useState, useEffect } from 'react';
import { calcApi, ClientResponse } from '../../api/calcApi';
import { useClient } from '../../context/ClientContext';
import { 
  Users, UserPlus, Search, Phone, Mail, FileText, 
  ChevronRight, Trash2, Calendar, LayoutGrid, List as ListIcon,
  Filter, MoreVertical, ShieldCheck, ArrowUpRight, X, Activity
} from 'lucide-react';

interface ClientManagerProps {
  onOpenClient?: () => void;
}

const ClientManager: React.FC<ClientManagerProps> = ({ onOpenClient }) => {
  const [clients, setClients] = useState<ClientResponse[]>([]);
  const { setSelectedClient } = useClient();
  
  const [searchTerm, setSearchTerm] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [newClient, setNewClient] = useState({ name: '', phone: '', email: '', notes: '' });

  const fetchClients = async () => {
    setIsLoading(true);
    try {
      const response = await calcApi.listClients();
      setClients(response.data);
    } catch (error) {
      console.error("Failed to fetch clients", error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => { fetchClients(); }, []);

  const handleOpenClient = (client: ClientResponse) => {
    setSelectedClient(client);
    if (onOpenClient) onOpenClient();
  };

  const handleCreateClient = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await calcApi.createClient(newClient);
      setIsModalOpen(false);
      setNewClient({ name: '', phone: '', email: '', notes: '' });
      fetchClients();
    } catch (error) {
      console.error("Failed to create client", error);
    }
  };

  const handleDeleteClient = async (id: number) => {
    if (window.confirm('確定要刪除此客戶檔案嗎？所有相關規劃數據也將一併刪除。')) {
      try {
        await calcApi.deleteClient(id);
        fetchClients();
      } catch (error) {
        console.error("Delete failed", error);
      }
    }
  };

  const filteredClients = clients.filter(c => 
    c.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    c.email?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="space-y-8 pb-20">
      
      {/* Header Area */}
      <div className="flex flex-col xl:flex-row xl:items-center justify-between gap-6">
        <div>
          <h1 className="text-3xl font-black text-surface-900 tracking-tight flex items-center gap-3">
            <Users className="text-royal-600" size={32} /> 客戶管理中心
          </h1>
          <p className="text-sm font-bold text-surface-400 uppercase tracking-[0.2em] mt-2">Institutional Client Relationship Management</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex bg-white border border-surface-200 p-1 rounded-xl">
            <button 
              onClick={() => setViewMode('grid')}
              className={`p-2 rounded-lg transition-all ${viewMode === 'grid' ? 'bg-surface-100 text-royal-600' : 'text-surface-400'}`}
            >
              <LayoutGrid size={18} />
            </button>
            <button 
              onClick={() => setViewMode('list')}
              className={`p-2 rounded-lg transition-all ${viewMode === 'list' ? 'bg-surface-100 text-royal-600' : 'text-surface-400'}`}
            >
              <ListIcon size={18} />
            </button>
          </div>
          <button 
            onClick={() => setIsModalOpen(true)}
            className="flex items-center gap-2 px-6 py-3.5 bg-royal-600 text-white rounded-2xl text-[11px] font-black uppercase tracking-widest hover:bg-royal-700 transition-all shadow-xl shadow-royal-600/25"
          >
            <UserPlus size={18} /> 新增客戶檔案
          </button>
        </div>
      </div>

      {/* Stats Quick View */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
         <StatCard label="總客戶數" value={clients.length} icon={<Users size={16} />} color="royal" />
         <StatCard label="本月新增" value={clients.filter(c => new Date(c.created_at).getMonth() === new Date().getMonth()).length} icon={<UserPlus size={16} />} color="success" />
         <StatCard label="已完成規劃" value={clients.filter(c => c.financial_data).length} icon={<ShieldCheck size={16} />} color="royal" />
         <StatCard label="待處理追蹤" value={0} icon={<Activity size={16} />} color="warn" />
      </div>

      {/* Filter & Search Bar */}
      <div className="bg-white border border-surface-200 rounded-3xl p-4 flex flex-col md:flex-row gap-4 items-center shadow-sm">
        <div className="relative flex-1 w-full">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-surface-400" size={18} />
          <input 
            type="text" 
            placeholder="搜尋客戶姓名、Email 或標籤..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-12 pr-4 py-3 bg-surface-50 border-none rounded-2xl text-sm font-bold focus:ring-2 focus:ring-royal-500/20 outline-none"
          />
        </div>
        <button className="flex items-center gap-2 px-6 py-3 text-surface-500 font-black text-xs uppercase tracking-widest hover:bg-surface-50 rounded-2xl transition-all">
          <Filter size={16} /> 進階篩選
        </button>
      </div>

      {/* Client Display */}
      {isLoading ? (
        <div className="flex justify-center py-20">
          <Activity size={40} className="animate-spin text-royal-500" />
        </div>
      ) : viewMode === 'grid' ? (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {filteredClients.map(client => (
            <ClientCard 
              key={client.id} 
              client={client} 
              onDelete={() => handleDeleteClient(client.id)} 
              onOpen={() => handleOpenClient(client)}
            />
          ))}
        </div>
      ) : (
        <div className="bg-white border border-surface-200 rounded-3xl overflow-hidden shadow-card">
           <table className="w-full text-left">
              <thead className="bg-surface-50 border-b border-surface-100">
                 <tr className="text-xs font-black text-surface-400 uppercase tracking-widest">
                    <th className="px-8 py-4">客戶名稱</th>
                    <th className="px-8 py-4">聯絡方式</th>
                    <th className="px-8 py-4">規劃狀態</th>
                    <th className="px-8 py-4">建立日期</th>
                    <th className="px-8 py-4 text-right">操作</th>
                 </tr>
              </thead>
              <tbody className="divide-y divide-surface-50">
                 {filteredClients.map(client => (
                   <tr key={client.id} className="hover:bg-surface-50/50 transition-colors group">
                      <td className="px-8 py-5">
                         <button onClick={() => handleOpenClient(client)} className="flex items-center gap-3 text-left">
                            <div className="w-10 h-10 rounded-xl bg-royal-50 flex items-center justify-center text-royal-600 font-black text-xs">
                               {client.name.substring(0, 2)}
                            </div>
                            <span className="font-black text-surface-900 text-sm">{client.name}</span>
                         </button>
                      </td>
                      <td className="px-8 py-5 text-xs font-bold text-surface-500">
                         <div className="space-y-1">
                            <p className="flex items-center gap-2"><Phone size={12} /> {client.phone || '--'}</p>
                            <p className="flex items-center gap-2"><Mail size={12} /> {client.email || '--'}</p>
                         </div>
                      </td>
                      <td className="px-8 py-5">
                         <div className="flex gap-1.5">
                            {client.financial_data && <Badge label="財務" color="royal" />}
                            {client.retirement_plan && <Badge label="退休" color="success" />}
                            {client.insurance_plan && <Badge label="保險" color="warn" />}
                         </div>
                      </td>
                      <td className="px-8 py-5 text-[11px] font-bold text-surface-400">
                         {new Date(client.created_at).toLocaleDateString()}
                      </td>
                      <td className="px-8 py-5 text-right space-x-2">
                         <button 
                            onClick={() => handleOpenClient(client)}
                            className="p-2 text-surface-300 hover:text-royal-500 transition-colors"
                         >
                            <ArrowUpRight size={16} />
                         </button>
                         <button className="p-2 text-surface-300 hover:text-danger-500 transition-colors" onClick={() => handleDeleteClient(client.id)}>
                            <Trash2 size={16} />
                         </button>
                      </td>
                   </tr>
                 ))}
              </tbody>
           </table>
        </div>
      )}

      {/* New Client Modal */}
      {isModalOpen && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-6 bg-navy-950/60 backdrop-blur-sm">
           <div className="bg-white rounded-[2rem] w-full max-w-lg p-10 shadow-2xl animate-in zoom-in-95 duration-200">
              <div className="flex justify-between items-center mb-8">
                 <h3 className="text-2xl font-black text-surface-900 tracking-tight">建立新客戶檔案</h3>
                 <button onClick={() => setIsModalOpen(false)} className="text-surface-400 hover:text-surface-600"><X size={24} /></button>
              </div>
              <form onSubmit={handleCreateClient} className="space-y-6">
                 <div className="space-y-2">
                    <label className="text-xs font-black text-surface-400 uppercase tracking-widest ml-1">客戶姓名</label>
                    <input 
                       required
                       className="w-full px-6 py-4 bg-surface-50 border border-surface-200 rounded-2xl font-bold text-sm outline-none focus:ring-2 focus:ring-royal-500/20"
                       value={newClient.name}
                       onChange={(e) => setNewClient({...newClient, name: e.target.value})}
                    />
                 </div>
                 <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                       <label className="text-xs font-black text-surface-400 uppercase tracking-widest ml-1">電話</label>
                       <input 
                          className="w-full px-6 py-4 bg-surface-50 border border-surface-200 rounded-2xl font-bold text-sm outline-none focus:ring-2 focus:ring-royal-500/20"
                          value={newClient.phone}
                          onChange={(e) => setNewClient({...newClient, phone: e.target.value})}
                       />
                    </div>
                    <div className="space-y-2">
                       <label className="text-xs font-black text-surface-400 uppercase tracking-widest ml-1">Email</label>
                       <input 
                          type="email"
                          className="w-full px-6 py-4 bg-surface-50 border border-surface-200 rounded-2xl font-bold text-sm outline-none focus:ring-2 focus:ring-royal-500/20"
                          value={newClient.email}
                          onChange={(e) => setNewClient({...newClient, email: e.target.value})}
                       />
                    </div>
                 </div>
                 <div className="space-y-2">
                    <label className="text-xs font-black text-surface-400 uppercase tracking-widest ml-1">備註事項</label>
                    <textarea 
                       className="w-full px-6 py-4 bg-surface-50 border border-surface-200 rounded-2xl font-bold text-sm outline-none focus:ring-2 focus:ring-royal-500/20 h-32"
                       value={newClient.notes}
                       onChange={(e) => setNewClient({...newClient, notes: e.target.value})}
                    />
                 </div>
                 <button className="w-full py-4 bg-royal-600 text-white rounded-2xl font-black uppercase tracking-widest hover:bg-royal-700 transition-all shadow-xl shadow-royal-600/20">
                    確認建立檔案
                 </button>
              </form>
           </div>
        </div>
      )}

    </div>
  );
};

// --- Sub-components ---

const StatCard = ({ label, value, icon, color }: any) => {
   const colors: any = {
      royal: 'text-royal-600 bg-royal-50',
      success: 'text-success-600 bg-success-50',
      warn: 'text-warn-600 bg-warn-50',
   };
   return (
      <div className="bg-white border border-surface-200 p-6 rounded-3xl shadow-card flex items-center gap-4 hover:shadow-card-hover transition-all">
         <div className={`p-3 rounded-2xl ${colors[color]}`}>{icon}</div>
         <div>
            <p className="text-xs font-black text-surface-400 uppercase tracking-widest mb-0.5">{label}</p>
            <p className="text-xl font-black text-surface-900">{value}</p>
         </div>
      </div>
   );
};

const ClientCard = ({ client, onDelete, onOpen }: any) => (
   <div className="bg-white border border-surface-200 rounded-3xl p-8 shadow-card hover:shadow-card-hover transition-all group">
      <div className="flex justify-between items-start mb-6">
         <div className="w-12 h-12 rounded-2xl bg-navy-950 flex items-center justify-center text-white font-black text-sm">
            {client.name.substring(0, 2)}
         </div>
         <div className="flex gap-2">
            <button className="p-2 text-surface-300 hover:text-danger-500 transition-colors" onClick={onDelete}>
               <Trash2 size={16} />
            </button>
            <button className="p-2 text-surface-300 hover:text-surface-600 transition-colors">
               <MoreVertical size={16} />
            </button>
         </div>
      </div>
      <div className="space-y-4">
         <div>
            <h3 className="text-lg font-black text-surface-900 tracking-tight">{client.name}</h3>
            <p className="text-xs font-bold text-surface-400 uppercase tracking-widest mt-1">Client ID: FK-{client.id.toString().padStart(4, '0')}</p>
         </div>
         <div className="space-y-2 text-xs font-bold text-surface-500">
            <p className="flex items-center gap-3"><Phone size={14} className="text-surface-300" /> {client.phone || '--'}</p>
            <p className="flex items-center gap-3"><Mail size={14} className="text-surface-300" /> {client.email || '--'}</p>
         </div>
         <div className="pt-4 border-t border-surface-50 flex items-center justify-between">
            <div className="flex gap-1.5">
               {client.financial_data && <Badge label="財務" color="royal" />}
               {client.retirement_plan && <Badge label="退休" color="success" />}
               {client.insurance_plan && <Badge label="保險" color="warn" />}
            </div>
            <button 
              onClick={onOpen}
              className="text-xs font-black text-royal-600 uppercase tracking-widest flex items-center gap-1 hover:gap-2 transition-all"
            >
               開啟規劃案 <ArrowUpRight size={14} />
            </button>
         </div>
      </div>
   </div>
);

const Badge = ({ label, color }: any) => {
   const colors: any = {
      royal: 'bg-royal-50 text-royal-600 border-royal-100',
      success: 'bg-success-50 text-success-600 border-success-100',
      warn: 'bg-warn-50 text-warn-600 border-warn-100',
   };
   return (
      <span className={`text-[10px] font-black uppercase tracking-widest px-2 py-0.5 rounded-full border ${colors[color]}`}>
         {label}
      </span>
   );
};

export default ClientManager;
