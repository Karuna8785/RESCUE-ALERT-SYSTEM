import React, { useState } from 'react';
import { Settings as SettingsIcon } from 'lucide-react';
import { apiRequest } from '../api/client';
import { AppShell } from '../components/AppShell';
import { useAuth } from '../context/AuthContext';
import type { User } from '../types';

export const SettingsPage: React.FC = () => {
  const { user, setUser } = useAuth();
  const [privacyMode, setPrivacyMode] = useState(user?.location_privacy_mode || 'exact');
  const [countdown, setCountdown] = useState(user?.preferred_countdown_seconds || 15);
  const [browserNotifs, setBrowserNotifs] = useState(user?.browser_notifications_enabled ?? true);
  const [autoEscalate, setAutoEscalate] = useState(user?.auto_escalate_enabled ?? true);
  const [savedMsg, setSavedMsg] = useState('');

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    const updated = await apiRequest<User>('/users/settings', {
      method: 'PUT',
      body: JSON.stringify({
        location_privacy_mode: privacyMode,
        preferred_countdown_seconds: countdown,
        browser_notifications_enabled: browserNotifs,
        auto_escalate_enabled: autoEscalate,
      }),
    });
    setUser(updated);
    setSavedMsg('Safety & privacy preferences updated.');
  };

  return (
    <AppShell
      title="Safety & Privacy Settings"
      subtitle="Configure verification countdown behavior, automatic escalation, and GPS privacy controls"
    >
      <form onSubmit={handleSave} className="card-cream p-6 max-w-2xl space-y-5">
        <div className="flex items-center gap-2">
          <SettingsIcon className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
          <h2 className="text-xl font-bold">Emergency Verification &amp; Location Privacy</h2>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1.5" style={{ color: 'var(--text-secondary)' }}>
            Location Privacy Mode (for non-emergency history &amp; shared logs)
          </label>
          <select className="input-cream text-sm" value={privacyMode} onChange={(e) => setPrivacyMode(e.target.value)}>
            <option value="exact">Exact GPS Coordinates</option>
            <option value="approximate">Approximate Zone (~1.1 km radius)</option>
            <option value="masked">Masked Coordinates</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold mb-1.5" style={{ color: 'var(--text-secondary)' }}>
            Verification Countdown Duration (5–60 seconds)
          </label>
          <input
            type="number"
            min={5}
            max={60}
            className="input-cream text-sm"
            value={countdown}
            onChange={(e) => setCountdown(Number(e.target.value))}
          />
        </div>

        <div className="space-y-2.5 text-sm">
          <label className="flex items-center gap-2.5 cursor-pointer">
            <input type="checkbox" checked={autoEscalate} onChange={(e) => setAutoEscalate(e.target.checked)} />
            <span>Automatically escalate if countdown expires without user response</span>
          </label>
          <label className="flex items-center gap-2.5 cursor-pointer">
            <input type="checkbox" checked={browserNotifs} onChange={(e) => setBrowserNotifs(e.target.checked)} />
            <span>Enable local browser notifications for active alerts</span>
          </label>
        </div>

        {savedMsg && <div className="text-xs font-semibold" style={{ color: 'var(--success)' }}>{savedMsg}</div>}

        <button type="submit" className="btn-burgundy px-6 py-2.5 text-sm cursor-pointer">
          Save Safety Settings
        </button>
      </form>
    </AppShell>
  );
};
