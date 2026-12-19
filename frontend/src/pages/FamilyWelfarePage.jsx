import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { ExternalLink, FileCheck2, IndianRupee, Plus, Users } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function FamilyWelfarePage() {
  const { lang } = useLanguage();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get('/recommendations/family-intelligence')
      .then((res) => setReport(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="p-12 text-center text-gov-navy font-bold">
        Generating Multi-Member Household Welfare Intelligence Report...
      </div>
    );
  }

  const summary = report?.household_summary || {};
  const segments = report?.segment_breakdown || {};

  return (
    <div className="space-y-8">
      <div className="bg-gradient-to-r from-gov-navy to-gov-primary text-white rounded-2xl p-6 sm:p-8 shadow-md flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <span className="text-xs font-bold uppercase tracking-wider text-blue-200">
            Family Welfare Intelligence Engine • {summary.district} ({summary.residence_type})
          </span>
          <h1 className="text-2xl sm:text-3xl font-extrabold mt-1">
            {lang === 'ta'
              ? 'ஒருங்கிணைந்த குடும்ப நலத்திட்ட நுண்ணறிவு அறிக்கை'
              : 'Consolidated Household Welfare Intelligence Report'}
          </h1>
          <p className="text-xs sm:text-sm text-blue-100 mt-1">
            Evaluates every household member across life-stage welfare categories so no eligible family member misses support.
          </p>
        </div>
        <Link
          to="/profile"
          className="px-4 py-2.5 rounded-xl bg-white text-gov-navy hover:bg-blue-50 font-bold text-xs sm:text-sm inline-flex items-center gap-1.5 shrink-0"
        >
          <Plus className="w-4 h-4" /> Manage Family Members
        </Link>
      </div>

      {/* Household KPIs */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1.5">
            <Users className="w-4 h-4 text-gov-primary" /> Household Members Analyzed
          </div>
          <div className="text-3xl font-extrabold text-gov-navy mt-1">{summary.members_analyzed || 1}</div>
        </div>
        <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm">
          <div className="text-xs font-bold text-slate-500">Unique Qualifying Welfare Schemes</div>
          <div className="text-3xl font-extrabold text-emerald-700 mt-1">{summary.unique_qualifying_schemes || 0}</div>
        </div>
        <div className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm">
          <div className="text-xs font-bold text-slate-500 flex items-center gap-1">
            <IndianRupee className="w-4 h-4 text-gov-navy" /> Consolidated Household Value Pool
          </div>
          <div className="text-3xl font-extrabold text-gov-navy mt-1">
            ₹{(summary.estimated_consolidated_annual_benefit_inr || 0).toLocaleString('en-IN')}
          </div>
        </div>
      </div>

      {/* Segment Matrix (Farmers, Women, Students, Seniors, Disabled, etc.) */}
      {Object.keys(segments).length > 0 && (
        <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-5">
          <h2 className="text-lg font-extrabold text-gov-navy">
            Life-Stage & Beneficiary Group Welfare Breakdown
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {Object.entries(segments).map(([groupName, schemesList]) => (
              <div key={groupName} className="rounded-xl border border-slate-200 p-4 bg-slate-50">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-extrabold text-gov-navy text-sm">{groupName}</span>
                  <span className="text-xs px-2.5 py-0.5 rounded-full bg-gov-light text-gov-navy font-bold">
                    {schemesList.length} Schemes
                  </span>
                </div>
                <ul className="space-y-2 text-xs">
                  {schemesList.slice(0, 4).map((sc) => (
                    <li key={`${groupName}-${sc.scheme_code}`} className="bg-white p-2.5 rounded-lg border border-slate-200">
                      <div className="font-bold text-slate-900">
                        {lang === 'ta' ? sc.name_ta : sc.name_en}
                      </div>
                      <div className="text-slate-600 mt-0.5">
                        For: <strong>{sc.beneficiary_member}</strong> • {sc.eligibility_status} ({sc.match_score}%)
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Individual Household Member Cards */}
      <div className="space-y-5">
        <h2 className="text-xl font-extrabold text-gov-navy">Member-by-Member Welfare Recommendations</h2>
        {(report?.member_wise_recommendations || []).map((member, idx) => (
          <div key={idx} className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b pb-3">
              <div>
                <h3 className="text-lg font-extrabold text-gov-navy">
                  {member.member_name}{' '}
                  <span className="text-sm font-medium text-slate-500">
                    ({member.relationship} • Age {member.age ?? 'N/A'} • {member.gender || 'N/A'})
                  </span>
                </h3>
                <div className="flex flex-wrap gap-1.5 mt-1">
                  {(member.life_stage_groups || []).map((g) => (
                    <span key={g} className="text-[11px] px-2 py-0.5 rounded bg-gov-light text-gov-navy font-bold">
                      {g}
                    </span>
                  ))}
                </div>
              </div>
              <div className="text-right text-xs">
                <div className="font-bold text-emerald-700">
                  {member.eligible_count} Eligible • {member.potentially_eligible_count} Potential
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {(member.top_recommendations || []).map((rec) => (
                <div key={rec.scheme_code} className="p-3.5 rounded-xl border border-slate-200 bg-slate-50/70 flex flex-col justify-between">
                  <div>
                    <div className="flex items-center justify-between gap-2 mb-1">
                      <span className="text-[11px] font-bold px-2 py-0.5 rounded bg-emerald-100 text-emerald-900">
                        {rec.eligibility_status} ({rec.match_score}%)
                      </span>
                      <span className="text-[11px] text-slate-500 font-semibold">{rec.category}</span>
                    </div>
                    <Link to={`/schemes/${rec.scheme_id}`} className="font-bold text-sm text-gov-navy hover:underline block">
                      {lang === 'ta' ? rec.name_ta : rec.name_en}
                    </Link>
                    <p className="text-xs text-slate-600 mt-1 line-clamp-2">{rec.benefits_en}</p>
                  </div>
                  <div className="mt-3 pt-2 border-t border-slate-200/80 flex items-center justify-between text-xs">
                    <Link to={`/schemes/${rec.scheme_id}`} className="font-bold text-gov-primary hover:underline">
                      Details & XAI
                    </Link>
                    <a
                      href={rec.official_url}
                      target="_blank"
                      rel="noreferrer"
                      className="font-bold text-gov-navy inline-flex items-center gap-1"
                    >
                      Official Portal <ExternalLink className="w-3 h-3" />
                    </a>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Unified Household Document Checklist */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6">
        <h2 className="text-lg font-extrabold text-gov-navy mb-3 flex items-center gap-2">
          <FileCheck2 className="w-5 h-5 text-gov-primary" />
          Consolidated Household Master Document Folder ({(report?.household_document_checklist || []).length} Unique Documents)
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 text-xs">
          {(report?.household_document_checklist || []).map((doc, i) => (
            <div key={i} className="p-3 rounded-xl bg-slate-50 border border-slate-200">
              <div className="font-bold text-gov-navy">{doc.canonical_category}</div>
              <div className="text-slate-600 mt-0.5">{doc.document_name_ta}</div>
              <div className="text-[11px] text-slate-500 mt-1">Authority: {doc.issuing_authority}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
