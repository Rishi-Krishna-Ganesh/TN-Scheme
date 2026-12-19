import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  CheckCircle2,
  FileCheck2,
  HelpCircle,
  IndianRupee,
  SlidersHorizontal,
  Sparkles,
  Users,
} from 'lucide-react';
import api from '../services/api';
import SchemeRecommendationCard from '../components/SchemeRecommendationCard';
import { useLanguage } from '../context/LanguageContext';

export default function DashboardPage() {
  const { lang } = useLanguage();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [statusTab, setStatusTab] = useState('ALL_QUALIFYING');
  const [levelFilter, setLevelFilter] = useState('');
  const [showIneligible, setShowIneligible] = useState(false);

  const fetchRecs = async (includeInelig = showIneligible) => {
    setLoading(true);
    try {
      const res = await api.get(`/recommendations/me?include_ineligible=${includeInelig}`);
      setData(res.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRecs(showIneligible);
  }, [showIneligible]);

  const handleToggleSave = async (schemeId) => {
    await api.post(`/schemes/${schemeId}/save`);
    setData((prev) => ({
      ...prev,
      recommendations: prev.recommendations.map((r) =>
        r.scheme.id === schemeId ? { ...r, is_saved: !r.is_saved } : r
      ),
    }));
  };

  if (loading && !data) {
    return (
      <div className="p-12 text-center text-gov-navy font-bold">
        Running Mandatory Statutory Rule Engine + TF-IDF & Random Forest Hybrid Ranker...
      </div>
    );
  }

  const recs = (data?.recommendations || []).filter((r) => {
    if (levelFilter && r.scheme.level !== levelFilter) return false;
    if (statusTab === 'ALL_QUALIFYING') return r.eligibility_status !== 'Ineligible';
    return r.eligibility_status === statusTab;
  });

  return (
    <div className="space-y-6">
      {/* Top Citizen Summary Banner */}
      <div className="bg-gov-navy text-white rounded-2xl p-6 shadow-md flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="text-xs uppercase tracking-wider text-blue-200 font-semibold">
            {data?.district} District • {data?.residence_type} Residence
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold mt-1">
            {lang === 'ta' ? 'உங்களுக்கான AI அரசு நலத்திட்டப் பரிந்துரைகள்' : 'Your Personalized Hybrid AI Scheme Recommendations'}
          </h1>
          <p className="text-xs sm:text-sm text-blue-100 mt-1">
            Ranked strictly within statutory eligibility boundaries with full Explainable AI condition proofs.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            to="/family"
            className="px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs sm:text-sm font-bold inline-flex items-center gap-1.5"
          >
            <Users className="w-4 h-4" /> Family Welfare Report
          </Link>
          <Link
            to="/checklist"
            className="px-4 py-2.5 rounded-xl bg-white text-gov-navy hover:bg-blue-50 text-xs sm:text-sm font-bold inline-flex items-center gap-1.5"
          >
            <FileCheck2 className="w-4 h-4" /> Smart Document Checklist
          </Link>
          <Link
            to="/profile"
            className="px-4 py-2.5 rounded-xl bg-gov-blue border border-blue-400/30 hover:bg-gov-primary text-white text-xs sm:text-sm font-semibold inline-flex items-center gap-1.5"
          >
            <SlidersHorizontal className="w-4 h-4" /> Edit Profile
          </Link>
        </div>
      </div>

      {/* KPI Summary Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white rounded-xl p-4 border-l-4 border-emerald-600 shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1">
            <CheckCircle2 className="w-4 h-4 text-emerald-600" /> Eligible Schemes
          </div>
          <div className="text-2xl font-extrabold text-gov-navy mt-1">{data?.summary?.eligible || 0}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border-l-4 border-blue-600 shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1">
            <Sparkles className="w-4 h-4 text-blue-600" /> Potentially Eligible
          </div>
          <div className="text-2xl font-extrabold text-gov-navy mt-1">
            {data?.summary?.potentially_eligible || 0}
          </div>
        </div>
        <div className="bg-white rounded-xl p-4 border-l-4 border-amber-500 shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1">
            <HelpCircle className="w-4 h-4 text-amber-600" /> Needs Additional Info
          </div>
          <div className="text-2xl font-extrabold text-gov-navy mt-1">{data?.summary?.requires_info || 0}</div>
        </div>
        <div className="bg-white rounded-xl p-4 border-l-4 border-gov-navy shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1">
            <IndianRupee className="w-4 h-4 text-gov-navy" /> Max Eligible Value Pool
          </div>
          <div className="text-2xl font-extrabold text-gov-navy mt-1">
            ₹{(data?.summary?.total_potential_annual_benefit_inr || 0).toLocaleString('en-IN')}
          </div>
        </div>
      </div>

      {/* Filter Bar */}
      <div className="bg-white rounded-xl p-4 border border-slate-200 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap gap-2">
          {[
            { id: 'ALL_QUALIFYING', label: 'All Recommended' },
            { id: 'Eligible', label: `Eligible (${data?.summary?.eligible || 0})` },
            { id: 'Potentially Eligible', label: `Potentially Eligible (${data?.summary?.potentially_eligible || 0})` },
            { id: 'Requires Additional Information', label: `Missing Info (${data?.summary?.requires_info || 0})` },
            ...(showIneligible ? [{ id: 'Ineligible', label: `Ineligible (${data?.summary?.ineligible || 0})` }] : []),
          ].map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setStatusTab(tab.id)}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-bold transition ${
                statusTab === tab.id
                  ? 'bg-gov-navy text-white'
                  : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="flex flex-wrap items-center gap-3 text-xs">
          <select
            value={levelFilter}
            onChange={(e) => setLevelFilter(e.target.value)}
            className="rounded-lg border border-slate-300 px-3 py-1.5 font-semibold"
          >
            <option value="">All Levels (State & Central)</option>
            <option value="State">Tamil Nadu State Govt</option>
            <option value="Central">Central Govt</option>
            <option value="Joint">Joint State–Central</option>
          </select>

          <label className="flex items-center gap-1.5 font-semibold text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={showIneligible}
              onChange={(e) => {
                setShowIneligible(e.target.checked);
                if (e.target.checked) setStatusTab('Ineligible');
                else if (statusTab === 'Ineligible') setStatusTab('ALL_QUALIFYING');
              }}
            />
            Inspect Ineligible Rules
          </label>
        </div>
      </div>

      {/* Recommendations List */}
      <div className="space-y-4">
        {recs.length === 0 ? (
          <div className="bg-white rounded-xl p-10 text-center border border-slate-200 text-slate-600">
            No schemes match the selected status tab. Update your profile or switch tabs above.
          </div>
        ) : (
          recs.map((item) => (
            <SchemeRecommendationCard
              key={item.scheme.id}
              item={item}
              onToggleSave={handleToggleSave}
            />
          ))
        )}
      </div>
    </div>
  );
}
