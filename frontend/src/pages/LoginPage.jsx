import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Lock, LogIn, Sparkles } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const user = await login(email, password);
      navigate(user.role === 'admin' || user.role === 'verifier' ? '/admin/dashboard' : '/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please check your credentials.');
    } finally {
      setSubmitting(false);
    }
  };

  const fillDemoCitizen = async () => {
    setError('');
    setSubmitting(true);
    try {
      await login('murugan@citizen.demo.in', 'Citizen@123');
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Demo login failed.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-md mx-auto bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8 mt-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="w-11 h-11 rounded-xl bg-gov-navy text-white flex items-center justify-center">
          <LogIn className="w-5 h-5" />
        </div>
        <div>
          <h1 className="text-xl font-extrabold text-gov-navy">Citizen Sign In</h1>
          <p className="text-xs text-slate-500">குடிமக்கள் உள்நுழைவு • Secure JWT Session</p>
        </div>
      </div>

      {error && (
        <div className="mb-4 p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-xs font-medium">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-xs font-bold text-slate-700 mb-1">Email Address</label>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="citizen@example.com"
            className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-gov-primary"
          />
        </div>
        <div>
          <label className="block text-xs font-bold text-slate-700 mb-1">Password</label>
          <input
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="••••••••"
            className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-gov-primary"
          />
        </div>
        <button
          type="submit"
          disabled={submitting}
          className="w-full py-3 rounded-xl bg-gov-navy hover:bg-gov-blue text-white font-bold text-sm transition"
        >
          {submitting ? 'Signing in...' : 'Sign In to Citizen Portal'}
        </button>
      </form>

      <div className="mt-5 pt-4 border-t border-slate-200 space-y-3">
        <button
          type="button"
          onClick={fillDemoCitizen}
          className="w-full py-2.5 px-4 rounded-xl bg-gov-light hover:bg-blue-100 text-gov-navy font-bold text-xs flex items-center justify-center gap-2"
        >
          <Sparkles className="w-4 h-4 text-gov-primary" />
          1-Click Demo Login: Murugan S. (Thanjavur Rural Farmer Family)
        </button>
        <p className="text-xs text-center text-slate-600">
          New citizen?{' '}
          <Link to="/register" className="font-bold text-gov-primary hover:underline">
            Create Free Citizen Profile
          </Link>
        </p>
        <p className="text-[11px] text-center text-slate-500 flex items-center justify-center gap-1">
          <Lock className="w-3.5 h-3.5" /> Administrator?{' '}
          <Link to="/admin/login" className="underline font-semibold">
            Sign in at Governance Admin Portal
          </Link>
        </p>
      </div>
    </div>
  );
}
