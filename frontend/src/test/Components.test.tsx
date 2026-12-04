import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import * as apiClient from '../api/client';
import { EmergencyCountdownModal } from '../components/EmergencyCountdownModal';
import { StatusBadge } from '../components/StatusBadge';
import { AuthProvider } from '../context/AuthContext';
import { LoginPage } from '../pages/LoginPage';
import type { EmergencyEvent } from '../types';

const samplePendingEvent: EmergencyEvent = {
  id: 42,
  user_id: 2,
  user_name: 'Alex Morgan',
  user_email: 'alex.morgan@aegispulse.dev',
  event_type: 'sudden_fall',
  severity: 'high',
  status: 'pending_verification',
  confidence_score: 0.92,
  is_false_positive: false,
  verification_deadline: new Date(Date.now() + 15000).toISOString(),
  verified_at: null,
  cancelled_reason: null,
  resolved_at: null,
  notes: 'Fall detected',
  created_at: new Date().toISOString(),
  updated_at: new Date().toISOString(),
  latest_location: null,
  notifications: [],
  history: [],
};

describe('Rescue Alert UI Components & Interactions', () => {
  it('renders EmergencyCountdownModal and handles false-alarm cancellation', async () => {
    const onUpdated = vi.fn();
    const spy = vi.spyOn(apiClient, 'apiRequest').mockResolvedValue({
      ...samplePendingEvent,
      status: 'cancelled_false_alarm',
      is_false_positive: true,
    });

    render(<EmergencyCountdownModal event={samplePendingEvent} onUpdated={onUpdated} />);

    expect(screen.getByText(/Sudden Fall Detected/i)).toBeInTheDocument();
    expect(screen.getByText(/92.0%/i)).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /I Am Safe/i }));

    await waitFor(() => {
      expect(spy).toHaveBeenCalledWith(
        '/emergencies/42/cancel',
        expect.objectContaining({ method: 'POST' }),
      );
      expect(onUpdated).toHaveBeenCalled();
    });

    spy.mockRestore();
  });

  it('quick-fills demo credentials on LoginPage', () => {
    render(
      <AuthProvider>
        <MemoryRouter>
          <LoginPage />
        </MemoryRouter>
      </AuthProvider>,
    );

    fireEvent.click(screen.getByRole('button', { name: /Admin Account/i }));
    const emailInput = screen.getByDisplayValue('admin@aegispulse.dev');
    expect(emailInput).toBeInTheDocument();
  });

  it('renders StatusBadge labels for rescue lifecycle states', () => {
    render(
      <div>
        <StatusBadge value="pending_verification" />
        <StatusBadge value="escalated" />
        <StatusBadge value="dispatched" />
        <StatusBadge value="resolved" />
      </div>,
    );

    expect(screen.getByText('Awaiting Verification')).toBeInTheDocument();
    expect(screen.getByText('Escalated')).toBeInTheDocument();
    expect(screen.getByText('Dispatched')).toBeInTheDocument();
    expect(screen.getByText('Resolved')).toBeInTheDocument();
  });
});
