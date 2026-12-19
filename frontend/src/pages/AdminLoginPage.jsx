import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ShieldCheck, Sparkles } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function AdminLoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleAdminSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const user = await login(email, password);
      if (user.role !== 'admin' && user.role !== 'verifier') {
        setError('Access denied: This account does not hold Administrator or Verifier permissions.');
        return;
      }
      navigate('/admin/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Administrator login failed.');
    } finally {
      setLoading(false);
    }
  };

  const demoSignIn = async (demoEmail, demoPass) => {
    setError('');
    setLoading(true);
    try {
      await login(demoEmail, demoPass);
      navigate('/admin/dashboard');
    } catch {
      setError('Demo sign-in failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-md mx-auto bg-white rounded-2xl border-2 border-gov-navy/20 shadow-md p-6 sm:p-8 mt-6">
      <div className="flex items-center gap-3 mb-4">
        <div className="w-12 h-12 rounded-xl bg-gov-navy text-white flex items-center justify-center">
          <ShieldCheck className="w-6 h-6 text-emerald-300" />
        </div>
        <div>
          <h1 className="text-xl font-extrabold text-gov-navy">Governance Admin Login</h1>
          <p className="text-xs text-slate-500">Role-Based Scheme Verification & Monitoring Console</p>
        </div>
      </div>

      {error && (
        <div className="mb-4 p-3 rounded-lg bg-rose-50 border border-rose-200 text-rose-800 text-xs font-semibold">
          {error}
        </div>
      )}

      <form onSubmit={handleAdminSubmit} className="space-y-4">
        <div>
          <label className="block text-xs font-bold text-slate-700 mb-1">Official Email</label>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="admin@tnschemes.demo.in"
            className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm"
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
            className="w-full rounded-lg border border-slate-300 px-3.5 py-2.5 text-sm"
          />
        </div>
        <button
          type="submit"
          disabled={loading}
          className="w-full py-3 rounded-xl bg-gov-navy hover:bg-gov-blue text-white font-extrabold text-sm"
        >
          {loading ? 'Authenticating Role...' : 'Sign In to Admin Console'}
        </button>
      </form>

      <div className="mt-5 pt-4 border-t border-slate-200 space-y-2">
        <button
          type="button"
          onClick={() => demoSignIn('admin@tnschemes.demo.in', 'Admin@123')}
          className="w-full py-2.5 px-3 rounded-xl bg-gov-light hover:bg-blue-100 text-gov-navy font-bold text-xs flex items-center justify-center gap-1.5"
        >
          <Sparkles className="w-4 h-4 text-gov-primary" />
          1-Click Demo Admin (Dr. Senthilkumar IAS)
        </button>
        <button
          type="button"
          onClick={() => demoSignIn('verifier@tnschemes.demo.in', 'Verifier@123')}
          className="w-full py-2 px-3 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 font-semibold text-xs"
        >
          1-Click Demo Verifier (Anitha Krishnan)
        </button>
      </div>
    </div>
  );
}
