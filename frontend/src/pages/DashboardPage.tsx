import React, { useCallback, useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { AlertTriangle, CarFront, CheckCircle2, MapPin, PersonStanding, RefreshCw, ShieldAlert } from 'lucide-react';
import { apiRequest } from '../api/client';
import { AppShell } from '../components/AppShell';
import { OSMMap } from '../components/OSMMap';
import { StatusBadge, formatEventType } from '../components/StatusBadge';
import type { DashboardSummary } from '../types';

const PIE_COLORS = ['#50121F', '#BD96A1', '#79676A'];

export const DashboardPage: React.FC = () => {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [actionBusy, setActionBusy] = useState<number | null>(null);

  const fetchSummary = useCallback(async () => {
    try {
      const data = await apiRequest<DashboardSummary>('/emergencies/dashboard');
      setSummary(data);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void fetchSummary();
    const timer = window.setInterval(() => void fetchSummary(), 8000);
    return () => window.clearInterval(timer);
  }, [fetchSummary]);

  const handleResolve = async (id: number) => {
    setActionBusy(id);
    try {
      await apiRequest(`/emergencies/${id}/resolve`, {
        method: 'POST',
        body: JSON.stringify({ notes: 'Resolved from Rescue Dashboard' }),
      });
      await fetchSummary();
    } finally {
      setActionBusy(null);
    }
  };

  return (
    <AppShell
      title="Rescue Monitoring Dashboard"
      subtitle="Real-time overview of detected emergencies, active alerts, and telemetry posture"
    >
      {loading && !summary ? (
        <div className="card-cream p-10 text-center text-sm" style={{ color: 'var(--text-secondary)' }}>
          Loading live telemetry and emergency metrics...
        </div>
      ) : summary ? (
        <>
          {/* KPI Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
            {[
              { label: 'Total Emergencies', value: summary.total_emergencies, icon: <ShieldAlert className="w-5 h-5" />, accent: 'var(--burgundy)' },
              { label: 'Active Emergencies', value: summary.active_emergencies, icon: <AlertTriangle className="w-5 h-5" />, accent: 'var(--danger)' },
              { label: 'Resolved', value: summary.resolved_emergencies, icon: <CheckCircle2 className="w-5 h-5" />, accent: 'var(--success)' },
              { label: 'Sudden Falls', value: summary.fall_detection_count, icon: <PersonStanding className="w-5 h-5" />, accent: 'var(--burgundy)' },
              { label: 'Road Accidents', value: summary.accident_detection_count, icon: <CarFront className="w-5 h-5" />, accent: 'var(--dusty-pink)' },
            ].map((kpi) => (
              <div key={kpi.label} className="card-cream p-5 flex items-center justify-between">
                <div>
                  <div className="text-xs font-semibold uppercase tracking-wider" style={{ color: 'var(--text-secondary)' }}>
                    {kpi.label}
                  </div>
                  <div className="font-serif-display text-3xl font-bold mt-1" style={{ color: 'var(--burgundy)' }}>
                    {kpi.value}
                  </div>
                </div>
                <div
                  className="w-11 h-11 rounded-xl flex items-center justify-center"
                  style={{ backgroundColor: 'rgba(189, 150, 161, 0.22)', color: kpi.accent }}
                >
                  {kpi.icon}
                </div>
              </div>
            ))}
          </div>

          {/* Charts + Location Row */}
          <div className="grid lg:grid-cols-12 gap-6">
            <div className="lg:col-span-7 card-cream p-6 space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-xl font-bold">Emergency Statistics Trend</h2>
                  <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                    Daily breakdown across falls, vehicle accidents, and abnormal motion • Model {summary.active_model_version}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => void fetchSummary()}
                  className="btn-outline-burgundy px-3 py-1.5 text-xs inline-flex items-center gap-1.5 cursor-pointer"
                >
                  <RefreshCw className="w-3.5 h-3.5" /> Refresh
                </button>
              </div>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={summary.daily_trend}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E3D5CA" />
                    <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#79676A' }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#79676A' }} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#FBF7F1',
                        borderColor: '#E3D5CA',
                        borderRadius: 12,
                      }}
                    />
                    <Bar dataKey="falls" name="Sudden Falls" fill="#50121F" radius={[6, 6, 0, 0]} />
                    <Bar dataKey="accidents" name="Road Accidents" fill="#BD96A1" radius={[6, 6, 0, 0]} />
                    <Bar dataKey="abnormal" name="Abnormal Motion" fill="#79676A" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="lg:col-span-5 card-cream p-6 space-y-4">
              <div>
                <h2 className="text-xl font-bold">Category Distribution</h2>
                <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                  AI classification proportions across recorded emergencies
                </p>
              </div>
              <div className="h-64 flex items-center justify-center">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={summary.category_breakdown}
                      dataKey="value"
                      nameKey="name"
                      cx="50%"
                      cy="50%"
                      innerRadius={52}
                      outerRadius={88}
                      paddingAngle={4}
                    >
                      {summary.category_breakdown.map((entry, idx) => (
                        <Cell key={entry.name} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip
                      contentStyle={{
                        backgroundColor: '#FBF7F1',
                        borderColor: '#E3D5CA',
                        borderRadius: 12,
                      }}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Live Location & Recent Alerts */}
          <div className="grid lg:grid-cols-12 gap-6">
            <div className="lg:col-span-5 card-cream p-6 space-y-4">
              <div className="flex items-center gap-2">
                <MapPin className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
                <h2 className="text-xl font-bold">Latest Location Information</h2>
              </div>
              {summary.latest_location ? (
                <>
                  <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                    {summary.latest_location.address_label} • Accuracy ±{summary.latest_location.accuracy_meters}m
                  </p>
                  <OSMMap
                    latitude={summary.latest_location.latitude}
                    longitude={summary.latest_location.longitude}
                    label={summary.latest_location.address_label}
                    height="250px"
                  />
                </>
              ) : (
                <p className="text-sm" style={{ color: 'var(--text-secondary)' }}>
                  No GPS fix recorded yet. Visit GPS Tracking to publish a fix.
                </p>
              )}
            </div>

            <div className="lg:col-span-7 card-cream p-6 space-y-4">
              <div>
                <h2 className="text-xl font-bold">Recent Emergency Alerts</h2>
                <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                  Live status stream with quick responder resolution
                </p>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-sm text-left">
                  <thead>
                    <tr className="border-b text-xs uppercase" style={{ borderColor: 'var(--border)', color: 'var(--text-secondary)' }}>
                      <th className="py-2.5 pr-3">Event</th>
                      <th className="py-2.5 pr-3">Confidence</th>
                      <th className="py-2.5 pr-3">Status</th>
                      <th className="py-2.5 pr-3">Time</th>
                      <th className="py-2.5 text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {summary.recent_alerts.map((ev) => (
                      <tr key={ev.id} className="border-b last:border-0" style={{ borderColor: 'var(--border)' }}>
                        <td className="py-3 pr-3 font-medium">
                          <div>{formatEventType(ev.event_type)}</div>
                          <div className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                            {ev.latest_location?.address_label || 'No GPS attached'}
                          </div>
                        </td>
                        <td className="py-3 pr-3">{(ev.confidence_score * 100).toFixed(1)}%</td>
                        <td className="py-3 pr-3">
                          <StatusBadge value={ev.status} />
                        </td>
                        <td className="py-3 pr-3 text-xs" style={{ color: 'var(--text-secondary)' }}>
                          {new Date(ev.created_at).toLocaleString()}
                        </td>
                        <td className="py-3 text-right">
                          {ev.status === 'escalated' || ev.status === 'dispatched' ? (
                            <button
                              type="button"
                              disabled={actionBusy === ev.id}
                              onClick={() => void handleResolve(ev.id)}
                              className="btn-dusty px-3 py-1 text-xs cursor-pointer"
                            >
                              {actionBusy === ev.id ? 'Saving...' : 'Mark Resolved'}
                            </button>
                          ) : (
                            <span className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                              —
                            </span>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </>
      ) : null}
    </AppShell>
  );
};
