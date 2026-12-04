import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Shield } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('alex.morgan@aegispulse.dev');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setBusy(true);
    try {
      const user = await login(email, password);
      navigate(user.role_name === 'admin' ? '/admin' : '/dashboard');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed');
    } finally {
      setBusy(false);
    }
  };

  const fillDemo = (demoEmail: string, demoPassword: string) => {
    setEmail(demoEmail);
    setPassword(demoPassword);
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-6" style={{ backgroundColor: 'var(--cream)' }}>
      <div className="card-cream max-w-md w-full p-8 space-y-6">
        <div className="text-center space-y-2">
          <Link to="/" className="inline-flex items-center justify-center w-12 h-12 rounded-2xl mb-1" style={{ backgroundColor: 'var(--burgundy)', color: 'var(--cream-light)' }}>
            <Shield className="w-6 h-6" />
          </Link>
          <h1 className="text-3xl font-bold">Welcome Back</h1>
          <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>
            Sign in to access your AegisPulse rescue console
          </p>
        </div>

        {error && (
          <div className="p-3 rounded-xl text-sm font-medium" style={{ backgroundColor: 'rgba(165, 45, 58, 0.12)', color: 'var(--danger)' }}>
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold mb-1.5" style={{ color: 'var(--text-secondary)' }}>
              Email Address
            </label>
            <input
              type="email"
              required
              className="input-cream text-sm"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5" style={{ color: 'var(--text-secondary)' }}>
              Password
            </label>
            <input
              type="password"
              required
              className="input-cream text-sm"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter password"
            />
          </div>
          <button type="submit" disabled={busy} className="w-full py-2.5 btn-burgundy text-sm cursor-pointer">
            {busy ? 'Authenticating...' : 'Sign In'}
          </button>
        </form>

        <div className="p-3.5 rounded-xl space-y-2" style={{ backgroundColor: 'var(--cream)', border: '1px solid var(--border)' }}>
          <div className="text-xs font-semibold" style={{ color: 'var(--burgundy)' }}>
            Quick Fill Local Development Accounts
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => fillDemo('alex.morgan@aegispulse.dev', 'UserRescue!2026')}
              className="flex-1 py-1.5 px-2 rounded-lg text-xs font-semibold btn-dusty cursor-pointer"
            >
              Standard User
            </button>
            <button
              type="button"
              onClick={() => fillDemo('admin@aegispulse.dev', 'AdminRescue!2026')}
              className="flex-1 py-1.5 px-2 rounded-lg text-xs font-semibold btn-outline-burgundy cursor-pointer"
            >
              Admin Account
            </button>
          </div>
        </div>

        <p className="text-center text-sm" style={{ color: 'var(--text-secondary)' }}>
          Need a monitored account?{' '}
          <Link to="/register" className="font-semibold underline" style={{ color: 'var(--burgundy)' }}>
            Register here
          </Link>
        </p>
      </div>
    </div>
  );
};
