import React from 'react';

const STATUS_STYLES: Record<string, { bg: string; text: string; label: string }> = {
  pending_verification: { bg: 'rgba(177, 122, 53, 0.16)', text: '#8C5E22', label: 'Awaiting Verification' },
  escalated: { bg: 'rgba(165, 45, 58, 0.14)', text: '#A52D3A', label: 'Escalated' },
  dispatched: { bg: 'rgba(80, 18, 31, 0.14)', text: '#50121F', label: 'Dispatched' },
  resolved: { bg: 'rgba(82, 118, 93, 0.16)', text: '#3F5E48', label: 'Resolved' },
  cancelled_false_alarm: { bg: 'rgba(121, 103, 106, 0.15)', text: '#5B4D4F', label: 'Cancelled (False Alarm)' },
  critical: { bg: 'rgba(165, 45, 58, 0.16)', text: '#A52D3A', label: 'Critical' },
  high: { bg: 'rgba(80, 18, 31, 0.14)', text: '#50121F', label: 'High' },
  medium: { bg: 'rgba(177, 122, 53, 0.15)', text: '#8C5E22', label: 'Medium' },
  low: { bg: 'rgba(82, 118, 93, 0.14)', text: '#3F5E48', label: 'Low' },
  sent_local: { bg: 'rgba(189, 150, 161, 0.25)', text: '#50121F', label: 'Sent Locally' },
  acknowledged: { bg: 'rgba(82, 118, 93, 0.16)', text: '#3F5E48', label: 'Acknowledged' },
};

export const StatusBadge: React.FC<{ value: string }> = ({ value }) => {
  const style = STATUS_STYLES[value] || {
    bg: 'rgba(189, 150, 161, 0.2)',
    text: '#50121F',
    label: value.replace(/_/g, ' '),
  };
  return (
    <span
      className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold tracking-wide capitalize"
      style={{ backgroundColor: style.bg, color: style.text }}
    >
      {style.label}
    </span>
  );
};

export function formatEventType(eventType: string): string {
  return eventType
    .split('_')
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(' ');
}
