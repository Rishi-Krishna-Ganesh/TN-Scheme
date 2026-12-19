import React, { useEffect, useState } from 'react';
import { Edit3, FileUp, History, Plus, Save } from 'lucide-react';
import api from '../services/api';

const EMPTY_SCHEME = {
  scheme_code: 'TN-NEW-071',
  name_en: '',
  name_ta: '',
  description_en: '',
  description_ta: '',
  department: 'Rural Development and Panchayat Raj Department, Govt. of Tamil Nadu',
  category: 'Rural Development',
  level: 'State',
  target_beneficiaries: '',
  eligibility_rules: { min_age: 18, allowed_residence: ['Rural'], max_annual_income: 200000 },
  benefits_en: '',
  benefits_ta: '',
  subsidy_amount_inr: 25000,
  required_documents: ['Identity Proof', 'Smart Ration Card', 'Income Certificate', 'Bank Passbook'],
  application_procedure_en: 'Apply via e-Sevai or Block Development Office.',
  application_procedure_ta: 'இ-சேவை மையம் அல்லது வட்டார வளர்ச்சி அலுவலகத்தில் விண்ணப்பிக்கவும்.',
  official_url: 'https://www.tn.gov.in/schemes.php',
  source_url: 'https://www.tn.gov.in/schemes.php',
  go_reference: 'G.O. (Ms) No. 101',
  source_published_date: '2025-01-15',
  application_status: 'Open',
  verification_status: 'Verified',
  conflict_notes: '',
  tags: ['rural'],
};

