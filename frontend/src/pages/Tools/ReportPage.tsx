import React, { useState, useEffect } from 'react';
import { calcApi, AdvisorReport } from '../../api/calcApi';
import { useClient } from '../../context/ClientContext';
import { FileText, CheckCircle2, AlertTriangle, XCircle, RefreshCw } from 'lucide-react';
import { toast } from 'react-hot-toast';

// 狀態圖示對應
const StatusIcon = ({ status }: { status: string }) => {
  if (status === 'success') return <CheckCircle2 size={16} className="text-emerald-500" />;
  if (status === 'danger')  return <XCircle size={16} className="text-red-500" />;
  return <AlertTriangle size={16} className="text-amber-500" />;
};

// 狀態顏色對應（用於進度條）
const statusColor = (status: string) => {
  if (status === 'success') return 'bg-emerald-500';
  if (status === 'danger')  return 'bg-red-500';
  return 'bg-amber-400';
};

const ReportPage: React.FC = () => {
  const { selectedClient } = useClient();
  const clientId = selectedClient?.id;
  const clientName = selectedClient?.name;
  const [report, setReport] = useState<AdvisorReport | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [faNote, setFaNote] = useState('');
  const [isSaving, setIsSaving] = useState(false);

  // 載入報告
  const fetchReport = async () => {
    if (!clientId) {
      toast.error('請先在客戶管理中心選擇客戶');
      return;
    }
    setIsLoading(true);
    try {
      const res = await calcApi.getAdvisorReport(clientId);
      setReport(res.data);
      // 載入客戶現有備注（如果有）
      const clientRes = await calcApi.getClient(clientId);
      setFaNote(clientRes.data.notes || '');
    } catch (e) {
      toast.error('無法產生報告，請確認客戶已填寫財務基本資料');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (clientId) fetchReport();
  }, [clientId]);

  // 儲存 FA 備注
  const saveNote = async () => {
    if (!clientId) return;
    setIsSaving(true);
    try {
      await calcApi.updateClient(clientId, { notes: faNote });
      toast.success('備注已儲存');
    } catch {
      toast.error('儲存失敗');
    } finally {
      setIsSaving(false);
    }
  };

  // 分數顏色
  const scoreColor = (score: number) => {
    if (score >= 85) return 'text-emerald-500';
    if (score >= 65) return 'text-amber-500';
    return 'text-red-500';
  };

  return (
    <div className="p-6 max-w-3xl mx-auto space-y-6 pb-24">
      {/* 頁面標題 */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <FileText size={22} className="text-royal-500" />
          <div>
            <h1 className="text-lg font-bold text-surface-900">客戶規劃摘要報告</h1>
            <p className="text-xs text-surface-400">七層優先邏輯 · 理專建議總覽</p>
          </div>
        </div>
        <button
          onClick={fetchReport}
          disabled={isLoading}
          className="flex items-center gap-2 px-4 py-2 text-sm bg-royal-600 text-white rounded-lg hover:bg-royal-700 disabled:opacity-50"
        >
          <RefreshCw size={14} className={isLoading ? 'animate-spin' : ''} />
          {isLoading ? '產生中...' : '重新產生'}
        </button>
      </div>

      {/* 無客戶提示 */}
      {!clientId && (
        <div className="p-8 text-center text-surface-400 border border-dashed border-surface-200 rounded-xl">
          請先在「客戶管理中心」選擇一位客戶，再產生規劃報告。
        </div>
      )}

      {/* 報告內容 */}
      {report && (
        <>
          {/* 客戶資訊 + 總分 */}
          <div className="p-5 bg-surface-50 border border-surface-200 rounded-xl flex items-center justify-between">
            <div>
              <p className="text-xs text-surface-400 uppercase tracking-widest">客戶</p>
              <p className="text-xl font-bold text-surface-900">{report.client_name}</p>
              <p className="text-xs text-surface-400 mt-1">報告產生：{new Date(report.generated_at).toLocaleDateString('zh-TW')}</p>
            </div>
            <div className="text-center">
              <p className="text-xs text-surface-400 uppercase tracking-widest mb-1">財務健康分數</p>
              <p className={`text-5xl font-black ${scoreColor(report.overall_health_score)}`}>
                {report.overall_health_score}
              </p>
              <p className="text-xs text-surface-400">/ 100</p>
            </div>
          </div>

          {/* 總結 */}
          <div className="p-4 bg-royal-50 border border-royal-100 rounded-xl">
            <p className="text-sm text-royal-800">{report.summary}</p>
          </div>

          {/* 七層健康狀況 */}
          <div className="border border-surface-200 rounded-xl overflow-hidden bg-white">
            <div className="px-4 py-3 bg-surface-50 border-b border-surface-200">
              <h2 className="text-xs font-bold text-surface-500 uppercase tracking-widest">七大項目健康狀況</h2>
            </div>
            <div className="divide-y divide-surface-100">
              {report.sections.map((section, i) => (
                <div key={i} className="px-4 py-3">
                  {/* 第一行：標題 + 狀態標籤 */}
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <StatusIcon status={section.status} />
                      <p className="text-sm font-semibold text-surface-800">{section.title}</p>
                    </div>
                    <span className={`text-xs px-2 py-0.5 rounded-full font-bold ${
                      section.status === 'success' ? 'bg-emerald-100 text-emerald-700' :
                      section.status === 'danger'  ? 'bg-red-100 text-red-700' :
                      'bg-amber-100 text-amber-700'
                    }`}>
                      {section.status === 'success' ? '良好' : section.status === 'danger' ? '需立即處理' : '待改善'}
                    </span>
                  </div>

                  {/* 第二行：目前 / 應有 / 缺口 三欄 */}
                  <div className="grid grid-cols-3 gap-2 mt-1 mb-2 pl-6">
                    {/* 目前 */}
                    <div className="text-center p-2 bg-surface-50 rounded-lg">
                      <p className="text-[10px] text-surface-400 uppercase tracking-widest mb-0.5">目前</p>
                      <p className="text-sm font-bold text-surface-700">
                        {section.current_value != null
                          ? `${section.current_value.toLocaleString('zh-TW')} ${section.unit ?? '元'}`
                          : '—'}
                      </p>
                    </div>
                    {/* 應有 */}
                    <div className="text-center p-2 bg-surface-50 rounded-lg">
                      <p className="text-[10px] text-surface-400 uppercase tracking-widest mb-0.5">應有</p>
                      <p className="text-sm font-bold text-surface-700">
                        {section.required_value != null
                          ? `${section.required_value.toLocaleString('zh-TW')} ${section.unit ?? '元'}`
                          : '—'}
                      </p>
                    </div>
                    {/* 缺口 */}
                    <div className={`text-center p-2 rounded-lg ${
                      section.gap_value != null && section.gap_value > 0
                        ? 'bg-red-50'
                        : 'bg-emerald-50'
                    }`}>
                      <p className="text-[10px] text-surface-400 uppercase tracking-widest mb-0.5">缺口</p>
                      <p className={`text-sm font-bold ${
                        section.gap_value != null && section.gap_value > 0
                          ? 'text-red-600'
                          : 'text-emerald-600'
                      }`}>
                        {section.gap_value != null
                          ? (section.gap_value > 0
                              ? `${section.gap_value.toLocaleString('zh-TW')} ${section.unit ?? '元'}`
                              : '已達標')
                          : '—'}
                      </p>
                    </div>
                  </div>

                  {/* 第三行：說明文字（content） */}
                  <p className="text-xs text-surface-400 pl-6">{section.content}</p>
                </div>
              ))}
            </div>
          </div>

          {/* 優先行動建議（只顯示 warning/danger） */}
          {report.sections.filter(s => s.status !== 'success').length > 0 && (
            <div className="border border-surface-200 rounded-xl overflow-hidden bg-white">
              <div className="px-4 py-3 bg-surface-50 border-b border-surface-200">
                <h2 className="text-xs font-bold text-surface-500 uppercase tracking-widest">優先行動建議</h2>
              </div>
              <div className="divide-y divide-surface-100">
                {report.sections
                  .filter(s => s.status !== 'success')
                  .map((section, i) => (
                    <div key={i} className="p-4 space-y-2">
                      <div className="flex items-center gap-2">
                        <StatusIcon status={section.status} />
                        <p className="text-sm font-bold text-surface-800">{section.title}</p>
                      </div>
                      <p className="text-xs text-surface-500 pl-6">{section.content}</p>
                      <ul className="pl-6 space-y-1">
                        {section.suggestions.map((s, j) => (
                          <li key={j} className="text-xs text-surface-600 flex gap-2">
                            <span className="text-royal-400 shrink-0">›</span>
                            <span>{s}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
              </div>
            </div>
          )}

          {/* FA 補充意見 */}
          <div className="border border-surface-200 rounded-xl overflow-hidden bg-white">
            <div className="px-4 py-3 bg-surface-50 border-b border-surface-200 flex items-center justify-between">
              <h2 className="text-xs font-bold text-surface-500 uppercase tracking-widest">理專補充意見</h2>
              <button
                onClick={saveNote}
                disabled={isSaving}
                className="text-xs px-3 py-1 bg-royal-600 text-white rounded-md hover:bg-royal-700 disabled:opacity-50"
              >
                {isSaving ? '儲存中...' : '儲存備注'}
              </button>
            </div>
            <div className="p-4">
              <textarea
                value={faNote}
                onChange={e => setFaNote(e.target.value)}
                placeholder="在此輸入您的個人觀察與補充建議（自動儲存至客戶備注欄位）..."
                className="w-full h-32 text-sm text-surface-700 bg-white border border-surface-200 rounded-lg p-3 resize-none focus:outline-none focus:border-royal-400"
              />
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default ReportPage;
