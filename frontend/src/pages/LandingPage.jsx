import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  Bot,
  CheckCircle2,
  FileCheck2,
  MapPin,
  ShieldCheck,
  Sparkles,
  Users,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';
import api from '../services/api';
import SchemeRecommendationCard from '../components/SchemeRecommendationCard';

export default function LandingPage() {
  const { lang, t } = useLanguage();
  const { user, login } = useAuth();
  const navigate = useNavigate();

  const [districts, setDistricts] = useState([]);
  const [quickProfile, setQuickProfile] = useState({
    age: 38,
    gender: 'Female',
    residence_type: 'Rural',
    district: 'Thanjavur',
    annual_family_income: 95000,
    is_farmer: true,
    land_ownership: 'Small/Marginal Farmer',
    land_area_acres: 2.0,
    ration_card_type: 'PHH',
    housing_status: 'Kutcha/Hut',
    education_level: 'Secondary (10th)',
    social_category: 'MBC',
  });
  const [previewResult, setPreviewResult] = useState(null);
  const [previewLoading, setPreviewLoading] = useState(false);

  useEffect(() => {
    api
      .get('/profile/geography')
      .then((res) => setDistricts(res.data.districts || []))
      .catch(() => {});
  }, []);

  const runInstantCheck = async (e) => {
    e.preventDefault();
    setPreviewLoading(true);
    try {
      const res = await api.post('/recommendations/preview', quickProfile);
      setPreviewResult(res.data);
    } catch {
      // handled quietly
    } finally {
      setPreviewLoading(false);
    }
  };

  const quickDemoLogin = async (roleType) => {
    try {
      if (roleType === 'admin') {
        await login('admin@tnschemes.demo.in', 'Admin@123');
        navigate('/admin/dashboard');
      } else {
        await login('murugan@citizen.demo.in', 'Citizen@123');
        navigate('/dashboard');
      }
    } catch {
      navigate('/login');
    }
  };

  return (
    <div className="space-y-12">
      {/* Digital Governance Hero Section */}
      <section className="bg-gradient-to-br from-gov-navy via-gov-blue to-gov-primary text-white rounded-2xl p-6 sm:p-12 shadow-lg">
        <div className="max-w-4xl space-y-5">
          <span className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-white/15 text-blue-100 text-xs sm:text-sm font-semibold">
            <Sparkles className="w-4 h-4 text-amber-300" /> {t('heroBadge')}
          </span>
          <h1 className="text-2xl sm:text-4xl lg:text-5xl font-extrabold leading-tight">
            {t('heroHeading')}
          </h1>
          <p className="text-blue-100 text-sm sm:text-lg leading-relaxed max-w-3xl">
            {t('heroSub')}
          </p>

          <div className="pt-2 flex flex-wrap gap-3">
            <Link
              to={user ? '/dashboard' : '/register'}
              className="px-6 py-3.5 rounded-xl bg-white text-gov-navy hover:bg-blue-50 font-extrabold text-sm sm:text-base inline-flex items-center gap-2 shadow"
            >
              {t('getRecommendations')} <ArrowRight className="w-4 h-4" />
            </Link>
            <Link
              to="/schemes"
              className="px-6 py-3.5 rounded-xl bg-gov-navy/70 border border-white/30 hover:bg-gov-navy text-white font-bold text-sm sm:text-base"
            >
              {t('exploreAllSchemes')}
            </Link>
            <Link
              to="/chatbot"
              className="px-5 py-3.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-sm sm:text-base inline-flex items-center gap-2"
            >
              <Bot className="w-5 h-5" /> {lang === 'ta' ? 'தமிழ் AI உதவியாளர்' : 'Ask Tamil / English AI'}
            </Link>
          </div>

          {!user && (
            <div className="pt-3 flex flex-wrap items-center gap-3 text-xs text-blue-100">
              <span className="font-semibold">1-Click Engineering Demo Access:</span>
              <button
                type="button"
                onClick={() => quickDemoLogin('citizen')}
                className="px-3 py-1.5 rounded-lg bg-white/15 hover:bg-white/25 font-semibold border border-white/25"
              >
                Demo Rural Citizen (Thanjavur Farmer Family)
              </button>
              <button
                type="button"
                onClick={() => quickDemoLogin('admin')}
                className="px-3 py-1.5 rounded-lg bg-amber-500/25 hover:bg-amber-500/40 font-semibold border border-amber-300/40 text-amber-100"
              >
                Demo Governance Administrator
              </button>
            </div>
          )}
        </div>
      </section>

      {/* Core Pillars */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
        {[
          {
            icon: ShieldCheck,
            title: lang === 'ta' ? 'கட்டாய அரசு விதி சரிபார்ப்பு' : 'Mandatory Statutory Rules',
            desc: 'Deterministic rule gates ensure ML similarity never overrides statutory age, income, land, or category eligibility.',
          },
          {
            icon: MapPin,
            title: lang === 'ta' ? 'அனைத்து 38 மாவட்டங்கள்' : 'All 38 TN Districts Covered',
            desc: 'District, Taluk, Block & Village filtering supporting Cauvery Delta, Coastal Fisheries, and Hill Area (HADP) schemes.',
          },
          {
            icon: Users,
            title: lang === 'ta' ? 'குடும்ப நல நுண்ணறிவு' : 'Family Welfare Intelligence',
            desc: 'Analyses every household member (Farmers, Women, Students, Seniors, Disabled) in one consolidated welfare report.',
          },
          {
            icon: FileCheck2,
            title: lang === 'ta' ? 'ஸ்மார்ட் ஆவணப் பட்டியல்' : 'Smart Document Checklist',
            desc: 'Generates deduplicated checklists showing only required certificates with Tamil Nadu e-Sevai / VAO issuing guidance.',
          },
        ].map((f, i) => (
          <div key={i} className="bg-white rounded-xl p-5 border border-slate-200 shadow-sm">
            <div className="w-11 h-11 rounded-lg bg-gov-light text-gov-navy flex items-center justify-center mb-3">
              <f.icon className="w-6 h-6" />
            </div>
            <h3 className="font-bold text-gov-navy text-base mb-1">{f.title}</h3>
            <p className="text-xs text-slate-600 leading-relaxed">{f.desc}</p>
          </div>
        ))}
      </section>

      {/* Instant No-Signup Eligibility Preview Simulator */}
      <section className="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8">
        <div className="mb-5">
          <h2 className="text-xl sm:text-2xl font-extrabold text-gov-navy">
            {lang === 'ta'
              ? 'உடனடி தகுதி மற்றும் Explainable AI பரிசோதனை (உள்நுழைவு தேவையில்லை)'
              : 'Instant Eligibility & Explainable AI Simulator (No Login Required)'}
          </h2>
          <p className="text-sm text-slate-600 mt-1">
            Test how our Hybrid Rule + TF-IDF + Random Forest Engine classifies and explains verified schemes without storing any personal data.
          </p>
        </div>

        <form onSubmit={runInstantCheck} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">District (All 38 TN Districts)</label>
            <select
              value={quickProfile.district}
              onChange={(e) => setQuickProfile({ ...quickProfile, district: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            >
              {(districts.length ? districts : [{ name: 'Thanjavur', name_ta: 'தஞ்சாவூர்' }]).map((d) => (
                <option key={d.name} value={d.name}>
                  {d.name} ({d.name_ta})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Residence</label>
            <select
              value={quickProfile.residence_type}
              onChange={(e) => setQuickProfile({ ...quickProfile, residence_type: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            >
              <option value="Rural">Rural (ஊரகம்)</option>
              <option value="Urban">Urban (நகர்ப்புறம்)</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Age (Years)</label>
            <input
              type="number"
              min="1"
              max="110"
              value={quickProfile.age}
              onChange={(e) => setQuickProfile({ ...quickProfile, age: Number(e.target.value) })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Gender</label>
            <select
              value={quickProfile.gender}
              onChange={(e) => setQuickProfile({ ...quickProfile, gender: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            >
              <option value="Female">Female (பெண்)</option>
              <option value="Male">Male (ஆண்)</option>
              <option value="Transgender">Transgender (திருநங்கை)</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Annual Family Income (₹)</label>
            <input
              type="number"
              min="0"
              step="5000"
              value={quickProfile.annual_family_income}
              onChange={(e) => setQuickProfile({ ...quickProfile, annual_family_income: Number(e.target.value) })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            />
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Voluntary Social Category</label>
            <select
              value={quickProfile.social_category}
              onChange={(e) => setQuickProfile({ ...quickProfile, social_category: e.target.value })}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            >
              <option value="Prefer Not to Say">Prefer Not to Say (Optional)</option>
              <option value="BC">BC</option>
              <option value="BCM">BCM (Minority)</option>
              <option value="MBC">MBC / DNC</option>
              <option value="SC">SC / SCA</option>
              <option value="ST">ST</option>
              <option value="General">General</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-700 mb-1">Farming / Land Status</label>
            <select
              value={quickProfile.is_farmer ? 'farmer' : 'non_farmer'}
              onChange={(e) => {
                const isF = e.target.value === 'farmer';
                setQuickProfile({
                  ...quickProfile,
                  is_farmer: isF,
                  land_ownership: isF ? 'Small/Marginal Farmer' : 'Landless',
                  land_area_acres: isF ? 2.0 : 0,
                });
              }}
              className="w-full rounded-lg border border-slate-300 px-3 py-2.5 text-sm"
            >
              <option value="farmer">Farmer / Agricultural Household</option>
              <option value="non_farmer">Non-Agricultural Household</option>
            </select>
          </div>

          <div className="flex items-end">
            <button
              type="submit"
              disabled={previewLoading}
              className="w-full py-2.5 px-4 rounded-lg bg-gov-navy hover:bg-gov-blue text-white font-bold text-sm shadow transition"
            >
              {previewLoading ? 'Evaluating 70 Schemes...' : 'Check Schemes Instantly'}
            </button>
          </div>
        </form>

        {previewResult && (
          <div className="mt-6 pt-6 border-t border-slate-200 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 bg-gov-light p-4 rounded-xl">
              <div className="flex flex-wrap gap-4 text-sm font-bold text-gov-navy">
                <span className="flex items-center gap-1.5 text-emerald-800">
                  <CheckCircle2 className="w-4 h-4" /> Eligible: {previewResult.summary.eligible}
                </span>
                <span className="text-blue-800">
                  Potentially Eligible: {previewResult.summary.potentially_eligible}
                </span>
                <span className="text-amber-800">
                  Needs Info: {previewResult.summary.requires_info}
                </span>
              </div>
              <Link to="/register" className="text-xs sm:text-sm font-bold text-gov-primary underline">
                Create full profile + add family members for complete report →
              </Link>
            </div>
            <div className="grid grid-cols-1 gap-4">
              {previewResult.recommendations.slice(0, 4).map((rec) => (
                <SchemeRecommendationCard key={rec.scheme.id} item={rec} />
              ))}
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
