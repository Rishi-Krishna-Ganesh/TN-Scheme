import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import {
  Bookmark,
  Bot,
  FileCheck2,
  Globe,
  Landmark,
  LayoutDashboard,
  LogOut,
  Menu,
  Search,
  ShieldCheck,
  UserCircle,
  Users,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useLanguage } from '../context/LanguageContext';

export default function Navbar() {
  const { user, isAdmin, logout } = useAuth();
  const { lang, setLang, t } = useLanguage();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);

  const isActive = (path) =>
    location.pathname === path
      ? 'bg-white/15 text-white font-semibold'
      : 'text-blue-100 hover:bg-white/10 hover:text-white';

  const handleLogout = () => {
    logout();
    setMobileOpen(false);
    navigate('/');
  };

  return (
    <header className="bg-gov-navy text-white shadow-md sticky top-0 z-40 no-print">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        <div className="flex items-center justify-between h-16 gap-3">
          <Link to="/" className="flex items-center gap-3 min-w-0">
            <div className="w-10 h-10 rounded-lg bg-white text-gov-navy flex items-center justify-center font-extrabold shadow-sm shrink-0">
              <Landmark className="w-6 h-6" />
            </div>
            <div className="truncate">
              <div className="text-sm sm:text-base font-bold tracking-tight truncate">
                {lang === 'ta' ? 'தமிழ்நாடு அரசு நலத்திட்ட AI வழிகாட்டி' : 'TN Rural Scheme AI Recommender'}
              </div>
              <div className="text-[11px] text-blue-200 truncate">
                {lang === 'ta' ? '38 மாவட்டங்கள் • மாநில & மத்திய திட்டங்கள்' : 'All 38 Districts • State & Central Welfare'}
              </div>
            </div>
          </Link>

          {/* Desktop Navigation */}
          <nav className="hidden lg:flex items-center gap-1 text-sm">
            <Link to="/schemes" className={`px-3 py-2 rounded-md flex items-center gap-1.5 ${isActive('/schemes')}`}>
              <Search className="w-4 h-4" /> {t('navSchemes')}
            </Link>
            <Link to="/chatbot" className={`px-3 py-2 rounded-md flex items-center gap-1.5 ${isActive('/chatbot')}`}>
              <Bot className="w-4 h-4" /> {t('navChatbot')}
            </Link>

            {user && !isAdmin && (
              <>
                <Link to="/dashboard" className={`px-3 py-2 rounded-md flex items-center gap-1.5 ${isActive('/dashboard')}`}>
                  <LayoutDashboard className="w-4 h-4" /> {t('navDashboard')}
                </Link>
                <Link to="/family" className={`px-3 py-2 rounded-md flex items-center gap-1.5 ${isActive('/family')}`}>
                  <Users className="w-4 h-4" /> {t('navFamily')}
                </Link>
                <Link to="/checklist" className={`px-3 py-2 rounded-md flex items-center gap-1.5 ${isActive('/checklist')}`}>
                  <FileCheck2 className="w-4 h-4" /> {t('navChecklist')}
                </Link>
                <Link to="/saved" className={`px-3 py-2 rounded-md flex items-center gap-1.5 ${isActive('/saved')}`}>
                  <Bookmark className="w-4 h-4" /> {t('navSaved')}
                </Link>
                <Link to="/profile" className={`px-3 py-2 rounded-md flex items-center gap-1.5 ${isActive('/profile')}`}>
                  <UserCircle className="w-4 h-4" /> {t('navProfile')}
                </Link>
              </>
            )}

            {isAdmin && (
              <>
                <Link to="/admin/dashboard" className={`px-3 py-2 rounded-md flex items-center gap-1.5 ${isActive('/admin/dashboard')}`}>
                  <ShieldCheck className="w-4 h-4" /> Analytics
                </Link>
                <Link to="/admin/verification" className={`px-3 py-2 rounded-md flex items-center gap-1.5 ${isActive('/admin/verification')}`}>
                  Verification Queue
                </Link>
                <Link to="/admin/schemes" className={`px-3 py-2 rounded-md flex items-center gap-1.5 ${isActive('/admin/schemes')}`}>
                  Manage Schemes
                </Link>
              </>
            )}
          </nav>

          {/* Language Switcher & Auth Controls */}
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setLang(lang === 'en' ? 'ta' : 'en')}
              className="px-3 py-1.5 rounded-md bg-gov-blue border border-blue-400/40 hover:bg-gov-primary text-xs sm:text-sm font-semibold flex items-center gap-1.5 transition"
              title="Switch English / தமிழ்"
            >
              <Globe className="w-4 h-4" />
              {lang === 'en' ? 'தமிழ்' : 'English'}
            </button>

            {user ? (
              <div className="hidden sm:flex items-center gap-2">
                <span className="text-xs text-blue-200 max-w-[130px] truncate">{user.full_name}</span>
                <button
                  onClick={handleLogout}
                  className="px-3 py-1.5 rounded-md bg-red-600/90 hover:bg-red-600 text-xs font-semibold flex items-center gap-1"
                >
                  <LogOut className="w-3.5 h-3.5" /> {t('logout')}
                </button>
              </div>
            ) : (
              <div className="hidden sm:flex items-center gap-2">
                <Link
                  to="/login"
                  className="px-3 py-1.5 rounded-md bg-white text-gov-navy hover:bg-blue-50 text-xs sm:text-sm font-bold"
                >
                  {t('login')}
                </Link>
                <Link
                  to="/admin/login"
                  className="px-2.5 py-1.5 rounded-md border border-blue-300/40 hover:bg-white/10 text-xs font-medium text-blue-100"
                >
                  {t('adminLogin')}
                </Link>
              </div>
            )}

            <button
              type="button"
              onClick={() => setMobileOpen(!mobileOpen)}
              className="lg:hidden p-2 rounded-md hover:bg-white/10"
              aria-label="Toggle Menu"
            >
              {mobileOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="lg:hidden bg-gov-blue border-t border-white/10 px-4 py-3 space-y-2 text-sm">
          <Link onClick={() => setMobileOpen(false)} to="/schemes" className="block py-2 text-white font-medium">
            {t('navSchemes')}
          </Link>
          <Link onClick={() => setMobileOpen(false)} to="/chatbot" className="block py-2 text-white font-medium">
            {t('navChatbot')}
          </Link>
          {user && !isAdmin && (
            <>
              <Link onClick={() => setMobileOpen(false)} to="/dashboard" className="block py-2 text-white font-medium">
                {t('navDashboard')}
              </Link>
              <Link onClick={() => setMobileOpen(false)} to="/family" className="block py-2 text-white font-medium">
                {t('navFamily')}
              </Link>
              <Link onClick={() => setMobileOpen(false)} to="/checklist" className="block py-2 text-white font-medium">
                {t('navChecklist')}
              </Link>
              <Link onClick={() => setMobileOpen(false)} to="/saved" className="block py-2 text-white font-medium">
                {t('navSaved')}
              </Link>
              <Link onClick={() => setMobileOpen(false)} to="/profile" className="block py-2 text-white font-medium">
                {t('navProfile')}
              </Link>
            </>
          )}
          {isAdmin && (
            <>
              <Link onClick={() => setMobileOpen(false)} to="/admin/dashboard" className="block py-2 text-white font-medium">
                Admin Analytics Dashboard
              </Link>
              <Link onClick={() => setMobileOpen(false)} to="/admin/verification" className="block py-2 text-white font-medium">
                Source Verification & Approval Queue
              </Link>
              <Link onClick={() => setMobileOpen(false)} to="/admin/schemes" className="block py-2 text-white font-medium">
                Scheme & Dataset Management
              </Link>
            </>
          )}
          {!user ? (
            <div className="pt-2 border-t border-white/15 flex gap-2">
              <Link onClick={() => setMobileOpen(false)} to="/login" className="flex-1 text-center py-2 rounded bg-white text-gov-navy font-bold">
                {t('login')}
              </Link>
              <Link onClick={() => setMobileOpen(false)} to="/register" className="flex-1 text-center py-2 rounded bg-gov-primary text-white font-bold">
                {t('register')}
              </Link>
              <Link onClick={() => setMobileOpen(false)} to="/admin/login" className="px-3 py-2 rounded border border-white/30 text-white">
                Admin
              </Link>
            </div>
          ) : (
            <button onClick={handleLogout} className="w-full text-left py-2 text-red-200 font-semibold">
              {t('logout')} ({user.full_name})
            </button>
          )}
        </div>
      )}
    </header>
  );
}