export default function AdminSchemesPage() {
  const [schemes, setSchemes] = useState([]);
  const [editing, setEditing] = useState(null);
  const [rulesJsonText, setRulesJsonText] = useState('');
  const [versions, setVersions] = useState([]);
  const [uploadResult, setUploadResult] = useState(null);
  const [statusMsg, setStatusMsg] = useState('');

  const loadSchemes = () => {
    api.get('/admin/schemes').then((res) => setSchemes(res.data || []));
  };

  useEffect(() => {
    loadSchemes();
  }, []);

  const startEdit = async (scheme) => {
    setEditing(scheme);
    setRulesJsonText(JSON.stringify(scheme.eligibility_rules || {}, null, 2));
    if (scheme.id) {
      const vRes = await api.get(`/admin/schemes/${scheme.id}/versions`);
      setVersions(vRes.data || []);
    } else {
      setVersions([]);
    }
  };

  const handleSaveScheme = async (e) => {
    e.preventDefault();
    setStatusMsg('');
    try {
      const parsedRules = JSON.parse(rulesJsonText);
      const payload = { ...editing, eligibility_rules: parsedRules };
      if (editing.id) {
        await api.put(`/admin/schemes/${editing.id}`, payload);
        setStatusMsg(`Updated & versioned ${editing.scheme_code} successfully.`);
      } else {
        await api.post('/admin/schemes', payload);
        setStatusMsg(`Created verified scheme ${editing.scheme_code} successfully.`);
      }
      setEditing(null);
      loadSchemes();
    } catch (err) {
      setStatusMsg(err.response?.data?.detail || 'Invalid JSON in eligibility_rules or save error.');
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await api.post('/admin/upload-document', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setUploadResult(res.data);
    } catch (err) {
      setUploadResult({ error: err.response?.data?.detail || 'Upload failed.' });
    }
  };

  return (
    <div className="space-y-6">
      {/* Dataset & G.O. PDF / OCR Uploader */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-xl font-extrabold text-gov-navy">
              Scheme Repository, Eligibility Rule Editor & G.O. Ingestion
            </h1>
            <p className="text-xs text-slate-600">
              Upload structured CSV/JSON scheme datasets (staged safely for approval), official PDF Government Orders, or scanned Gazette images (OCR).
            </p>
          </div>
          <div className="flex items-center gap-2">
            <label className="px-4 py-2.5 rounded-xl bg-gov-light text-gov-navy hover:bg-blue-100 font-bold text-xs cursor-pointer inline-flex items-center gap-1.5">
              <FileUp className="w-4 h-4" /> Upload JSON / CSV / PDF / Image (OCR)
              <input type="file" accept=".json,.csv,.pdf,.png,.jpg,.jpeg" onChange={handleFileUpload} className="hidden" />
            </label>
            <button
              type="button"
              onClick={() => startEdit({ ...EMPTY_SCHEME })}
              className="px-4 py-2.5 rounded-xl bg-gov-navy hover:bg-gov-blue text-white font-bold text-xs inline-flex items-center gap-1.5"
            >
              <Plus className="w-4 h-4" /> Add New Scheme
            </button>
          </div>
        </div>

        {uploadResult && (
          <div className="p-4 rounded-xl bg-slate-50 border border-slate-200 text-xs space-y-1">
            <div className="font-bold text-gov-navy">Ingestion Result ({uploadResult.mode || 'Status'}):</div>
            <pre className="whitespace-pre-wrap text-[11px] text-slate-700 overflow-x-auto">
              {JSON.stringify(uploadResult, null, 2)}
            </pre>
          </div>
        )}

        {statusMsg && (
          <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-900 text-xs font-bold">
            {statusMsg}
          </div>
        )}
      </div>

      {/* Modal / Inline Editor */}
      {editing && (
        <form onSubmit={handleSaveScheme} className="bg-white rounded-2xl border-2 border-gov-primary p-6 shadow-md space-y-4">
          <div className="flex items-center justify-between border-b pb-2">
            <h2 className="text-lg font-extrabold text-gov-navy">
              {editing.id ? `Edit Scheme ${editing.scheme_code} (v${editing.version_number})` : 'Create New Verified Scheme'}
            </h2>
            <button type="button" onClick={() => setEditing(null)} className="text-xs font-bold text-slate-500">
              Close Editor
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
            <div>
              <label className="font-bold block mb-1">Scheme Code</label>
              <input
                required
                value={editing.scheme_code}
                onChange={(e) => setEditing({ ...editing, scheme_code: e.target.value })}
                className="w-full rounded border px-3 py-2"
              />
            </div>
            <div>
              <label className="font-bold block mb-1">Category</label>
              <input
                required
                value={editing.category}
                onChange={(e) => setEditing({ ...editing, category: e.target.value })}
                className="w-full rounded border px-3 py-2"
              />
            </div>
            <div>
              <label className="font-bold block mb-1">Verification Status</label>
              <select
                value={editing.verification_status}
                onChange={(e) => setEditing({ ...editing, verification_status: e.target.value })}
                className="w-full rounded border px-3 py-2"
              >
                <option value="Verified">Verified</option>
                <option value="Pending Verification">Pending Verification</option>
                <option value="Conflicting Information">Conflicting Information</option>
                <option value="Outdated">Outdated</option>
                <option value="Application Closed">Application Closed</option>
                <option value="Archived">Archived</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
            <div>
              <label className="font-bold block mb-1">Scheme Name (English)</label>
              <input
                required
                value={editing.name_en}
                onChange={(e) => setEditing({ ...editing, name_en: e.target.value })}
                className="w-full rounded border px-3 py-2"
              />
            </div>
            <div>
              <label className="font-bold block mb-1">Scheme Name (Tamil Unicode)</label>
              <input
                required
                value={editing.name_ta}
                onChange={(e) => setEditing({ ...editing, name_ta: e.target.value })}
                className="w-full rounded border px-3 py-2"
              />
            </div>
            <div>
              <label className="font-bold block mb-1">Benefits (English)</label>
              <textarea
                rows={2}
                required
                value={editing.benefits_en}
                onChange={(e) => setEditing({ ...editing, benefits_en: e.target.value })}
                className="w-full rounded border px-3 py-2"
              />
            </div>
            <div>
              <label className="font-bold block mb-1">Benefits (Tamil)</label>
              <textarea
                rows={2}
                required
                value={editing.benefits_ta}
                onChange={(e) => setEditing({ ...editing, benefits_ta: e.target.value })}
                className="w-full rounded border px-3 py-2"
              />
            </div>
          </div>

          <div className="text-xs">
            <label className="font-bold block mb-1">Deterministic Eligibility Rules (JSON)</label>
            <textarea
              rows={5}
              value={rulesJsonText}
              onChange={(e) => setRulesJsonText(e.target.value)}
              className="w-full rounded border px-3 py-2 font-mono text-[11px] bg-slate-50"
            />
          </div>

          {versions.length > 0 && (
            <div className="p-3 rounded-xl bg-slate-50 border text-xs">
              <div className="font-bold text-gov-navy mb-1 flex items-center gap-1">
                <History className="w-3.5 h-3.5" /> Historical Version Trail ({versions.length})
              </div>
              {versions.map((v) => (
                <div key={v.id} className="text-slate-600">
                  v{v.version_number} — {v.change_summary} ({v.approved_at ? new Date(v.approved_at).toLocaleDateString() : ''})
                </div>
              ))}
            </div>
          )}

          <button
            type="submit"
            className="px-6 py-2.5 rounded-xl bg-gov-navy hover:bg-gov-blue text-white font-bold text-xs inline-flex items-center gap-1.5"
          >
            <Save className="w-4 h-4" /> Save & Record New Verified Version
          </button>
        </form>
      )}

      {/* Scheme Table */}
      <div className="bg-white rounded-2xl border border-slate-200 overflow-x-auto shadow-sm">
        <table className="w-full text-xs text-left">
          <thead className="bg-gov-light text-gov-navy font-bold">
            <tr>
              <th className="p-3">Code</th>
              <th className="p-3">Scheme Name (EN / தமிழ்)</th>
              <th className="p-3">Category</th>
              <th className="p-3">Level</th>
              <th className="p-3">Verification</th>
              <th className="p-3">Ver#</th>
              <th className="p-3">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y">
            {schemes.map((s) => (
              <tr key={s.id} className="hover:bg-slate-50">
                <td className="p-3 font-bold text-gov-navy whitespace-nowrap">{s.scheme_code}</td>
                <td className="p-3">
                  <div className="font-bold text-slate-900">{s.name_en}</div>
                  <div className="text-slate-500">{s.name_ta}</div>
                </td>
                <td className="p-3">{s.category}</td>
                <td className="p-3">{s.level}</td>
                <td className="p-3 font-bold">{s.verification_status}</td>
                <td className="p-3">v{s.version_number}</td>
                <td className="p-3">
                  <button
                    type="button"
                    onClick={() => startEdit(s)}
                    className="px-3 py-1.5 rounded bg-gov-light text-gov-navy font-bold inline-flex items-center gap-1"
                  >
                    <Edit3 className="w-3.5 h-3.5" /> Edit
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
