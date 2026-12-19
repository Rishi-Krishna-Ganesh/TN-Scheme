import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  Bookmark,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  ExternalLink,
  FileText,
  HelpCircle,
  ShieldCheck,
  XCircle,
} from 'lucide-react';
import { useLanguage } from '../context/LanguageContext';

const STATUS_STYLES = {
  Eligible: 'bg-emerald-100 text-emerald-900 border-emerald-300',
  'Potentially Eligible': 'bg-blue-100 text-blue-900 border-blue-300',
  'Requires Additional Information': 'bg-amber-100 text-amber-900 border-amber-300',
  Ineligible: 'bg-rose-100 text-rose-900 border-rose-300',
};

const VERIFICATION_STYLES = {
  Verified: 'bg-emerald-50 text-emerald-800 border-emerald-200',
  'Conflicting Information': 'bg-rose-50 text-rose-800 border-rose-300',
  Outdated: 'bg-amber-50 text-amber-800 border-amber-300',
  'Pending Verification': 'bg-slate-100 text-slate-800 border-slate-300',
};

export default function SchemeRecommendationCard({ item, onToggleSave }) {
  const { lang, t } = useLanguage();
  const [expanded, setExpanded] = useState(false);
  const { scheme, eligibility_status, match_score, xai, smart_checklist, is_saved } = item;

  const title = lang === 'ta' ? scheme.name_ta : scheme.name_en;
  const secondaryTitle = lang === 'ta' ? scheme.name_en : scheme.name_ta;
  const benefits = lang === 'ta' ? scheme.benefits_ta : scheme.benefits_en;
  const whyText = lang === 'ta' ? xai.why_recommended_ta : xai.why_recommended_en;
  const verWarning = lang === 'ta' ? xai.verification_warning_ta : xai.verification_warning_en;

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm hover:shadow-md transition p-5">
      {/* Header Badges */}
      <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
        <div className="flex flex-wrap items-center gap-2">
          <span
            className={`px-3 py-1 rounded-full text-xs font-bold border ${
              STATUS_STYLES[eligibility_status] || 'bg-slate-100 text-slate-800'
            }`}
          >
            {eligibility_status}
          </span>
          <span className="px-2.5 py-1 rounded-md text-xs font-semibold bg-gov-light text-gov-navy">
            {scheme.level} Govt • {scheme.category}
          </span>
          <span
            className={`px-2.5 py-1 rounded-md text-xs font-medium border inline-flex items-center gap-1 ${
              VERIFICATION_STYLES[scheme.verification_status] || 'bg-slate-50 text-slate-700'
            }`}
          >
            {scheme.verification_status === 'Verified' ? (
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
            ) : (
              <AlertTriangle className="w-3.5 h-3.5 text-amber-600" />
            )}
            {scheme.verification_status}
          </span>
        </div>

        <div className="flex items-center gap-2">
          {eligibility_status !== 'Ineligible' && (
            <div className="text-right">
              <span className="text-xs text-slate-500 block">Hybrid Match</span>
              <span className="text-sm font-extrabold text-gov-navy">{match_score}%</span>
            </div>
          )}
          {onToggleSave && (
            <button
              type="button"
              onClick={() => onToggleSave(scheme.id)}
              className={`p-2 rounded-lg border transition ${
                is_saved
                  ? 'bg-gov-navy text-white border-gov-navy'
                  : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
              }`}
              title={is_saved ? 'Saved' : 'Save Scheme'}
            >
              <Bookmark className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>

      {/* Title & Subtitle */}
      <h3 className="text-lg font-bold text-gov-navy leading-snug">{title}</h3>
      <p className="text-xs text-slate-500 mt-0.5">{secondaryTitle}</p>
      <p className="text-xs text-slate-600 mt-1 font-medium">
        {scheme.department} {scheme.go_reference ? `• ${scheme.go_reference}` : ''}
      </p>

      {/* Verification Warning if Conflicting / Outdated */}
      {verWarning && (
        <div className="mt-3 p-3 rounded-lg bg-amber-50 border border-amber-300 text-amber-900 text-xs flex items-start gap-2">
          <AlertTriangle className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
          <span>{verWarning}</span>
        </div>
      )}

      {/* Explainable AI Summary Box */}
      <div className="mt-3 p-3.5 rounded-lg bg-slate-50 border border-slate-200">
        <div className="text-xs font-bold uppercase tracking-wider text-gov-blue mb-1">
          Explainable AI Justification
        </div>
        <p className="text-sm text-slate-800 leading-relaxed">{whyText}</p>
      </div>

      {/* Benefits Highlight */}
      <div className="mt-3 text-sm text-slate-800">
        <span className="font-bold text-emerald-800">
          {lang === 'ta' ? 'பயன்கள்: ' : 'Benefits: '}
        </span>
        {benefits}
      </div>

      {/* Expandable XAI Rule Proof & Smart Document Checklist */}
      <div className="mt-4 pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={() => setExpanded(!expanded)}
          className="text-xs sm:text-sm font-semibold text-gov-primary hover:text-gov-navy inline-flex items-center gap-1"
        >
          {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          {expanded
            ? 'Hide XAI Rule Proofs & Documents'
            : `Inspect XAI Proofs (${xai.satisfied_conditions.length} Passed${
                xai.missing_information.length ? `, ${xai.missing_information.length} Missing` : ''
              }${xai.failed_conditions.length ? `, ${xai.failed_conditions.length} Failed` : ''})`}
        </button>

        <div className="flex flex-wrap items-center gap-2">
          <Link
            to={`/schemes/${scheme.id}`}
            className="px-3.5 py-2 rounded-lg bg-gov-light text-gov-navy hover:bg-blue-100 text-xs sm:text-sm font-bold"
          >
            {t('viewDetails')}
          </Link>
          <a
            href={scheme.official_url}
            target="_blank"
            rel="noreferrer"
            className="px-3.5 py-2 rounded-lg bg-gov-navy text-white hover:bg-gov-blue text-xs sm:text-sm font-bold inline-flex items-center gap-1.5"
          >
            {t('officialApply')} <ExternalLink className="w-3.5 h-3.5" />
          </a>
        </div>
      </div>

      {expanded && (
        <div className="mt-4 pt-4 border-t border-slate-200 grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          <div className="space-y-3">
            {xai.satisfied_conditions.length > 0 && (
              <div>
                <h4 className="font-bold text-emerald-800 mb-1.5 flex items-center gap-1">
                  <CheckCircle2 className="w-4 h-4" /> {t('satisfiedRules')}
                </h4>
                <ul className="space-y-1 text-slate-700">
                  {xai.satisfied_conditions.map((c, i) => (
                    <li key={i} className="bg-emerald-50/70 px-2.5 py-1.5 rounded border border-emerald-100">
                      {lang === 'ta' ? c.detail_ta : c.detail_en}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {xai.missing_information.length > 0 && (
              <div>
                <h4 className="font-bold text-amber-800 mb-1.5 flex items-center gap-1">
                  <HelpCircle className="w-4 h-4" /> {t('missingInfo')}
                </h4>
                <ul className="space-y-1 text-amber-900">
                  {xai.missing_information.map((m, i) => (
                    <li key={i} className="bg-amber-50 px-2.5 py-1.5 rounded border border-amber-200">
                      {lang === 'ta' ? m.prompt_ta : m.prompt_en}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {xai.failed_conditions.length > 0 && (
              <div>
                <h4 className="font-bold text-rose-800 mb-1.5 flex items-center gap-1">
                  <XCircle className="w-4 h-4" /> {t('failedRules')}
                </h4>
                <ul className="space-y-1 text-rose-900">
                  {xai.failed_conditions.map((f, i) => (
                    <li key={i} className="bg-rose-50 px-2.5 py-1.5 rounded border border-rose-200">
                      {lang === 'ta' ? f.detail_ta : f.detail_en}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          <div>
            <h4 className="font-bold text-gov-navy mb-1.5 flex items-center gap-1">
              <FileText className="w-4 h-4" /> Tailored Required Documents ({smart_checklist?.length || 0})
            </h4>
            <ul className="space-y-1.5">
              {(smart_checklist || []).map((doc, idx) => (
                <li key={idx} className="p-2 rounded bg-slate-50 border border-slate-200">
                  <div className="font-semibold text-slate-800">
                    {lang === 'ta' ? doc.document_name_ta : doc.document_name_en}
                  </div>
                  <div className="text-[11px] text-slate-500">Authority: {doc.issuing_authority}</div>
                </li>
              ))}
            </ul>
            <div className="mt-3 p-2.5 rounded bg-blue-50/70 border border-blue-100 text-[11px] text-slate-600">
              <strong>XAI Model Telemetry:</strong> Statutory Rule Match:{' '}
              {xai.score_breakdown.mandatory_rule_compliance_pct}% • TF-IDF Similarity:{' '}
              {xai.score_breakdown.tfidf_content_similarity_pct}% • RF/DT Priority:{' '}
              {xai.score_breakdown.ml_priority_probability_pct}%
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
