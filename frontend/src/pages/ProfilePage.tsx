import React, { useState } from 'react';
import { KeyRound, UserCircle } from 'lucide-react';
import { apiRequest } from '../api/client';
import { AppShell } from '../components/AppShell';
import { useAuth } from '../context/AuthContext';
import type { User } from '../types';

export const ProfilePage: React.FC = () => {
  const { user, setUser } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [medicalNotes, setMedicalNotes] = useState(user?.medical_notes || '');
  const [profileMsg, setProfileMsg] = useState('');

  const [currentPassword, setCurrentPassword] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [pwMsg, setPwMsg] = useState('');

  const handleProfileSave = async (e: React.FormEvent) => {
    e.preventDefault();
    const updated = await apiRequest<User>('/users/profile', {
      method: 'PUT',
      body: JSON.stringify({ full_name: fullName, phone, medical_notes: medicalNotes }),
    });
    setUser(updated);
    setProfileMsg('Profile saved.');
  };

  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwMsg('');
    try {
      await apiRequest('/users/change-password', {
        method: 'POST',
        body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
      });
      setCurrentPassword('');
      setNewPassword('');
      setPwMsg('Password updated.');
    } catch (err) {
      setPwMsg(err instanceof Error ? err.message : 'Unable to update password');
    }
  };

  return (
    <AppShell title="User Profile" subtitle="Personal identity, emergency medical context, and account security">
      <div className="grid lg:grid-cols-2 gap-6">
        <form onSubmit={handleProfileSave} className="card-cream p-6 space-y-4">
          <div className="flex items-center gap-2">
            <UserCircle className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
            <h2 className="text-xl font-bold">Personal &amp; Medical Profile</h2>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Email</label>
            <input type="email" disabled className="input-cream text-sm opacity-75" value={user?.email || ''} />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Full Name</label>
            <input type="text" required className="input-cream text-sm" value={fullName} onChange={(e) => setFullName(e.target.value)} />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Phone</label>
            <input type="text" className="input-cream text-sm" value={phone} onChange={(e) => setPhone(e.target.value)} />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Medical Notes (shared on rescue alert)</label>
            <textarea rows={3} className="input-cream text-sm" value={medicalNotes} onChange={(e) => setMedicalNotes(e.target.value)} />
          </div>

          {profileMsg && <div className="text-xs font-semibold" style={{ color: 'var(--success)' }}>{profileMsg}</div>}
          <button type="submit" className="btn-burgundy px-5 py-2.5 text-sm cursor-pointer">
            Save Profile
          </button>
        </form>

        <form onSubmit={handlePasswordChange} className="card-cream p-6 space-y-4 h-fit">
          <div className="flex items-center gap-2">
            <KeyRound className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
            <h2 className="text-xl font-bold">Change Password</h2>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Current Password</label>
            <input type="password" required className="input-cream text-sm" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>New Password (min 8 chars)</label>
            <input type="password" required minLength={8} className="input-cream text-sm" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
          </div>
          {pwMsg && <div className="text-xs font-semibold" style={{ color: 'var(--burgundy)' }}>{pwMsg}</div>}
          <button type="submit" className="btn-outline-burgundy px-5 py-2.5 text-sm cursor-pointer">
            Update Password
          </button>
        </form>
      </div>
    </AppShell>
  );
};
