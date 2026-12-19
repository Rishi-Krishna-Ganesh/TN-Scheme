import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { AlertTriangle, ExternalLink, Search, ShieldCheck } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function SchemeSearchPage() {
  const { lang } = useLanguage();
  const [districts, setDistricts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [schemes, setSchemes] = useState([]);
  const [filters, setFilters] = useState({
    q: '',
    category: '',
    level: '',
    district: '',
    residence_type: '',
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/profile/geography').then((res) => setDistricts(res.data.districts || []));
  }, []);

  useEffect(() => {
    setLoading(true);
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([k, v]) => {
      if (v) params.append(k, v);
    });
    api
      .get(`/schemes?${params.toString()}`)
      .then((res) => {
        setSchemes(res.data.schemes || []);
        if (res.data.categories?.length) setCategories(res.data.categories);
      })
      .finally(() => setLoading(false));
  }, [filters]);

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div>
          <h1 className="text-2xl font-extrabold text-gov-navy">
            {lang === 'ta'
              ? 'தமிழ்நாடு மற்றும் மத்திய அரசு நலத்திட்டத் தொகுப்பு (70+ திட்டங்கள்)'
              : 'Verified Government Welfare Schemes Directory (All 38 Districts)'}
          </h1>
          <p className="text-xs text-slate-600 mt-1">
            Search in Tamil or English and filter across 18 welfare categories, State/Central level, Rural/Urban geography, and all 38 districts.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
          <div className="lg:col-span-2 relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
            <input
              type="text"
              value={filters.q}
              onChange={(e) => setFilters({ ...filters, q: e.target.value })}
              placeholder="Search e.g. किसान / விவசாயி / Pudhumai Penn / Housing / TAHDCO..."
              className="w-full rounded-lg border border-slate-300 pl-9 pr-3 py-2 text-sm"
            />
          </div>

          <select
            value={filters.category}
            onChange={(e) => setFilters({ ...filters, category: e.target.value })}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="">All 18 Sectors</option>
            {categories.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>

          <select
            value={filters.district}
            onChange={(e) => setFilters({ ...filters, district: e.target.value })}
            className="rounded-lg border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="">All 38 TN Districts</option>
            {districts.map((d) => (
              <option key={d.name} value={d.name}>
                {d.name} ({d.name_ta})
              </option>
            ))}
          </select>

          <div className="flex gap-2">
            <select
              value={filters.level}
              onChange={(e) => setFilters({ ...filters, level: e.target.value })}
              className="w-1/2 rounded-lg border border-slate-300 px-2 py-2 text-xs font-semibold"
            >
              <option value="">All Levels</option>
              <option value="State">State</option>
              <option value="Central">Central</option>
              <option value="Joint">Joint</option>
            </select>
            <select
              value={filters.residence_type}
              onChange={(e) => setFilters({ ...filters, residence_type: e.target.value })}
              className="w-1/2 rounded-lg border border-slate-300 px-2 py-2 text-xs font-semibold"
            >
              <option value="">Rural & Urban</option>
              <option value="Rural">Rural</option>
              <option value="Urban">Urban</option>
            </select>
          </div>
        </div>
      </div>

      <div className="text-xs font-bold text-slate-600">
        Showing {schemes.length} verified government scheme record(s)
      </div>

      {loading ? (
        <div className="p-10 text-center text-slate-500">Loading schemes...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {schemes.map((s) => (
            <div key={s.id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between">
              <div>
                <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                  <span className="text-xs font-bold px-2.5 py-1 rounded bg-gov-light text-gov-navy">
                    {s.level} • {s.category}
                  </span>
                  <span className="text-xs font-semibold inline-flex items-center gap-1 text-slate-700">
                    {s.verification_status === 'Verified' ? (
                      <ShieldCheck className="w-4 h-4 text-emerald-600" />
                    ) : (
                      <AlertTriangle className="w-4 h-4 text-amber-600" />
                    )}
                    {s.verification_status}
                  </span>
                </div>

                <Link to={`/schemes/${s.id}`} className="text-base sm:text-lg font-extrabold text-gov-navy hover:underline block">
                  {lang === 'ta' ? s.name_ta : s.name_en}
                </Link>
                <p className="text-xs text-slate-500 mt-0.5">
                  {lang === 'ta' ? s.name_en : s.name_ta}
                </p>
                <p className="text-xs text-slate-700 mt-2 line-clamp-3 leading-relaxed">
                  {lang === 'ta' ? s.description_ta : s.description_en}
                </p>
                <div className="mt-3 p-2.5 rounded-lg bg-emerald-50/70 border border-emerald-100 text-xs text-emerald-950">
                  <strong>{lang === 'ta' ? 'பயன்கள்:' : 'Benefits:'}</strong>{' '}
                  {lang === 'ta' ? s.benefits_ta : s.benefits_en}
                </div>
              </div>

              <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
                <span className="text-slate-500 truncate max-w-[200px]">{s.go_reference || s.scheme_code}</span>
                <div className="flex items-center gap-3">
                  <Link to={`/schemes/${s.id}`} className="font-bold text-gov-primary hover:underline">
                    View Full Details →
                  </Link>
                  <a
                    href={s.official_url}
                    target="_blank"
                    rel="noreferrer"
                    className="font-bold text-gov-navy inline-flex items-center gap-1"
                  >
                    Portal <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
