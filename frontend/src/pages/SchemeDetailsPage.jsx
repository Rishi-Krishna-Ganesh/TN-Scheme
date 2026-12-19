import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowLeft,
  Bookmark,
  CheckCircle2,
  ExternalLink,
  FileText,
  History,
  ShieldCheck,
  XCircle,
} from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function SchemeDetailsPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const { lang } = useLanguage();
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .get(`/schemes/${id}`)
      .then((res) => setDetail(res.data))
      .finally(() => setLoading(false));
  }, [id]);

  const toggleSave = async () => {
    if (!user) return;
    const res = await api.post(`/schemes/${id}/save`);
    setDetail({ ...detail, is_saved: res.data.saved });
  };

  if (loading || !detail) {
    return <div className="p-10 text-center text-slate-600 font-semibold">Loading Verified Scheme Details...</div>;
  }

  const { scheme, is_saved, personal_evaluation, smart_document_checklist, verification_history } = detail;

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      <Link to="/schemes" className="inline-flex items-center gap-1.5 text-xs font-bold text-gov-primary hover:underline">
        <ArrowLeft className="w-4 h-4" /> Back to Scheme Directory
      </Link>

      {/* Main Scheme Header Card */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="px-3 py-1 rounded-md bg-gov-navy text-white text-xs font-bold">
              {scheme.scheme_code}
            </span>
            <span className="px-3 py-1 rounded-md bg-gov-light text-gov-navy text-xs font-bold">
              {scheme.level} Government • {scheme.category}
            </span>
            <span className="px-3 py-1 rounded-md bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs font-bold inline-flex items-center gap-1">
              {scheme.verification_status === 'Verified' ? (
                <ShieldCheck className="w-4 h-4 text-emerald-600" />
              ) : (
                <AlertTriangle className="w-4 h-4 text-amber-600" />
              )}
              {scheme.verification_status} • {scheme.application_status}
            </span>
          </div>

          <div className="flex items-center gap-2">
            {user && (
              <button
                type="button"
                onClick={toggleSave}
                className={`px-4 py-2 rounded-xl border text-xs font-bold inline-flex items-center gap-1.5 ${
                  is_saved
                    ? 'bg-gov-navy text-white border-gov-navy'
                    : 'bg-white text-gov-navy border-slate-300 hover:bg-slate-50'
                }`}
              >
                <Bookmark className="w-4 h-4" /> {is_saved ? 'Saved' : 'Save Scheme'}
              </button>
            )}
            <a
              href={scheme.official_url}
              target="_blank"
              rel="noreferrer"
              className="px-5 py-2.5 rounded-xl bg-gov-primary hover:bg-gov-navy text-white text-xs sm:text-sm font-extrabold inline-flex items-center gap-1.5 shadow"
            >
              Official Application Portal <ExternalLink className="w-4 h-4" />
            </a>
          </div>
        </div>

        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-gov-navy">{scheme.name_en}</h1>
          <h2 className="text-lg sm:text-xl font-bold text-gov-blue mt-1">{scheme.name_ta}</h2>
          <p className="text-xs text-slate-500 mt-2">
            <strong>Department:</strong> {scheme.department} | <strong>G.O. / Circular Ref:</strong>{' '}
            {scheme.go_reference || 'Official Portal Notification'} | <strong>Last Verified:</strong>{' '}
            {scheme.last_verified_at ? new Date(scheme.last_verified_at).toLocaleDateString() : 'Verified'}
          </p>
        </div>

        {scheme.conflict_notes && (
          <div className="p-4 rounded-xl bg-amber-50 border border-amber-300 text-amber-950 text-xs flex items-start gap-2">
            <AlertTriangle className="w-5 h-5 text-amber-700 shrink-0" />
            <div>
              <strong>Source Verification Notice:</strong> {scheme.conflict_notes}
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
            <h3 className="font-bold text-gov-navy mb-1">Description (English)</h3>
            <p className="text-slate-700 leading-relaxed text-xs sm:text-sm">{scheme.description_en}</p>
          </div>
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200">
            <h3 className="font-bold text-gov-navy mb-1">திட்ட விவரம் (தமிழ்)</h3>
            <p className="text-slate-700 leading-relaxed text-xs sm:text-sm">{scheme.description_ta}</p>
          </div>
        </div>

        <div className="p-5 rounded-xl bg-emerald-50 border border-emerald-200 space-y-2">
          <h3 className="font-extrabold text-emerald-950 text-base">
            Benefits & Financial Assistance (பயன்கள் மற்றும் மானியம்)
          </h3>
          <p className="text-sm text-emerald-950 font-medium">{scheme.benefits_en}</p>
          <p className="text-sm text-emerald-900">{scheme.benefits_ta}</p>
        </div>

        {/* Personal Statutory Evaluation if Logged In */}
        {personal_evaluation && (
          <div className="p-5 rounded-xl bg-gov-light border border-blue-200 space-y-3">
            <div className="flex items-center justify-between flex-wrap gap-2">
              <h3 className="font-extrabold text-gov-navy text-base">
                Your Personal Statutory Rule Check: {personal_evaluation.eligibility_status}
              </h3>
              <Link to="/profile" className="text-xs font-bold text-gov-primary underline">
                Update Profile →
              </Link>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
              <div>
                <div className="font-bold text-emerald-800 mb-1 flex items-center gap-1">
                  <CheckCircle2 className="w-4 h-4" /> Passed Rules ({personal_evaluation.satisfied_conditions.length})
                </div>
                <ul className="space-y-1">
                  {personal_evaluation.satisfied_conditions.map((c, i) => (
                    <li key={i} className="bg-white p-2 rounded border border-emerald-100">
                      {lang === 'ta' ? c.detail_ta : c.detail_en}
                    </li>
                  ))}
                </ul>
              </div>
              {(personal_evaluation.failed_conditions.length > 0 ||
                personal_evaluation.missing_information.length > 0) && (
                <div>
                  <div className="font-bold text-rose-800 mb-1 flex items-center gap-1">
                    <XCircle className="w-4 h-4" /> Failed / Missing Items
                  </div>
                  <ul className="space-y-1">
                    {personal_evaluation.failed_conditions.map((f, i) => (
                      <li key={`f-${i}`} className="bg-rose-50 p-2 rounded border border-rose-200 text-rose-900">
                        {lang === 'ta' ? f.detail_ta : f.detail_en}
                      </li>
                    ))}
                    {personal_evaluation.missing_information.map((m, i) => (
                      <li key={`m-${i}`} className="bg-amber-50 p-2 rounded border border-amber-200 text-amber-900">
                        {lang === 'ta' ? m.prompt_ta : m.prompt_en}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Application Procedure & Documents */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 pt-2">
          <div>
            <h3 className="font-extrabold text-gov-navy text-base mb-2">
              How to Apply (விண்ணப்பிக்கும் முறை)
            </h3>
            <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 space-y-2 text-xs sm:text-sm text-slate-800">
              <p>{scheme.application_procedure_en}</p>
              <p className="text-slate-600 pt-2 border-t">{scheme.application_procedure_ta}</p>
              <div className="pt-2 text-xs text-slate-500">
                <strong>Traceable Source URL:</strong>{' '}
                <a href={scheme.source_url} target="_blank" rel="noreferrer" className="text-gov-primary underline">
                  {scheme.source_url}
                </a>
              </div>
            </div>
          </div>

          <div>
            <h3 className="font-extrabold text-gov-navy text-base mb-2 flex items-center gap-1.5">
              <FileText className="w-4 h-4 text-gov-primary" /> Smart Document Checklist
            </h3>
            <ul className="space-y-2 text-xs">
              {(smart_document_checklist || []).map((doc, idx) => (
                <li key={idx} className="p-3 rounded-xl bg-slate-50 border border-slate-200">
                  <div className="font-bold text-gov-navy">{doc.document_name_en}</div>
                  <div className="text-slate-600">{doc.document_name_ta}</div>
                  <div className="text-[11px] text-slate-500 mt-1">
                    <strong>Issuing Authority:</strong> {doc.issuing_authority}
                  </div>
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Verification Audit History */}
        <div className="pt-4 border-t border-slate-200">
          <h3 className="font-extrabold text-gov-navy text-sm mb-2 flex items-center gap-1.5">
            <History className="w-4 h-4 text-gov-primary" /> Source Verification Audit History
          </h3>
          <div className="space-y-2 text-xs">
            {(verification_history || []).map((vh) => (
              <div key={vh.id} className="p-2.5 rounded-lg bg-slate-50 border border-slate-200 flex flex-wrap justify-between gap-2">
                <span>
                  <strong>{vh.new_status}</strong> — {vh.verification_notes} ({vh.source_reference})
                </span>
                <span className="text-slate-500">
                  By {vh.verified_by} • {vh.verified_at ? new Date(vh.verified_at).toLocaleDateString() : ''}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
