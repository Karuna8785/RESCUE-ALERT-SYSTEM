import React, { useCallback, useEffect, useState } from 'react';
import { History } from 'lucide-react';
import { apiRequest } from '../api/client';
import { AppShell } from '../components/AppShell';
import { StatusBadge, formatEventType } from '../components/StatusBadge';
import type { EmergencyEvent } from '../types';

export const HistoryPage: React.FC = () => {
  const [events, setEvents] = useState<EmergencyEvent[]>([]);
  const [statusFilter, setStatusFilter] = useState<string>('');
  const [selected, setSelected] = useState<EmergencyEvent | null>(null);

  const loadHistory = useCallback(async () => {
    const query = statusFilter ? `?status_filter=${encodeURIComponent(statusFilter)}` : '';
    const data = await apiRequest<EmergencyEvent[]>(`/emergencies${query}`);
    setEvents(data);
    if (data.length > 0 && !selected) {
      setSelected(data[0]);
    }
  }, [statusFilter, selected]);

  useEffect(() => {
    void loadHistory();
  }, [loadHistory]);

  const handleAction = async (eventId: number, action: 'resolve' | 'cancel' | 'escalate') => {
    const body =
      action === 'cancel'
        ? JSON.stringify({ reason: 'Cancelled from Emergency History' })
        : action === 'resolve'
          ? JSON.stringify({ notes: 'Marked resolved in History view' })
          : undefined;
    const updated = await apiRequest<EmergencyEvent>(`/emergencies/${eventId}/${action}`, {
      method: 'POST',
      body,
    });
    setSelected(updated);
    await loadHistory();
  };

  return (
    <AppShell
      title="Emergency History & Event Timeline"
      subtitle="Audit trail of every detected emergency, countdown outcome, and rescue response"
    >
      <div className="flex flex-wrap items-center gap-3">
        <select
          className="input-cream max-w-xs text-sm"
          value={statusFilter}
          onChange={(e) => {
            setSelected(null);
            setStatusFilter(e.target.value);
          }}
        >
          <option value="">All Statuses</option>
          <option value="pending_verification">Awaiting Verification</option>
          <option value="escalated">Escalated</option>
          <option value="resolved">Resolved</option>
          <option value="cancelled_false_alarm">Cancelled (False Alarm)</option>
        </select>
      </div>

      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 card-cream p-5 space-y-3">
          <div className="flex items-center gap-2">
            <History className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
            <h2 className="text-xl font-bold">Recorded Events ({events.length})</h2>
          </div>

          <div className="space-y-2.5 max-h-[540px] overflow-y-auto pr-1">
            {events.map((ev) => (
              <button
                key={ev.id}
                type="button"
                onClick={() => setSelected(ev)}
                className="w-full text-left p-4 rounded-xl transition-colors cursor-pointer"
                style={{
                  backgroundColor: selected?.id === ev.id ? 'rgba(189, 150, 161, 0.25)' : 'var(--cream)',
                  border: selected?.id === ev.id ? '1px solid var(--burgundy)' : '1px solid var(--border)',
                }}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-semibold text-sm" style={{ color: 'var(--burgundy)' }}>
                    #{ev.id} • {formatEventType(ev.event_type)}
                  </span>
                  <StatusBadge value={ev.status} />
                </div>
                <div className="text-xs mt-1" style={{ color: 'var(--text-secondary)' }}>
                  Confidence {(ev.confidence_score * 100).toFixed(1)}% • {new Date(ev.created_at).toLocaleString()}
                </div>
              </button>
            ))}
          </div>
        </div>

        <div className="lg:col-span-5 card-cream p-6 space-y-4">
          {selected ? (
            <>
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h2 className="text-2xl font-bold">{formatEventType(selected.event_type)}</h2>
                  <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                    Incident #{selected.id} • {selected.user_name}
                  </p>
                </div>
                <StatusBadge value={selected.status} />
              </div>

              <div className="p-3.5 rounded-xl text-xs space-y-1" style={{ backgroundColor: 'var(--cream)' }}>
                <div><strong>Severity:</strong> {selected.severity.toUpperCase()}</div>
                <div><strong>Confidence:</strong> {(selected.confidence_score * 100).toFixed(1)}%</div>
                <div><strong>Notes:</strong> {selected.notes}</div>
                {selected.cancelled_reason && <div><strong>Cancelled Reason:</strong> {selected.cancelled_reason}</div>}
                {selected.latest_location && (
                  <div>
                    <strong>GPS:</strong>{' '}
                    <a href={selected.latest_location.osm_url} target="_blank" rel="noreferrer" className="underline" style={{ color: 'var(--burgundy)' }}>
                      {selected.latest_location.latitude.toFixed(5)}, {selected.latest_location.longitude.toFixed(5)}
                    </a>
                  </div>
                )}
              </div>

              <div className="flex flex-wrap gap-2">
                {selected.status === 'pending_verification' && (
                  <>
                    <button type="button" onClick={() => void handleAction(selected.id, 'cancel')} className="btn-outline-burgundy px-3 py-1.5 text-xs cursor-pointer">
                      Cancel False Alarm
                    </button>
                    <button type="button" onClick={() => void handleAction(selected.id, 'escalate')} className="btn-burgundy px-3 py-1.5 text-xs cursor-pointer">
                      Escalate Now
                    </button>
                  </>
                )}
                {(selected.status === 'escalated' || selected.status === 'dispatched') && (
                  <button type="button" onClick={() => void handleAction(selected.id, 'resolve')} className="btn-burgundy px-3 py-1.5 text-xs cursor-pointer">
                    Mark Resolved
                  </button>
                )}
              </div>

              <div className="space-y-2">
                <h3 className="text-base font-bold">State Transition Log</h3>
                <div className="space-y-2 max-h-48 overflow-y-auto">
                  {selected.history.map((h) => (
                    <div key={h.id} className="p-2.5 rounded-lg text-xs" style={{ backgroundColor: 'var(--cream)' }}>
                      <div className="font-semibold">{h.action.replace(/_/g, ' ')} → {h.new_status}</div>
                      <div style={{ color: 'var(--text-secondary)' }}>{h.details}</div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          ) : (
            <p className="text-sm text-center py-12" style={{ color: 'var(--text-secondary)' }}>
              Select an emergency event to inspect details and state transitions.
            </p>
          )}
        </div>
      </div>
    </AppShell>
  );
};
