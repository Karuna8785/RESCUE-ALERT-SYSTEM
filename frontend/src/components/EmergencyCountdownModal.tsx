import React, { useEffect, useState } from 'react';
import { AlertTriangle, CheckCircle2, ShieldAlert } from 'lucide-react';
import { apiRequest } from '../api/client';
import type { EmergencyEvent } from '../types';
import { formatEventType } from './StatusBadge';

interface Props {
  event: EmergencyEvent;
  onUpdated: (updated: EmergencyEvent) => void;
}

export const EmergencyCountdownModal: React.FC<Props> = ({ event, onUpdated }) => {
  const [secondsLeft, setSecondsLeft] = useState<number>(15);
  const [busy, setBusy] = useState<boolean>(false);
  const [reason, setReason] = useState<string>('Accidental trigger / False alarm');

  useEffect(() => {
    const computeRemaining = () => {
      if (!event.verification_deadline) return 0;
      const diff = Math.ceil((new Date(event.verification_deadline).getTime() - Date.now()) / 1000);
      return Math.max(0, diff);
    };
    setSecondsLeft(computeRemaining());

    const timer = window.setInterval(async () => {
      const rem = computeRemaining();
      setSecondsLeft(rem);
      if (rem <= 0) {
        window.clearInterval(timer);
        try {
          const refreshed = await apiRequest<EmergencyEvent>(`/emergencies/${event.id}`);
          onUpdated(refreshed);
        } catch {
          // ignore transient poll error
        }
      }
    }, 1000);

    return () => window.clearInterval(timer);
  }, [event.id, event.verification_deadline, onUpdated]);

  const handleCancel = async () => {
    setBusy(true);
    try {
      const updated = await apiRequest<EmergencyEvent>(`/emergencies/${event.id}/cancel`, {
        method: 'POST',
        body: JSON.stringify({ reason }),
      });
      onUpdated(updated);
    } finally {
      setBusy(false);
    }
  };

  const handleEscalateNow = async () => {
    setBusy(true);
    try {
      const updated = await apiRequest<EmergencyEvent>(`/emergencies/${event.id}/escalate`, {
        method: 'POST',
      });
      if ('Notification' in window && Notification.permission === 'granted') {
        new Notification('AegisPulse Rescue Alert Escalated', {
          body: `${formatEventType(event.event_type)} escalated. Emergency contacts notified locally.`,
        });
      }
      onUpdated(updated);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4"
      style={{ backgroundColor: 'rgba(56, 13, 23, 0.55)', backdropFilter: 'blur(4px)' }}
      role="dialog"
      aria-modal="true"
      aria-label="Emergency Verification Countdown"
    >
      <div className="card-cream max-w-lg w-full p-7 space-y-5" style={{ borderColor: 'var(--burgundy)', borderWidth: 2 }}>
        <div className="flex items-start justify-between gap-4">
          <div className="flex items-center gap-3">
            <div
              className="w-12 h-12 rounded-2xl flex items-center justify-center"
              style={{ backgroundColor: 'rgba(165, 45, 58, 0.14)', color: 'var(--danger)' }}
            >
              <AlertTriangle className="w-6 h-6" />
            </div>
            <div>
              <p className="text-xs uppercase tracking-widest font-semibold" style={{ color: 'var(--danger)' }}>
                Emergency Verification Required
              </p>
              <h2 className="text-2xl font-bold">{formatEventType(event.event_type)} Detected</h2>
            </div>
          </div>
          <div
            className="w-14 h-14 rounded-full flex items-center justify-center text-xl font-bold border-2"
            style={{
              backgroundColor: 'var(--burgundy)',
              color: 'var(--cream-light)',
              borderColor: 'var(--dusty-pink)',
            }}
          >
            {secondsLeft}s
          </div>
        </div>

        <p className="text-sm leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
          AI confidence is <strong>{(event.confidence_score * 100).toFixed(1)}%</strong>. If you do not cancel before
          the countdown ends, AegisPulse will automatically escalate this incident and dispatch alerts to your
          emergency contacts with your latest GPS coordinates.
        </p>

        <div>
          <label className="block text-xs font-semibold mb-1.5" style={{ color: 'var(--text-secondary)' }}>
            Cancellation Note (if false alarm)
          </label>
          <input
            type="text"
            className="input-cream text-sm"
            value={reason}
            onChange={(e) => setReason(e.target.value)}
          />
        </div>

        <div className="flex flex-col sm:flex-row gap-3 pt-1">
          <button
            type="button"
            disabled={busy}
            onClick={handleCancel}
            className="flex-1 py-2.5 px-4 rounded-xl font-semibold text-sm flex items-center justify-center gap-2 border cursor-pointer"
            style={{
              backgroundColor: 'var(--cream)',
              color: 'var(--success)',
              borderColor: 'var(--success)',
            }}
          >
            <CheckCircle2 className="w-4 h-4" />
            I Am Safe (Cancel False Alarm)
          </button>
          <button
            type="button"
            disabled={busy}
            onClick={handleEscalateNow}
            className="flex-1 py-2.5 px-4 btn-burgundy text-sm flex items-center justify-center gap-2 cursor-pointer"
          >
            <ShieldAlert className="w-4 h-4" />
            Send Rescue Alert Now
          </button>
        </div>
      </div>
    </div>
  );
};
