import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Shield } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setBusy(true);
    try {
      await register(email, fullName, password, phone);
      navigate('/dashboard');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Registration failed');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-6" style={{ backgroundColor: 'var(--cream)' }}>
      <div className="card-cream max-w-md w-full p-8 space-y-6">
        <div className="text-center space-y-2">
          <Link to="/" className="inline-flex items-center justify-center w-12 h-12 rounded-2xl mb-1" style={{ backgroundColor: 'var(--burgundy)', color: 'var(--cream-light)' }}>
            <Shield className="w-6 h-6" />
          </Link>
          <h1 className="text-3xl font-bold">Create Protected Account</h1>
          <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>
            Enroll in AegisPulse AI safety monitoring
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
              Full Name
            </label>
            <input
              type="text"
              required
              minLength={2}
              className="input-cream text-sm"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="Alex Morgan"
            />
          </div>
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
              placeholder="alex@example.com"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5" style={{ color: 'var(--text-secondary)' }}>
              Phone Number
            </label>
            <input
              type="tel"
              className="input-cream text-sm"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              placeholder="+1-555-0199"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5" style={{ color: 'var(--text-secondary)' }}>
              Password (minimum 8 characters)
            </label>
            <input
              type="password"
              required
              minLength={8}
              className="input-cream text-sm"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </div>
          <button type="submit" disabled={busy} className="w-full py-2.5 btn-burgundy text-sm cursor-pointer">
            {busy ? 'Creating Account...' : 'Create Account'}
          </button>
        </form>

        <p className="text-center text-sm" style={{ color: 'var(--text-secondary)' }}>
          Already enrolled?{' '}
          <Link to="/login" className="font-semibold underline" style={{ color: 'var(--burgundy)' }}>
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
};
