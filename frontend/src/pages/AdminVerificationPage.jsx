import React, { useEffect, useState } from 'react';
import { CheckCircle2, ExternalLink, RefreshCw, ShieldAlert, XCircle } from 'lucide-react';
import api from '../services/api';

export default function AdminVerificationPage() {
  const [sources, setSources] = useState([]);
  const [staged, setStaged] = useState([]);
  const [monitorReport, setMonitorReport] = useState(null);
  const [runningMonitor, setRunningMonitor] = useState(false);
  const [notesMap, setNotesMap] = useState({});

  const loadAll = async () => {
    const [srcRes, stgRes] = await Promise.all([
      api.get('/admin/sources'),
      api.get('/admin/staged-updates'),
    ]);
    setSources(srcRes.data || []);
    setStaged(stgRes.data || []);
  };

  useEffect(() => {
    loadAll();
  }, []);

  const triggerMonitor = async () => {
    setRunningMonitor(true);
    try {
      const res = await api.post('/admin/sources/run-monitor?live_probe=true');
      setMonitorReport(res.data);
      await loadAll();
    } finally {
      setRunningMonitor(false);
    }
  };

  const handleDecision = async (stagedId, decision) => {
    await api.post(`/admin/staged-updates/${stagedId}/review`, {
      decision,
      reviewer_notes: notesMap[stagedId] || `Reviewed (${decision}) via Governance Verification Queue`,
    });
    await loadAll();
  };

  return (
    <div className="space-y-8">
      {/* Source Monitoring Panel */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-xl font-extrabold text-gov-navy">
              Official Government Source Monitor & Human-in-the-Loop Verification
            </h1>
            <p className="text-xs text-slate-600 mt-0.5">
              Polls permitted Tamil Nadu & Central portals respecting robots.txt (never bypassing CAPTCHAs) and blocks material eligibility updates until human approval.
            </p>
          </div>
          <button
            type="button"
            onClick={triggerMonitor}
            disabled={runningMonitor}
            className="px-4 py-2.5 rounded-xl bg-gov-navy hover:bg-gov-blue text-white font-bold text-xs inline-flex items-center gap-2"
          >
            <RefreshCw className={`w-4 h-4 ${runningMonitor ? 'animate-spin' : ''}`} />
            {runningMonitor ? 'Checking 8 Official Portals...' : 'Run Permitted Source Monitor Now'}
          </button>
        </div>

        {monitorReport && (
          <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-xs text-emerald-950">
            <strong>Monitor Cycle Completed ({new Date(monitorReport.cycle_completed_at).toLocaleTimeString()}):</strong>{' '}
            Checked {monitorReport.sources_checked} portals • Audited {monitorReport.freshness_audit?.audited_schemes} schemes.
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
          {sources.map((src) => (
            <div key={src.id} className="p-4 rounded-xl bg-slate-50 border border-slate-200 flex items-start justify-between gap-2">
              <div>
                <div className="font-bold text-gov-navy">{src.name}</div>
                <div className="text-slate-500 text-[11px]">{src.department}</div>
                <div className="text-slate-600 mt-1">Method: {src.ingestion_method}</div>
                <a
                  href={src.base_url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-gov-primary underline inline-flex items-center gap-1 mt-1"
                >
                  {src.base_url} <ExternalLink className="w-3 h-3" />
                </a>
              </div>
              <span className="px-2.5 py-1 rounded-full bg-emerald-100 text-emerald-900 font-bold shrink-0">
                {src.health_status}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Human-in-the-Loop Diff Approval Queue */}
      <div className="space-y-4">
        <h2 className="text-xl font-extrabold text-gov-navy">
          Staged Scheme Updates & Conflict Resolution Queue ({staged.length})
        </h2>

        {staged.map((item) => (
          <div key={item.id} className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-2">
                <span className="px-3 py-1 rounded-full bg-gov-light text-gov-navy text-xs font-extrabold">
                  {item.change_type}
                </span>
                {item.has_material_eligibility_change && (
                  <span className="px-3 py-1 rounded-full bg-amber-100 text-amber-900 text-xs font-bold inline-flex items-center gap-1">
                    <ShieldAlert className="w-3.5 h-3.5" /> Material Rule Change — Auto-Publish Blocked
                  </span>
                )}
                <span
                  className={`px-3 py-1 rounded-full text-xs font-bold ${
                    item.review_status === 'Pending'
                      ? 'bg-blue-100 text-blue-900'
                      : item.review_status === 'Approved'
                      ? 'bg-emerald-100 text-emerald-900'
                      : 'bg-rose-100 text-rose-900'
                  }`}
                >
                  Status: {item.review_status}
                </span>
              </div>
              <span className="text-xs text-slate-500">
                Source: {item.source_document_url}
              </span>
            </div>

            <div>
              <h3 className="font-extrabold text-gov-navy text-base">
                {item.current_scheme
                  ? `${item.current_scheme.scheme_code} — ${item.current_scheme.name_en}`
                  : item.proposed_data?.name_en || 'New Proposed Scheme'}
              </h3>
              {item.raw_excerpt && (
                <p className="text-xs text-slate-600 mt-1 italic">Excerpt: "{item.raw_excerpt}"</p>
              )}
            </div>

            {/* Side-by-Side Diff Table */}
            <div className="overflow-x-auto">
              <table className="w-full text-xs border-collapse">
                <thead>
                  <tr className="bg-slate-100 text-slate-800 font-bold">
                    <th className="p-2.5 border text-left">Modified Field</th>
                    <th className="p-2.5 border text-left">Current Active Verified Value</th>
                    <th className="p-2.5 border text-left">Proposed / Extracted Value</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(item.diff_summary || {}).map(([field, vals]) => (
                    <tr key={field}>
                      <td className="p-2.5 border font-mono font-bold text-gov-navy">{field}</td>
                      <td className="p-2.5 border bg-rose-50/50 text-slate-700">
                        {typeof vals.old === 'object' ? JSON.stringify(vals.old) : String(vals.old ?? '—')}
                      </td>
                      <td className="p-2.5 border bg-emerald-50/60 text-slate-900 font-semibold">
                        {typeof vals.new === 'object' ? JSON.stringify(vals.new) : String(vals.new ?? '—')}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {item.review_status === 'Pending' ? (
              <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 pt-2">
                <input
                  type="text"
                  placeholder="Optional verifier approval/rejection notes (e.g., Verified against G.O. PDF)..."
                  value={notesMap[item.id] || ''}
                  onChange={(e) => setNotesMap({ ...notesMap, [item.id]: e.target.value })}
                  className="flex-1 rounded-lg border border-slate-300 px-3 py-2 text-xs"
                />
                <div className="flex gap-2">
                  <button
                    type="button"
                    onClick={() => handleDecision(item.id, 'approve')}
                    className="px-4 py-2 rounded-xl bg-emerald-700 hover:bg-emerald-600 text-white font-bold text-xs inline-flex items-center gap-1"
                  >
                    <CheckCircle2 className="w-4 h-4" /> Approve & Publish Version
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDecision(item.id, 'reject')}
                    className="px-4 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-bold text-xs inline-flex items-center gap-1"
                  >
                    <XCircle className="w-4 h-4" /> Reject
                  </button>
                </div>
              </div>
            ) : (
              <div className="text-xs text-slate-600">
                <strong>Reviewer Decision Note:</strong> {item.reviewer_notes}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
