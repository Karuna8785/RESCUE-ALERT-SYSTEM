import React, { useCallback, useEffect, useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import {
  Activity,
  AlertOctagon,
  Bell,
  Brain,
  FileBarChart2,
  History,
  LayoutDashboard,
  LogOut,
  MapPin,
  Menu,
  Settings,
  Shield,
  ShieldCheck,
  UserCircle,
  Users,
  X,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import type { EmergencyEvent } from '../types';
import { EmergencyCountdownModal } from './EmergencyCountdownModal';

interface NavItem {
  to: string;
  label: string;
  icon: React.ReactNode;
  adminOnly?: boolean;
}

const NAV_ITEMS: NavItem[] = [
  { to: '/dashboard', label: 'Dashboard', icon: <LayoutDashboard className="w-4 h-4" /> },
  { to: '/sensors', label: 'Live Sensors', icon: <Activity className="w-4 h-4" /> },
  { to: '/ai-detection', label: 'AI Detection', icon: <Brain className="w-4 h-4" /> },
  { to: '/gps', label: 'GPS Tracking', icon: <MapPin className="w-4 h-4" /> },
  { to: '/contacts', label: 'Contacts', icon: <Users className="w-4 h-4" /> },
  { to: '/notifications', label: 'Notifications', icon: <Bell className="w-4 h-4" /> },
  { to: '/history', label: 'History', icon: <History className="w-4 h-4" /> },
  { to: '/reports', label: 'Analytics & Reports', icon: <FileBarChart2 className="w-4 h-4" /> },
  { to: '/admin', label: 'Admin Console', icon: <ShieldCheck className="w-4 h-4" />, adminOnly: true },
  { to: '/profile', label: 'Profile', icon: <UserCircle className="w-4 h-4" /> },
  { to: '/settings', label: 'Settings', icon: <Settings className="w-4 h-4" /> },
];

export const AppShell: React.FC<{ children: React.ReactNode; title: string; subtitle?: string }> = ({
  children,
  title,
  subtitle,
}) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [pendingEvent, setPendingEvent] = useState<EmergencyEvent | null>(null);
  const [sosBusy, setSosBusy] = useState(false);

  const checkPending = useCallback(async () => {
    if (!user) return;
    try {
      const list = await apiRequest<EmergencyEvent[]>('/emergencies?status_filter=pending_verification&limit=1');
      setPendingEvent(list.length > 0 ? list[0] : null);
    } catch {
      // ignore background poll error
    }
  }, [user]);

  useEffect(() => {
    void checkPending();
    const id = window.setInterval(() => void checkPending(), 5000);
    return () => window.clearInterval(id);
  }, [checkPending]);

  const handleManualSos = async () => {
    setSosBusy(true);
    try {
      const created = await apiRequest<EmergencyEvent>('/emergencies', {
        method: 'POST',
        body: JSON.stringify({
          event_type: 'sudden_fall',
          severity: 'critical',
          confidence_score: 1.0,
          notes: 'Manual SOS panic trigger from header',
          skip_countdown: false,
        }),
      });
      setPendingEvent(created);
    } finally {
      setSosBusy(false);
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const visibleNav = NAV_ITEMS.filter((item) => !item.adminOnly || user?.role_name === 'admin');

  return (
    <div className="min-h-screen flex" style={{ backgroundColor: 'var(--cream)' }}>
      {/* Mobile backdrop */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 lg:hidden"
          style={{ backgroundColor: 'rgba(56, 13, 23, 0.45)' }}
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Burgundy Sidebar (30% secondary palette anchor) */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-40 w-68 flex flex-col justify-between transition-transform duration-200 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}
        style={{
          backgroundColor: 'var(--burgundy)',
          color: 'var(--cream-light)',
          borderRight: '1px solid var(--burgundy-dark)',
        }}
      >
        <div>
          <div className="px-6 py-6 flex items-center justify-between border-b" style={{ borderColor: 'rgba(244, 236, 223, 0.14)' }}>
            <Link to="/dashboard" className="flex items-center gap-3">
              <div
                className="w-10 h-10 rounded-xl flex items-center justify-center"
                style={{ backgroundColor: 'var(--dusty-pink)', color: 'var(--burgundy-dark)' }}
              >
                <Shield className="w-5 h-5" />
              </div>
              <div>
                <div className="font-serif-display text-xl font-bold tracking-tight" style={{ color: 'var(--cream-light)' }}>
                  AegisPulse
                </div>
                <div className="text-[11px] uppercase tracking-widest opacity-80" style={{ color: 'var(--pink-light)' }}>
                  Rescue Intelligence
                </div>
              </div>
            </Link>
            <button
              type="button"
              onClick={() => setSidebarOpen(false)}
              className="lg:hidden p-1.5 rounded-lg"
              aria-label="Close navigation"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          <nav className="px-3 py-5 space-y-1">
            {visibleNav.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setSidebarOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                    isActive ? 'shadow-sm' : 'hover:bg-white/10'
                  }`
                }
                style={({ isActive }) =>
                  isActive
                    ? { backgroundColor: 'var(--dusty-pink)', color: 'var(--burgundy-dark)', fontWeight: 600 }
                    : { color: 'var(--cream-light)' }
                }
              >
                {item.icon}
                <span>{item.label}</span>
              </NavLink>
            ))}
          </nav>
        </div>

        <div className="p-4 border-t space-y-3" style={{ borderColor: 'rgba(244, 236, 223, 0.14)' }}>
          <div className="px-3 py-2 rounded-xl" style={{ backgroundColor: 'rgba(56, 13, 23, 0.55)' }}>
            <div className="text-xs font-semibold truncate" style={{ color: 'var(--cream-light)' }}>
              {user?.full_name}
            </div>
            <div className="text-[11px] truncate opacity-80" style={{ color: 'var(--pink-light)' }}>
              {user?.role_name.toUpperCase()} • {user?.email}
            </div>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="w-full flex items-center justify-center gap-2 py-2 px-3 rounded-xl text-xs font-semibold cursor-pointer transition-colors"
            style={{ backgroundColor: 'rgba(244, 236, 223, 0.12)', color: 'var(--cream-light)' }}
          >
            <LogOut className="w-4 h-4" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content Area (60% Cream Background) */}
      <div className="flex-1 flex flex-col min-w-0">
        <header
          className="px-6 py-4 flex flex-wrap items-center justify-between gap-4 border-b"
          style={{ backgroundColor: 'var(--cream-light)', borderColor: 'var(--border)' }}
        >
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-lg border"
              style={{ borderColor: 'var(--border)', color: 'var(--burgundy)' }}
              aria-label="Open navigation"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div>
              <h1 className="text-2xl sm:text-3xl font-bold leading-tight">{title}</h1>
              {subtitle && (
                <p className="text-xs sm:text-sm" style={{ color: 'var(--text-secondary)' }}>
                  {subtitle}
                </p>
              )}
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              type="button"
              disabled={sosBusy}
              onClick={handleManualSos}
              className="btn-burgundy px-4 py-2 text-xs sm:text-sm flex items-center gap-2 cursor-pointer"
            >
              <AlertOctagon className="w-4 h-4" />
              {sosBusy ? 'Triggering...' : 'Trigger SOS'}
            </button>
          </div>
        </header>

        <main className="flex-1 p-6 lg:p-8 max-w-7xl w-full mx-auto space-y-6">{children}</main>
      </div>

      {pendingEvent && (
        <EmergencyCountdownModal
          event={pendingEvent}
          onUpdated={(updated) => {
            if (updated.status === 'pending_verification') {
              setPendingEvent(updated);
            } else {
              setPendingEvent(null);
            }
          }}
        />
      )}
    </div>
  );
};
