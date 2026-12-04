import React, { useCallback, useEffect, useState } from 'react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { ShieldCheck, Users } from 'lucide-react';
import { apiRequest } from '../api/client';
import { AppShell } from '../components/AppShell';
import { StatusBadge } from '../components/StatusBadge';
import type { AdminAnalytics, AuditLogItem, EmergencyContact, RoleSummary, User } from '../types';

export const AdminPage: React.FC = () => {
  const [analytics, setAnalytics] = useState<AdminAnalytics | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [roles, setRoles] = useState<RoleSummary[]>([]);
  const [contacts, setContacts] = useState<EmergencyContact[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLogItem[]>([]);
  const [tab, setTab] = useState<'overview' | 'users' | 'roles' | 'contacts' | 'audit'>('overview');

  const loadAdmin = useCallback(async () => {
    const [a, u, r, c, logs] = await Promise.all([
      apiRequest<AdminAnalytics>('/admin/analytics'),
      apiRequest<User[]>('/admin/users'),
      apiRequest<RoleSummary[]>('/admin/roles'),
      apiRequest<EmergencyContact[]>('/admin/contacts'),
      apiRequest<AuditLogItem[]>('/admin/audit-logs?limit=60'),
    ]);
    setAnalytics(a);
    setUsers(u);
    setRoles(r);
    setContacts(c);
    setAuditLogs(logs);
  }, []);

  useEffect(() => {
    void loadAdmin();
  }, [loadAdmin]);

  const handleUserToggle = async (u: User) => {
    await apiRequest(`/admin/users/${u.id}`, {
      method: 'PATCH',
      body: JSON.stringify({ is_active: !u.is_active }),
    });
    await loadAdmin();
  };

  const handleRoleChange = async (u: User, roleName: string) => {
    await apiRequest(`/admin/users/${u.id}`, {
      method: 'PATCH',
      body: JSON.stringify({ role_name: roleName }),
    });
    await loadAdmin();
  };

  const handleTogglePermission = async (role: RoleSummary, perm: string) => {
    const next = role.permissions.includes(perm)
      ? role.permissions.filter((p) => p !== perm)
      : [...role.permissions, perm];
    await apiRequest(`/admin/roles/${role.id}/permissions`, {
      method: 'PUT',
      body: JSON.stringify({ permissions: next }),
    });
    await loadAdmin();
  };

  return (
    <AppShell
      title="Administration Console"
      subtitle="Platform analytics, user & role permissions, emergency contacts, and security audit logs"
    >
      <div className="flex flex-wrap gap-2">
        {(
          [
            ['overview', 'Analytics Overview'],
            ['users', 'User Management'],
            ['roles', 'Role Permissions'],
            ['contacts', 'All Emergency Contacts'],
            ['audit', 'Audit Logs'],
          ] as const
        ).map(([key, label]) => (
          <button
            key={key}
            type="button"
            onClick={() => setTab(key)}
            className={`px-4 py-2 rounded-xl text-xs font-semibold cursor-pointer ${
              tab === key ? 'btn-burgundy' : 'btn-outline-burgundy'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === 'overview' && analytics && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {[
              ['Total Users', analytics.total_users],
              ['Active Emergencies', analytics.active_emergencies],
              ['False Alarm Rate', `${analytics.false_alarm_rate}%`],
              ['Model Accuracy', `${(analytics.model_accuracy * 100).toFixed(1)}%`],
            ].map(([label, val]) => (
              <div key={String(label)} className="card-cream p-5">
                <div className="text-xs uppercase font-semibold" style={{ color: 'var(--text-secondary)' }}>{label}</div>
                <div className="font-serif-display text-3xl font-bold mt-1" style={{ color: 'var(--burgundy)' }}>{val}</div>
              </div>
            ))}
          </div>

          <div className="grid lg:grid-cols-2 gap-6">
            <div className="card-cream p-6 space-y-3">
              <h2 className="text-xl font-bold">Incidents by Category</h2>
              <div className="h-60">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics.events_by_type}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E3D5CA" />
                    <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#79676A' }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#79676A' }} />
                    <Tooltip contentStyle={{ backgroundColor: '#FBF7F1', borderColor: '#E3D5CA', borderRadius: 12 }} />
                    <Bar dataKey="value" fill="#50121F" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
            <div className="card-cream p-6 space-y-3">
              <h2 className="text-xl font-bold">Incidents by Status</h2>
              <div className="h-60">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics.events_by_status}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E3D5CA" />
                    <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#79676A' }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#79676A' }} />
                    <Tooltip contentStyle={{ backgroundColor: '#FBF7F1', borderColor: '#E3D5CA', borderRadius: 12 }} />
                    <Bar dataKey="value" fill="#BD96A1" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </div>
      )}

      {tab === 'users' && (
        <div className="card-cream p-6 overflow-x-auto">
          <div className="flex items-center gap-2 mb-4">
            <Users className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
            <h2 className="text-xl font-bold">Registered Accounts ({users.length})</h2>
          </div>
          <table className="w-full text-sm text-left">
            <thead>
              <tr className="border-b text-xs uppercase" style={{ borderColor: 'var(--border)', color: 'var(--text-secondary)' }}>
                <th className="py-2 pr-3">Name</th>
                <th className="py-2 pr-3">Email</th>
                <th className="py-2 pr-3">Role</th>
                <th className="py-2 pr-3">Status</th>
                <th className="py-2 text-right">Action</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id} className="border-b last:border-0" style={{ borderColor: 'var(--border)' }}>
                  <td className="py-3 pr-3 font-medium">{u.full_name}</td>
                  <td className="py-3 pr-3 text-xs">{u.email}</td>
                  <td className="py-3 pr-3">
                    <select
                      className="input-cream text-xs py-1 max-w-[130px]"
                      value={u.role_name}
                      onChange={(e) => void handleRoleChange(u, e.target.value)}
                    >
                      <option value="user">user</option>
                      <option value="responder">responder</option>
                      <option value="admin">admin</option>
                    </select>
                  </td>
                  <td className="py-3 pr-3">
                    <StatusBadge value={u.is_active ? 'resolved' : 'cancelled_false_alarm'} />
                  </td>
                  <td className="py-3 text-right">
                    <button type="button" onClick={() => void handleUserToggle(u)} className="btn-dusty px-3 py-1 text-xs cursor-pointer">
                      {u.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'roles' && (
        <div className="grid md:grid-cols-3 gap-5">
          {roles.map((r) => (
            <div key={r.id} className="card-cream p-6 space-y-3">
              <div className="flex items-center gap-2">
                <ShieldCheck className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
                <h2 className="text-xl font-bold capitalize">{r.name}</h2>
              </div>
              <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>{r.description}</p>
              <div className="space-y-1.5 pt-2">
                {['users:manage', 'contacts:manage', 'emergencies:manage', 'analytics:view', 'audit:view', 'ml:train', 'sensors:write'].map((perm) => (
                  <label key={perm} className="flex items-center gap-2 text-xs cursor-pointer">
                    <input
                      type="checkbox"
                      checked={r.permissions.includes(perm)}
                      onChange={() => void handleTogglePermission(r, perm)}
                    />
                    <span>{perm}</span>
                  </label>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === 'contacts' && (
        <div className="card-cream p-6 overflow-x-auto">
          <h2 className="text-xl font-bold mb-4">All Emergency Contacts ({contacts.length})</h2>
          <table className="w-full text-sm text-left">
            <thead>
              <tr className="border-b text-xs uppercase" style={{ borderColor: 'var(--border)', color: 'var(--text-secondary)' }}>
                <th className="py-2 pr-3">Contact</th>
                <th className="py-2 pr-3">Relationship</th>
                <th className="py-2 pr-3">Phone</th>
                <th className="py-2 pr-3">Priority</th>
                <th className="py-2">User ID</th>
              </tr>
            </thead>
            <tbody>
              {contacts.map((c) => (
                <tr key={c.id} className="border-b last:border-0" style={{ borderColor: 'var(--border)' }}>
                  <td className="py-2.5 pr-3 font-medium">{c.name}</td>
                  <td className="py-2.5 pr-3 text-xs">{c.relationship_label}</td>
                  <td className="py-2.5 pr-3 text-xs">{c.phone}</td>
                  <td className="py-2.5 pr-3">#{c.priority_order}</td>
                  <td className="py-2.5 text-xs">User #{c.user_id}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'audit' && (
        <div className="card-cream p-6 overflow-x-auto">
          <h2 className="text-xl font-bold mb-4">Security &amp; Operations Audit Trail</h2>
          <table className="w-full text-xs text-left">
            <thead>
              <tr className="border-b uppercase" style={{ borderColor: 'var(--border)', color: 'var(--text-secondary)' }}>
                <th className="py-2 pr-3">Timestamp</th>
                <th className="py-2 pr-3">Actor</th>
                <th className="py-2 pr-3">Action</th>
                <th className="py-2 pr-3">Resource</th>
                <th className="py-2">Details</th>
              </tr>
            </thead>
            <tbody>
              {auditLogs.map((log) => (
                <tr key={log.id} className="border-b last:border-0" style={{ borderColor: 'var(--border)' }}>
                  <td className="py-2 pr-3 whitespace-nowrap">{new Date(log.created_at).toLocaleString()}</td>
                  <td className="py-2 pr-3">{log.user_email}</td>
                  <td className="py-2 pr-3 font-semibold" style={{ color: 'var(--burgundy)' }}>{log.action}</td>
                  <td className="py-2 pr-3">{log.resource_type} {log.resource_id ? `#${log.resource_id}` : ''}</td>
                  <td className="py-2" style={{ color: 'var(--text-secondary)' }}>{log.details}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </AppShell>
  );
};
