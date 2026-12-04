import React, { useCallback, useEffect, useState } from 'react';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Activity, HeartPulse, Play, Radio, Square } from 'lucide-react';
import { apiRequest } from '../api/client';
import { AppShell } from '../components/AppShell';
import { StatusBadge, formatEventType } from '../components/StatusBadge';
import type { AIPrediction, SensorReading } from '../types';

export const SensorsPage: React.FC = () => {
  const [readings, setReadings] = useState<SensorReading[]>([]);
  const [scenario, setScenario] = useState<'normal' | 'sudden_fall' | 'road_accident' | 'abnormal_movement'>('normal');
  const [includeMax30102, setIncludeMax30102] = useState(true);
  const [autoTrigger, setAutoTrigger] = useState(true);
  const [streaming, setStreaming] = useState(false);
  const [lastPrediction, setLastPrediction] = useState<AIPrediction | null>(null);
  const [customValues, setCustomValues] = useState({
    accel_x: 0.2,
    accel_y: 0.1,
    accel_z: 9.81,
    gyro_x: 2.0,
    gyro_y: -1.5,
    gyro_z: 0.8,
    heart_rate_bpm: 76,
    spo2_percent: 98.4,
  });

  const loadReadings = useCallback(async () => {
    const data = await apiRequest<SensorReading[]>('/sensors/readings?limit=30');
    setReadings(data);
  }, []);

  useEffect(() => {
    void loadReadings();
  }, [loadReadings]);

  const simulateOnce = useCallback(async () => {
    const res = await apiRequest<AIPrediction>('/sensors/simulate', {
      method: 'POST',
      body: JSON.stringify({
        scenario,
        include_max30102: includeMax30102,
        auto_trigger_emergency: autoTrigger,
      }),
    });
    setLastPrediction(res);
    await loadReadings();
  }, [scenario, includeMax30102, autoTrigger, loadReadings]);

  useEffect(() => {
    if (!streaming) return;
    const id = window.setInterval(() => {
      void simulateOnce();
    }, 3000);
    return () => window.clearInterval(id);
  }, [streaming, simulateOnce]);

  const submitCustom = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiRequest<AIPrediction>('/sensors/readings', {
      method: 'POST',
      body: JSON.stringify({
        ...customValues,
        device_id: 'MPU6050-MANUAL-01',
        source: 'configured_manual',
        heart_rate_bpm: includeMax30102 ? customValues.heart_rate_bpm : null,
        spo2_percent: includeMax30102 ? customValues.spo2_percent : null,
        auto_trigger_emergency: autoTrigger,
      }),
    });
    setLastPrediction(res);
    await loadReadings();
  };

  const chartData = [...readings].reverse().map((r, idx) => ({
    idx: `#${idx + 1}`,
    accelMag: Number(r.accel_magnitude.toFixed(2)),
    gyroMag: Number(r.gyro_magnitude.toFixed(1)),
    hr: r.heart_rate_bpm ?? 0,
  }));

  return (
    <AppShell
      title="Live IoT Sensor Monitoring"
      subtitle="MPU6050 6-axis motion kinematics & optional MAX30102 biometric stream"
    >
      {/* Controls */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 card-cream p-6 space-y-4">
          <div className="flex items-center gap-2">
            <Radio className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
            <h2 className="text-xl font-bold">MPU6050 &amp; MAX30102 Simulator</h2>
          </div>

          <div>
            <label className="block text-xs font-semibold mb-1.5" style={{ color: 'var(--text-secondary)' }}>
              Simulation Scenario
            </label>
            <select
              className="input-cream text-sm"
              value={scenario}
              onChange={(e) => setScenario(e.target.value as typeof scenario)}
            >
              <option value="normal">Normal Activity (Walking / Smooth Drive)</option>
              <option value="sudden_fall">Sudden Human Fall</option>
              <option value="road_accident">Road Accident Impact</option>
              <option value="abnormal_movement">Abnormal Movement / Tremor</option>
            </select>
          </div>

          <div className="space-y-2 text-sm">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={includeMax30102}
                onChange={(e) => setIncludeMax30102(e.target.checked)}
              />
              <span>Include MAX30102 Heart Rate &amp; SpO2 Telemetry</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={autoTrigger}
                onChange={(e) => setAutoTrigger(e.target.checked)}
              />
              <span>Auto-trigger verification countdown on AI emergency detection</span>
            </label>
          </div>

          <div className="flex gap-3 pt-1">
            <button type="button" onClick={() => void simulateOnce()} className="flex-1 btn-burgundy py-2.5 px-4 text-sm cursor-pointer">
              Send Single Reading
            </button>
            <button
              type="button"
              onClick={() => setStreaming((s) => !s)}
              className="btn-dusty py-2.5 px-4 text-sm inline-flex items-center gap-1.5 cursor-pointer"
            >
              {streaming ? <Square className="w-4 h-4" /> : <Play className="w-4 h-4" />}
              {streaming ? 'Stop Stream' : 'Live Stream'}
            </button>
          </div>

          {lastPrediction && (
            <div className="p-4 rounded-xl space-y-2" style={{ backgroundColor: 'var(--cream)', border: '1px solid var(--border)' }}>
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase" style={{ color: 'var(--text-secondary)' }}>
                  Latest AI Assessment
                </span>
                <StatusBadge value={lastPrediction.severity} />
              </div>
              <div className="text-base font-bold" style={{ color: 'var(--burgundy)' }}>
                {formatEventType(lastPrediction.predicted_label)} ({(lastPrediction.confidence_score * 100).toFixed(1)}%)
              </div>
              <div className="text-xs" style={{ color: 'var(--text-secondary)' }}>
                |a| = {lastPrediction.accel_magnitude.toFixed(2)} m/s² • |ω| = {lastPrediction.gyro_magnitude.toFixed(1)} deg/s
              </div>
            </div>
          )}
        </div>

        {/* Live Telemetry Chart */}
        <div className="lg:col-span-7 card-cream p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Activity className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
              <h2 className="text-xl font-bold">Kinematic Waveform</h2>
            </div>
            <span className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              Last {chartData.length} packets
            </span>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E3D5CA" />
                <XAxis dataKey="idx" tick={{ fontSize: 11, fill: '#79676A' }} />
                <YAxis tick={{ fontSize: 11, fill: '#79676A' }} />
                <Tooltip contentStyle={{ backgroundColor: '#FBF7F1', borderColor: '#E3D5CA', borderRadius: 12 }} />
                <Legend />
                <Line type="monotone" dataKey="accelMag" name="Accel |a| (m/s²)" stroke="#50121F" strokeWidth={2.5} dot={false} />
                <Line type="monotone" dataKey="gyroMag" name="Gyro |ω| (deg/s)" stroke="#BD96A1" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Custom Manual Reading Form */}
      <form onSubmit={submitCustom} className="card-cream p-6 space-y-4">
        <div className="flex items-center gap-2">
          <HeartPulse className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
          <h2 className="text-xl font-bold">Configurable Sensor Injection</h2>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          {(
            [
              ['accel_x', 'Accel X (m/s²)'],
              ['accel_y', 'Accel Y (m/s²)'],
              ['accel_z', 'Accel Z (m/s²)'],
              ['gyro_x', 'Gyro X (deg/s)'],
              ['gyro_y', 'Gyro Y (deg/s)'],
              ['gyro_z', 'Gyro Z (deg/s)'],
              ['heart_rate_bpm', 'Heart Rate (bpm)'],
              ['spo2_percent', 'SpO2 (%)'],
            ] as const
          ).map(([key, label]) => (
            <div key={key}>
              <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>
                {label}
              </label>
              <input
                type="number"
                step="0.1"
                className="input-cream text-sm"
                value={customValues[key]}
                onChange={(e) => setCustomValues((prev) => ({ ...prev, [key]: Number(e.target.value) }))}
              />
            </div>
          ))}
        </div>
        <button type="submit" className="btn-outline-burgundy px-5 py-2 text-sm cursor-pointer">
          Inject Custom Sensor Packet
        </button>
      </form>
    </AppShell>
  );
};
