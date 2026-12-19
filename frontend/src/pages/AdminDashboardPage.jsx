import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AlertTriangle, Bell, CheckCircle2, Database, ShieldCheck, Users } from 'lucide-react';
import api from '../services/api';

const PIE_COLORS = ['#059669', '#D97706', '#E11D48', '#1E5AA8', '#64748B'];

export default function AdminDashboardPage() {
  const [analytics, setAnalytics] = useState(null);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadAnalytics = async () => {
    setLoading(true);
    try {
      const [anRes, usrRes] = await Promise.all([
        api.get('/admin/analytics'),
        api.get('/admin/users'),
      ]);
      setAnalytics(anRes.data);
      setUsers(usrRes.data || []);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAnalytics();
  }, []);

  const markRead = async (id) => {
    await api.post(`/admin/notifications/${id}/read`);
    loadAnalytics();
  };

  if (loading || !analytics) {
    return <div className="p-12 text-center text-gov-navy font-bold">Loading Governance Analytics & Telemetry...</div>;
  }

  const { kpis, district_analytics, category_distribution, verification_breakdown, ml_evaluation, notifications } = analytics;
  const rfMetrics = ml_evaluation?.models?.['Random Forest'];
  const dtMetrics = ml_evaluation?.models?.['Decision Tree'];

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="bg-gov-navy text-white rounded-2xl p-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <span className="text-xs uppercase tracking-wider text-emerald-300 font-bold">
            Tamil Nadu Digital Governance Console
          </span>
          <h1 className="text-2xl sm:text-3xl font-extrabold mt-0.5">
            Administrator Analytics, Source Health & AI Telemetry
          </h1>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            to="/admin/verification"
            className="px-4 py-2.5 rounded-xl bg-amber-500 hover:bg-amber-400 text-slate-950 font-extrabold text-xs sm:text-sm"
          >
            Review Pending Diffs ({kpis.pending_staged_reviews})
          </Link>
          <Link
            to="/admin/schemes"
            className="px-4 py-2.5 rounded-xl bg-white text-gov-navy hover:bg-blue-50 font-bold text-xs sm:text-sm"
          >
            Manage 70+ Schemes & Upload G.O.
          </Link>
        </div>
      </div>

      {/* KPI Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1">
            <Database className="w-4 h-4 text-gov-primary" /> Total Schemes
          </div>
          <div className="text-2xl font-extrabold text-gov-navy mt-1">{kpis.total_schemes}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1">
            <ShieldCheck className="w-4 h-4 text-emerald-600" /> Verified Active
          </div>
          <div className="text-2xl font-extrabold text-emerald-700 mt-1">{kpis.verified_schemes}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1">
            <AlertTriangle className="w-4 h-4 text-rose-600" /> Conflicting / Outdated
          </div>
          <div className="text-2xl font-extrabold text-rose-700 mt-1">{kpis.conflicting_or_outdated}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1">
            <Bell className="w-4 h-4 text-amber-600" /> Staged Approvals
          </div>
          <div className="text-2xl font-extrabold text-amber-700 mt-1">{kpis.pending_staged_reviews}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border border-slate-200 shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1">
            <Users className="w-4 h-4 text-gov-navy" /> Citizen Profiles
          </div>
          <div className="text-2xl font-extrabold text-gov-navy mt-1">{kpis.registered_citizens}</div>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
          <h2 className="text-base font-extrabold text-gov-navy mb-3">
            District-Wise Avg Eligible & Potential Welfare Matches
          </h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={district_analytics.slice(0, 10)}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="district" tick={{ fontSize: 11 }} interval={0} angle={-22} textAnchor="end" height={55} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="avg_eligible" name="Avg Eligible Schemes" fill="#0B2545" radius={[4, 4, 0, 0]} />
                <Bar dataKey="avg_potential" name="Avg Potential" fill="#1E5AA8" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
          <h2 className="text-base font-extrabold text-gov-navy mb-3">
            Verification Governance Status Breakdown
          </h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={verification_breakdown}
                  dataKey="count"
                  nameKey="status"
                  cx="50%"
                  cy="50%"
                  outerRadius={95}
                  label={({ status, count }) => `${status}: ${count}`}
                >
                  {verification_breakdown.map((_, idx) => (
                    <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Category Distribution Chart */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
        <h2 className="text-base font-extrabold text-gov-navy mb-3">
          Scheme Coverage Across All 18 Welfare Sectors
        </h2>
        <div className="h-72">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={category_distribution}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="category" tick={{ fontSize: 10 }} interval={0} angle={-28} textAnchor="end" height={80} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" name="Verified Schemes" fill="#133C6C" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* AI/ML Model Evaluation Results Panel */}
      {rfMetrics && dtMetrics && (
        <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
          <h2 className="text-lg font-extrabold text-gov-navy">
            Hybrid AI/ML Model Evaluation Telemetry (Scikit-Learn Rankers)
          </h2>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left border-collapse">
              <thead>
                <tr className="bg-gov-light text-gov-navy font-bold">
                  <th className="p-3 border">Classifier</th>
                  <th className="p-3 border">Accuracy</th>
                  <th className="p-3 border">Precision</th>
                  <th className="p-3 border">Recall</th>
                  <th className="p-3 border">F1-Score</th>
                  <th className="p-3 border">ROC-AUC</th>
                  <th className="p-3 border">5-Fold CV F1</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td className="p-3 border font-bold">Decision Tree Classifier</td>
                  <td className="p-3 border">{(dtMetrics.accuracy * 100).toFixed(2)}%</td>
                  <td className="p-3 border">{(dtMetrics.precision * 100).toFixed(2)}%</td>
                  <td className="p-3 border">{(dtMetrics.recall * 100).toFixed(2)}%</td>
                  <td className="p-3 border">{(dtMetrics.f1 * 100).toFixed(2)}%</td>
                  <td className="p-3 border">{dtMetrics.roc_auc}</td>
                  <td className="p-3 border">{dtMetrics.cv_f1_mean}</td>
                </tr>
                <tr className="bg-emerald-50/50 font-semibold">
                  <td className="p-3 border font-extrabold text-gov-navy">Random Forest Ensemble</td>
                  <td className="p-3 border">{(rfMetrics.accuracy * 100).toFixed(2)}%</td>
                  <td className="p-3 border">{(rfMetrics.precision * 100).toFixed(2)}%</td>
                  <td className="p-3 border">{(rfMetrics.recall * 100).toFixed(2)}%</td>
                  <td className="p-3 border">{(rfMetrics.f1 * 100).toFixed(2)}%</td>
                  <td className="p-3 border text-emerald-800 font-extrabold">{rfMetrics.roc_auc}</td>
                  <td className="p-3 border">{rfMetrics.cv_f1_mean}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Alerts & Registered Users */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
          <h2 className="text-base font-extrabold text-gov-navy">Automated Monitor Notifications</h2>
          {notifications.map((n) => (
            <div
              key={n.id}
              className={`p-3.5 rounded-xl border text-xs flex items-start justify-between gap-3 ${
                n.is_read ? 'bg-slate-50 border-slate-200' : 'bg-amber-50 border-amber-300'
              }`}
            >
              <div>
                <div className="font-bold text-gov-navy">{n.title}</div>
                <p className="text-slate-700 mt-0.5">{n.message}</p>
              </div>
              {!n.is_read && (
                <button
                  type="button"
                  onClick={() => markRead(n.id)}
                  className="px-2.5 py-1 rounded bg-white border text-gov-navy font-bold shrink-0 inline-flex items-center gap-1"
                >
                  <CheckCircle2 className="w-3.5 h-3.5" /> Ack
                </button>
              )}
            </div>
          ))}
        </div>

        <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
          <h2 className="text-base font-extrabold text-gov-navy">Registered Accounts ({users.length})</h2>
          <div className="space-y-2 max-h-72 overflow-y-auto text-xs">
            {users.map((u) => (
              <div key={u.id} className="p-3 rounded-lg bg-slate-50 border border-slate-200 flex items-center justify-between">
                <div>
                  <div className="font-bold text-gov-navy">{u.full_name}</div>
                  <div className="text-slate-500">
                    {u.email} {u.district ? `• ${u.district} (${u.residence_type})` : ''}
                  </div>
                </div>
                <span className="px-2.5 py-0.5 rounded-full bg-gov-light text-gov-navy font-bold uppercase text-[10px]">
                  {u.role}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
