import React, { useCallback, useEffect, useState } from 'react';
import { Download, FileText, Search } from 'lucide-react';
import { apiRequest, downloadFile } from '../api/client';
import { AppShell } from '../components/AppShell';
import { StatusBadge, formatEventType } from '../components/StatusBadge';
import type { EmergencyEvent } from '../types';

export const ReportsPage: React.FC = () => {
  const [events, setEvents] = useState<EmergencyEvent[]>([]);
  const [search, setSearch] = useState('');
  const [eventType, setEventType] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');

  const buildQuery = useCallback(() => {
    const params = new URLSearchParams();
    if (search.trim()) params.set('search', search.trim());
    if (eventType) params.set('event_type', eventType);
    if (statusFilter) params.set('status_filter', statusFilter);
    if (dateFrom) params.set('date_from', dateFrom);
    if (dateTo) params.set('date_to', dateTo);
    const qs = params.toString();
    return qs ? `?${qs}` : '';
  }, [search, eventType, statusFilter, dateFrom, dateTo]);

  const loadReports = useCallback(async () => {
    const data = await apiRequest<EmergencyEvent[]>(`/reports/emergencies${buildQuery()}`);
    setEvents(data);
  }, [buildQuery]);

  useEffect(() => {
    void loadReports();
  }, [loadReports]);

  return (
    <AppShell
      title="Analytics & Incident Reports"
      subtitle="Search, filter by date or emergency category, and export CSV or PDF reports"
    >
      <div className="card-cream p-6 space-y-4">
        <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-3">
          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Search</label>
            <div className="relative">
              <Search className="w-4 h-4 absolute left-3 top-2.5" style={{ color: 'var(--text-secondary)' }} />
              <input
                type="text"
                className="input-cream text-sm pl-9"
                placeholder="Notes, user, status..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Category</label>
            <select className="input-cream text-sm" value={eventType} onChange={(e) => setEventType(e.target.value)}>
              <option value="">All Categories</option>
              <option value="sudden_fall">Sudden Fall</option>
              <option value="road_accident">Road Accident</option>
              <option value="abnormal_movement">Abnormal Movement</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Status</label>
            <select className="input-cream text-sm" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
              <option value="">All Statuses</option>
              <option value="escalated">Escalated</option>
              <option value="resolved">Resolved</option>
              <option value="cancelled_false_alarm">Cancelled (False Alarm)</option>
              <option value="pending_verification">Pending Verification</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>From Date</label>
            <input type="date" className="input-cream text-sm" value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} />
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>To Date</label>
            <input type="date" className="input-cream text-sm" value={dateTo} onChange={(e) => setDateTo(e.target.value)} />
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
          <button type="button" onClick={() => void loadReports()} className="btn-burgundy px-4 py-2 text-xs cursor-pointer">
            Apply Filters
          </button>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => void downloadFile(`/reports/export/csv${buildQuery()}`, 'aegispulse_emergency_report.csv')}
              className="btn-outline-burgundy px-4 py-2 text-xs inline-flex items-center gap-1.5 cursor-pointer"
            >
              <Download className="w-3.5 h-3.5" /> Export CSV
            </button>
            <button
              type="button"
              onClick={() => void downloadFile(`/reports/export/pdf${buildQuery()}`, 'aegispulse_emergency_report.pdf')}
              className="btn-dusty px-4 py-2 text-xs inline-flex items-center gap-1.5 cursor-pointer"
            >
              <FileText className="w-3.5 h-3.5" /> Export PDF
            </button>
          </div>
        </div>
      </div>

      <div className="card-cream p-6 overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead>
            <tr className="border-b text-xs uppercase" style={{ borderColor: 'var(--border)', color: 'var(--text-secondary)' }}>
              <th className="py-2.5 pr-3">ID</th>
              <th className="py-2.5 pr-3">User</th>
              <th className="py-2.5 pr-3">Category</th>
              <th className="py-2.5 pr-3">Severity</th>
              <th className="py-2.5 pr-3">Confidence</th>
              <th className="py-2.5 pr-3">Status</th>
              <th className="py-2.5">Created</th>
            </tr>
          </thead>
          <tbody>
            {events.map((ev) => (
              <tr key={ev.id} className="border-b last:border-0" style={{ borderColor: 'var(--border)' }}>
                <td className="py-3 pr-3 font-semibold">#{ev.id}</td>
                <td className="py-3 pr-3 text-xs">{ev.user_name}</td>
                <td className="py-3 pr-3">{formatEventType(ev.event_type)}</td>
                <td className="py-3 pr-3"><StatusBadge value={ev.severity} /></td>
                <td className="py-3 pr-3">{(ev.confidence_score * 100).toFixed(1)}%</td>
                <td className="py-3 pr-3"><StatusBadge value={ev.status} /></td>
                <td className="py-3 text-xs" style={{ color: 'var(--text-secondary)' }}>{new Date(ev.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </AppShell>
  );
};
