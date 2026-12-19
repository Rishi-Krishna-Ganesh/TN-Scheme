import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bookmark, Clock, ExternalLink, Trash2 } from 'lucide-react';
import api from '../services/api';
import { useLanguage } from '../context/LanguageContext';

export default function SavedSchemesPage() {
  const { lang } = useLanguage();
  const [saved, setSaved] = useState([]);
  const [recent, setRecent] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadData = () => {
    setLoading(true);
    api
      .get('/schemes/user/saved-and-recent')
      .then((res) => {
        setSaved(res.data.saved_schemes || []);
        setRecent(res.data.recently_viewed || []);
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleUnsave = async (id) => {
    await api.post(`/schemes/${id}/save`);
    loadData();
  };

  if (loading) {
    return <div className="p-10 text-center text-slate-500">Loading Saved & Recently Viewed Schemes...</div>;
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-extrabold text-gov-navy flex items-center gap-2 mb-4">
          <Bookmark className="w-6 h-6 text-gov-primary" />
          Saved Schemes ({saved.length})
        </h1>
        {saved.length === 0 ? (
          <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-600">
            No saved schemes yet. Bookmark schemes from your{' '}
            <Link to="/dashboard" className="text-gov-primary font-bold underline">
              Recommendation Dashboard
            </Link>
            .
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {saved.map((s) => (
              <div key={s.id} className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm flex flex-col justify-between">
                <div>
                  <span className="text-xs font-bold px-2.5 py-0.5 rounded bg-gov-light text-gov-navy">
                    {s.level} • {s.category}
                  </span>
                  <Link to={`/schemes/${s.id}`} className="text-base font-extrabold text-gov-navy hover:underline block mt-2">
                    {lang === 'ta' ? s.name_ta : s.name_en}
                  </Link>
                  <p className="text-xs text-slate-600 mt-1 line-clamp-2">{s.benefits_en}</p>
                </div>
                <div className="mt-4 pt-3 border-t flex items-center justify-between text-xs">
                  <button
                    type="button"
                    onClick={() => handleUnsave(s.id)}
                    className="text-rose-600 font-bold inline-flex items-center gap-1"
                  >
                    <Trash2 className="w-3.5 h-3.5" /> Remove
                  </button>
                  <a
                    href={s.official_url}
                    target="_blank"
                    rel="noreferrer"
                    className="font-bold text-gov-navy inline-flex items-center gap-1"
                  >
                    Official Portal <ExternalLink className="w-3.5 h-3.5" />
                  </a>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      <div>
        <h2 className="text-xl font-extrabold text-gov-navy flex items-center gap-2 mb-4">
          <Clock className="w-5 h-5 text-gov-primary" />
          Recently Viewed Schemes ({recent.length})
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
          {recent.map((r) => (
            <Link
              key={r.id}
              to={`/schemes/${r.id}`}
              className="bg-white rounded-xl border border-slate-200 p-4 hover:border-gov-primary transition block"
            >
              <div className="text-xs font-bold text-gov-primary">{r.scheme_code} • {r.category}</div>
              <div className="text-sm font-bold text-gov-navy mt-1 line-clamp-2">
                {lang === 'ta' ? r.name_ta : r.name_en}
              </div>
            </Link>
          ))}
        </div>
      </div>
    </div>
  );
}
