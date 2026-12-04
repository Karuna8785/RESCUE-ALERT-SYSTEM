import React, { useCallback, useEffect, useState } from 'react';
import { Bell, BellRing, Check, ExternalLink } from 'lucide-react';
import { apiRequest } from '../api/client';
import { AppShell } from '../components/AppShell';
import { StatusBadge } from '../components/StatusBadge';
import type { NotificationItem } from '../types';

export const NotificationsPage: React.FC = () => {
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [permissionState, setPermissionState] = useState<string>(
    typeof Notification !== 'undefined' ? Notification.permission : 'unsupported',
  );

  const loadNotifications = useCallback(async () => {
    const data = await apiRequest<NotificationItem[]>('/notifications?limit=60');
    setNotifications(data);
  }, []);

  useEffect(() => {
    void loadNotifications();
  }, [loadNotifications]);

  const requestBrowserPermission = async () => {
    if (typeof Notification === 'undefined') return;
    const perm = await Notification.requestPermission();
    setPermissionState(perm);
    if (perm === 'granted') {
      new Notification('AegisPulse Browser Alerts Enabled', {
        body: 'Local browser rescue notifications are active.',
      });
    }
  };

  const handleAcknowledge = async (id: number) => {
    await apiRequest(`/notifications/${id}/acknowledge`, { method: 'POST' });
    await loadNotifications();
  };

  return (
    <AppShell
      title="Emergency Notifications"
      subtitle="Local alert dispatch queue, browser notifications, and GPS map links (no paid SMS gateway)"
    >
      <div className="card-cream p-5 flex flex-wrap items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ backgroundColor: 'rgba(189, 150, 161, 0.25)', color: 'var(--burgundy)' }}>
            <BellRing className="w-5 h-5" />
          </div>
          <div>
            <div className="font-semibold text-sm">Browser Notification Channel ({permissionState})</div>
            <div className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              All contact alerts are dispatched locally and logged transparently without external carrier claims.
            </div>
          </div>
        </div>
        <button type="button" onClick={() => void requestBrowserPermission()} className="btn-outline-burgundy px-4 py-2 text-xs cursor-pointer">
          Enable Browser Alerts
        </button>
      </div>

      <div className="space-y-3">
        {notifications.map((n) => (
          <div key={n.id} className="card-cream p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="space-y-1.5">
              <div className="flex flex-wrap items-center gap-2">
                <Bell className="w-4 h-4" style={{ color: 'var(--burgundy)' }} />
                <span className="font-semibold text-sm" style={{ color: 'var(--burgundy)' }}>{n.title}</span>
                <StatusBadge value={n.status} />
                <span className="text-xs px-2 py-0.5 rounded-full" style={{ backgroundColor: 'var(--cream)', color: 'var(--text-secondary)' }}>
                  {n.channel}
                </span>
              </div>
              <div className="text-xs font-medium">{n.recipient_label}</div>
              <p className="text-xs leading-relaxed" style={{ color: 'var(--text-secondary)' }}>{n.message}</p>
              <div className="text-[11px]" style={{ color: 'var(--text-secondary)' }}>
                {new Date(n.created_at).toLocaleString()}
              </div>
            </div>

            <div className="flex items-center gap-2 shrink-0">
              {n.map_link && (
                <a
                  href={n.map_link}
                  target="_blank"
                  rel="noreferrer"
                  className="btn-outline-burgundy px-3 py-1.5 text-xs inline-flex items-center gap-1"
                >
                  OSM Map <ExternalLink className="w-3 h-3" />
                </a>
              )}
              {n.status !== 'acknowledged' && (
                <button
                  type="button"
                  onClick={() => void handleAcknowledge(n.id)}
                  className="btn-burgundy px-3 py-1.5 text-xs inline-flex items-center gap-1 cursor-pointer"
                >
                  <Check className="w-3.5 h-3.5" /> Acknowledge
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </AppShell>
  );
};
