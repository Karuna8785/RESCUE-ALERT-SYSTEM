import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import { AuthProvider } from '../context/AuthContext';
import { LandingPage } from '../pages/LandingPage';
import { LoginPage } from '../pages/LoginPage';
import { RegisterPage } from '../pages/RegisterPage';
import { StatusBadge, formatEventType } from '../components/StatusBadge';

vi.mock('recharts', () => ({
  ResponsiveContainer: ({ children }: { children: React.ReactNode }) => <div>{children}</div>,
  BarChart: ({ children }: { children: React.ReactNode }) => <div>{children}</div>,
  LineChart: ({ children }: { children: React.ReactNode }) => <div>{children}</div>,
  PieChart: ({ children }: { children: React.ReactNode }) => <div>{children}</div>,
  Bar: () => null,
  Line: () => null,
  Pie: () => null,
  Cell: () => null,
  XAxis: () => null,
  YAxis: () => null,
  CartesianGrid: () => null,
  Tooltip: () => null,
  Legend: () => null,
}));

describe('AegisPulse Frontend Components & Pages', () => {
  it('renders LandingPage with design system branding and actions', () => {
    render(
      <AuthProvider>
        <MemoryRouter>
          <LandingPage />
        </MemoryRouter>
      </AuthProvider>,
    );
    expect(screen.getAllByText(/AegisPulse/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/Automatic Emergency Detection/i)).toBeInTheDocument();
    expect(screen.getByText(/No external API keys required/i)).toBeInTheDocument();
  });

  it('renders LoginPage with quick-fill local accounts and form inputs', () => {
    render(
      <AuthProvider>
        <MemoryRouter>
          <LoginPage />
        </MemoryRouter>
      </AuthProvider>,
    );
    expect(screen.getByText(/Welcome Back/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Sign In/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Standard User/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Admin Account/i })).toBeInTheDocument();
  });

  it('renders RegisterPage with required enrollment fields', () => {
    render(
      <AuthProvider>
        <MemoryRouter>
          <RegisterPage />
        </MemoryRouter>
      </AuthProvider>,
    );
    expect(screen.getByText(/Create Protected Account/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Create Account/i })).toBeInTheDocument();
  });

  it('formats status badges and event types accurately', () => {
    expect(formatEventType('road_accident')).toBe('Road Accident');
    expect(formatEventType('sudden_fall')).toBe('Sudden Fall');
    render(<StatusBadge value="cancelled_false_alarm" />);
    expect(screen.getByText('Cancelled (False Alarm)')).toBeInTheDocument();
  });
});
