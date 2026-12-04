import React, { useCallback, useEffect, useState } from 'react';
import { Phone, Plus, Trash2, Users } from 'lucide-react';
import { apiRequest } from '../api/client';
import { AppShell } from '../components/AppShell';
import type { EmergencyContact } from '../types';

export const ContactsPage: React.FC = () => {
  const [contacts, setContacts] = useState<EmergencyContact[]>([]);
  const [form, setForm] = useState({
    name: '',
    relationship_label: 'Family',
    phone: '',
    email: '',
    priority_order: 1,
    notify_on_fall: true,
    notify_on_accident: true,
    notify_on_abnormal: true,
  });

  const loadContacts = useCallback(async () => {
    const data = await apiRequest<EmergencyContact[]>('/contacts');
    setContacts(data);
  }, []);

  useEffect(() => {
    void loadContacts();
  }, [loadContacts]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest('/contacts', {
      method: 'POST',
      body: JSON.stringify(form),
    });
    setForm({
      name: '',
      relationship_label: 'Family',
      phone: '',
      email: '',
      priority_order: 1,
      notify_on_fall: true,
      notify_on_accident: true,
      notify_on_abnormal: true,
    });
    await loadContacts();
  };

  const handleToggleActive = async (contact: EmergencyContact) => {
    await apiRequest(`/contacts/${contact.id}`, {
      method: 'PUT',
      body: JSON.stringify({ is_active: !contact.is_active }),
    });
    await loadContacts();
  };

  const handleDelete = async (id: number) => {
    await apiRequest(`/contacts/${id}`, { method: 'DELETE' });
    await loadContacts();
  };

  return (
    <AppShell
      title="Emergency Contacts"
      subtitle="Configure prioritized contacts who receive local rescue alerts and OpenStreetMap links"
    >
      <div className="grid lg:grid-cols-12 gap-6">
        <form onSubmit={handleCreate} className="lg:col-span-4 card-cream p-6 space-y-4">
          <div className="flex items-center gap-2">
            <Plus className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
            <h2 className="text-xl font-bold">Add Contact</h2>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Full Name</label>
            <input type="text" required className="input-cream text-sm" value={form.name} onChange={(e) => setForm((p) => ({ ...p, name: e.target.value }))} />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Relationship</label>
            <input type="text" required className="input-cream text-sm" value={form.relationship_label} onChange={(e) => setForm((p) => ({ ...p, relationship_label: e.target.value }))} />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Phone</label>
            <input type="tel" required className="input-cream text-sm" value={form.phone} onChange={(e) => setForm((p) => ({ ...p, phone: e.target.value }))} />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Email</label>
            <input type="email" className="input-cream text-sm" value={form.email} onChange={(e) => setForm((p) => ({ ...p, email: e.target.value }))} />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>Priority (1 = highest)</label>
            <input type="number" min={1} max={10} className="input-cream text-sm" value={form.priority_order} onChange={(e) => setForm((p) => ({ ...p, priority_order: Number(e.target.value) }))} />
          </div>
          <div className="space-y-1.5 text-xs">
            <label className="flex items-center gap-2"><input type="checkbox" checked={form.notify_on_fall} onChange={(e) => setForm((p) => ({ ...p, notify_on_fall: e.target.checked }))} /> Notify on Sudden Fall</label>
            <label className="flex items-center gap-2"><input type="checkbox" checked={form.notify_on_accident} onChange={(e) => setForm((p) => ({ ...p, notify_on_accident: e.target.checked }))} /> Notify on Road Accident</label>
            <label className="flex items-center gap-2"><input type="checkbox" checked={form.notify_on_abnormal} onChange={(e) => setForm((p) => ({ ...p, notify_on_abnormal: e.target.checked }))} /> Notify on Abnormal Movement</label>
          </div>
          <button type="submit" className="w-full btn-burgundy py-2.5 text-sm cursor-pointer">
            Save Emergency Contact
          </button>
        </form>

        <div className="lg:col-span-8 card-cream p-6 space-y-4">
          <div className="flex items-center gap-2">
            <Users className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
            <h2 className="text-xl font-bold">Configured Rescue Circle ({contacts.length})</h2>
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            {contacts.map((c) => (
              <div key={c.id} className="p-4 rounded-xl space-y-2.5" style={{ backgroundColor: 'var(--cream)', border: '1px solid var(--border)' }}>
                <div className="flex items-start justify-between">
                  <div>
                    <div className="font-semibold text-base" style={{ color: 'var(--burgundy)' }}>{c.name}</div>
                    <div className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                      {c.relationship_label} • Priority #{c.priority_order}
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => void handleDelete(c.id)}
                    className="p-1.5 rounded-lg hover:bg-black/5 cursor-pointer"
                    style={{ color: 'var(--danger)' }}
                    aria-label={`Delete ${c.name}`}
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>

                <div className="text-xs flex items-center gap-1.5">
                  <Phone className="w-3.5 h-3.5" style={{ color: 'var(--burgundy)' }} />
                  <span>{c.phone}</span>
                  {c.email && <span style={{ color: 'var(--text-secondary)' }}>• {c.email}</span>}
                </div>

                <div className="flex items-center justify-between pt-1">
                  <span className="text-[11px]" style={{ color: 'var(--text-secondary)' }}>
                    {[c.notify_on_fall && 'Fall', c.notify_on_accident && 'Accident', c.notify_on_abnormal && 'Abnormal']
                      .filter(Boolean)
                      .join(' · ')}
                  </span>
                  <button
                    type="button"
                    onClick={() => void handleToggleActive(c)}
                    className="px-2.5 py-1 rounded-lg text-xs font-semibold cursor-pointer"
                    style={{
                      backgroundColor: c.is_active ? 'rgba(82, 118, 93, 0.16)' : 'rgba(121, 103, 106, 0.15)',
                      color: c.is_active ? '#3F5E48' : '#5B4D4F',
                    }}
                  >
                    {c.is_active ? 'Active' : 'Paused'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </AppShell>
  );
};
