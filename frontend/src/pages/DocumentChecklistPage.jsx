import React, { useEffect, useState } from 'react';
import { CheckSquare, FileCheck2, Printer, Square } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function DocumentChecklistPage() {
  const { lang } = useLanguage();
  const [scope, setScope] = useState('eligible');
  const [data, setData] = useState(null);
  const [checkedMap, setCheckedMap] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .get(`/recommendations/document-checklist?scope=${scope}`)
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, [scope]);

  const toggleCheck = (key) => {
    setCheckedMap((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const docs = data?.consolidated_documents || [];
  const completedCount = docs.filter((d) => checkedMap[d.canonical_category]).length;

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold text-gov-navy flex items-center gap-2">
            <FileCheck2 className="w-6 h-6 text-gov-primary" />
            {lang === 'ta' ? 'ஸ்மார்ட் ஆவண சரிபார்ப்புப் பட்டியல்' : 'Smart Deduplicated Document Checklist'}
          </h1>
          <p className="text-xs text-slate-600 mt-1">
            Displays ONLY certificates actually required by your qualifying or saved schemes, with Tamil Nadu e-Sevai & VAO issuing instructions.
          </p>
        </div>

        <div className="flex items-center gap-2 no-print">
          <button
            type="button"
            onClick={() => setScope('eligible')}
            className={`px-3.5 py-2 rounded-lg text-xs font-bold ${
              scope === 'eligible' ? 'bg-gov-navy text-white' : 'bg-slate-100 text-slate-700'
            }`}
          >
            Top Eligible Schemes
          </button>
          <button
            type="button"
            onClick={() => setScope('saved')}
            className={`px-3.5 py-2 rounded-lg text-xs font-bold ${
              scope === 'saved' ? 'bg-gov-navy text-white' : 'bg-slate-100 text-slate-700'
            }`}
          >
            Saved Schemes
          </button>
          <button
            type="button"
            onClick={() => window.print()}
            className="px-3.5 py-2 rounded-lg border border-slate-300 text-xs font-bold text-gov-navy inline-flex items-center gap-1"
          >
            <Printer className="w-4 h-4" /> Print
          </button>
        </div>
      </div>

      {loading ? (
        <div className="p-10 text-center text-slate-500">Building smart checklist...</div>
      ) : (
        <>
          <div className="bg-gov-light border border-blue-200 rounded-xl p-4 flex items-center justify-between text-sm font-bold text-gov-navy">
            <span>
              Prepared {completedCount} of {docs.length} unique documents across {data?.total_schemes_covered || 0} scheme(s)
            </span>
            <span>{docs.length ? Math.round((completedCount / docs.length) * 100) : 0}% Ready</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {docs.map((doc) => {
              const isDone = !!checkedMap[doc.canonical_category];
              return (
                <div
                  key={doc.canonical_category}
                  onClick={() => toggleCheck(doc.canonical_category)}
                  className={`p-5 rounded-xl border cursor-pointer transition ${
                    isDone
                      ? 'bg-emerald-50 border-emerald-300'
                      : 'bg-white border-slate-200 hover:border-gov-primary'
                  }`}
                >
                  <div className="flex items-start gap-3">
                    {isDone ? (
                      <CheckSquare className="w-5 h-5 text-emerald-700 shrink-0 mt-0.5" />
                    ) : (
                      <Square className="w-5 h-5 text-slate-400 shrink-0 mt-0.5" />
                    )}
                    <div className="space-y-1">
                      <h3 className="font-extrabold text-gov-navy text-sm">{doc.canonical_category}</h3>
                      <p className="text-xs font-semibold text-gov-blue">{doc.document_name_ta}</p>
                      <p className="text-xs text-slate-600">
                        <strong>Issuing Authority:</strong> {doc.issuing_authority}
                      </p>
                      <p className="text-xs text-slate-500">{doc.how_to_obtain}</p>
                      <div className="pt-1 flex flex-wrap gap-1">
                        {doc.needed_for_schemes.map((code) => (
                          <span key={code} className="text-[10px] px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-bold">
                            {code}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
}
