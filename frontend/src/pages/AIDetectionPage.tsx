import React, { useCallback, useEffect, useState } from 'react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Brain, RefreshCw, Sparkles } from 'lucide-react';
import { apiRequest } from '../api/client';
import { AppShell } from '../components/AppShell';
import { StatusBadge, formatEventType } from '../components/StatusBadge';
import type { AIModelVersion, AIPrediction, EmergencyEvent } from '../types';

export const AIDetectionPage: React.FC = () => {
  const [models, setModels] = useState<AIModelVersion[]>([]);
  const [predictions, setPredictions] = useState<EmergencyEvent[]>([]);
  const [sampleInput, setSampleInput] = useState({
    accel_x: 24.5,
    accel_y: -18.2,
    accel_z: 19.0,
    gyro_x: 220.0,
    gyro_y: -185.0,
    gyro_z: 95.0,
    heart_rate_bpm: 126,
    spo2_percent: 95.2,
  });
  const [result, setResult] = useState<AIPrediction | null>(null);
  const [training, setTraining] = useState(false);

  const loadData = useCallback(async () => {
    const [m, p] = await Promise.all([
      apiRequest<AIModelVersion[]>('/ai/models'),
      apiRequest<EmergencyEvent[]>('/ai/predictions'),
    ]);
    setModels(m);
    setPredictions(p);
  }, []);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const runInference = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiRequest<AIPrediction>('/ai/predict', {
      method: 'POST',
      body: JSON.stringify(sampleInput),
    });
    setResult(res);
  };

  const applyPreset = (preset: 'normal' | 'fall' | 'accident' | 'abnormal') => {
    if (preset === 'normal') {
      setSampleInput({ accel_x: 0.2, accel_y: -0.3, accel_z: 9.81, gyro_x: 2.1, gyro_y: -1.4, gyro_z: 0.9, heart_rate_bpm: 74, spo2_percent: 98.5 });
    } else if (preset === 'fall') {
      setSampleInput({ accel_x: 11.4, accel_y: -9.8, accel_z: 24.5, gyro_x: 215, gyro_y: -175, gyro_z: 65, heart_rate_bpm: 118, spo2_percent: 96.2 });
    } else if (preset === 'accident') {
      setSampleInput({ accel_x: 42.0, accel_y: -36.5, accel_z: 22.0, gyro_x: 340, gyro_y: -310, gyro_z: 260, heart_rate_bpm: 146, spo2_percent: 93.4 });
    } else {
      setSampleInput({ accel_x: 9.8, accel_y: -9.2, accel_z: 11.4, gyro_x: 105, gyro_y: -98, gyro_z: 88, heart_rate_bpm: 122, spo2_percent: 95.8 });
    }
  };

  const handleRetrain = async () => {
    setTraining(true);
    try {
      await apiRequest<AIModelVersion>('/ai/train', { method: 'POST' });
      await loadData();
    } finally {
      setTraining(false);
    }
  };

  const probChart = result
    ? Object.entries(result.probabilities).map(([name, prob]) => ({
        name: formatEventType(name),
        probability: Number((prob * 100).toFixed(1)),
      }))
    : [];

  return (
    <AppShell
      title="AI Emergency Detection Engine"
      subtitle="Local Scikit-learn RandomForest pipeline with confidence calibration and false-positive suppression"
    >
      <div className="grid lg:grid-cols-12 gap-6">
        <form onSubmit={runInference} className="lg:col-span-6 card-cream p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Brain className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
              <h2 className="text-xl font-bold">Real-Time Classification Workbench</h2>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {(['normal', 'fall', 'accident', 'abnormal'] as const).map((p) => (
                <button
                  key={p}
                  type="button"
                  onClick={() => applyPreset(p)}
                  className="px-2.5 py-1 rounded-lg text-xs font-semibold btn-dusty capitalize cursor-pointer"
                >
                  {p}
                </button>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {Object.entries(sampleInput).map(([key, val]) => (
              <div key={key}>
                <label className="block text-[11px] font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>
                  {key}
                </label>
                <input
                  type="number"
                  step="0.1"
                  className="input-cream text-sm"
                  value={val}
                  onChange={(e) => setSampleInput((prev) => ({ ...prev, [key]: Number(e.target.value) }))}
                />
              </div>
            ))}
          </div>

          <button type="submit" className="btn-burgundy px-5 py-2.5 text-sm inline-flex items-center gap-2 cursor-pointer">
            <Sparkles className="w-4 h-4" /> Run Local AI Inference
          </button>
        </form>

        <div className="lg:col-span-6 card-cream p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold">Classification Output</h2>
            {result && <StatusBadge value={result.severity} />}
          </div>
          {result ? (
            <>
              <div className="p-4 rounded-xl flex items-center justify-between" style={{ backgroundColor: 'var(--cream)' }}>
                <div>
                  <div className="text-xs uppercase font-semibold" style={{ color: 'var(--text-secondary)' }}>
                    Predicted Class
                  </div>
                  <div className="font-serif-display text-2xl font-bold" style={{ color: 'var(--burgundy)' }}>
                    {formatEventType(result.predicted_label)}
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-xs uppercase font-semibold" style={{ color: 'var(--text-secondary)' }}>
                    Confidence
                  </div>
                  <div className="text-2xl font-bold" style={{ color: 'var(--burgundy)' }}>
                    {(result.confidence_score * 100).toFixed(1)}%
                  </div>
                </div>
              </div>
              <div className="h-44">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={probChart}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#E3D5CA" />
                    <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#79676A' }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#79676A' }} />
                    <Tooltip contentStyle={{ backgroundColor: '#FBF7F1', borderColor: '#E3D5CA', borderRadius: 12 }} />
                    <Bar dataKey="probability" name="Probability (%)" fill="#50121F" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </>
          ) : (
            <p className="text-sm py-12 text-center" style={{ color: 'var(--text-secondary)' }}>
              Run local AI inference to inspect class probabilities, kinematic magnitude, and false-positive checks.
            </p>
          )}
        </div>
      </div>

      {/* Model Versions */}
      <div className="card-cream p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold">Local Model Registry</h2>
            <p className="text-xs" style={{ color: 'var(--text-secondary)' }}>
              Trained offline with Scikit-learn &amp; persisted via Joblib
            </p>
          </div>
          <button
            type="button"
            disabled={training}
            onClick={() => void handleRetrain()}
            className="btn-outline-burgundy px-4 py-2 text-xs inline-flex items-center gap-1.5 cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            {training ? 'Training Model...' : 'Retrain Local Model'}
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead>
              <tr className="border-b text-xs uppercase" style={{ borderColor: 'var(--border)', color: 'var(--text-secondary)' }}>
                <th className="py-2.5 pr-3">Version</th>
                <th className="py-2.5 pr-3">Algorithm</th>
                <th className="py-2.5 pr-3">Accuracy</th>
                <th className="py-2.5 pr-3">F1 Score</th>
                <th className="py-2.5 pr-3">Samples</th>
                <th className="py-2.5">Status</th>
              </tr>
            </thead>
            <tbody>
              {models.map((m) => (
                <tr key={m.id} className="border-b last:border-0" style={{ borderColor: 'var(--border)' }}>
                  <td className="py-3 pr-3 font-semibold">{m.version_tag}</td>
                  <td className="py-3 pr-3 text-xs">{m.algorithm}</td>
                  <td className="py-3 pr-3">{(m.accuracy * 100).toFixed(2)}%</td>
                  <td className="py-3 pr-3">{(m.f1_score * 100).toFixed(2)}%</td>
                  <td className="py-3 pr-3">{m.training_samples}</td>
                  <td className="py-3">
                    <StatusBadge value={m.is_active ? 'resolved' : 'cancelled_false_alarm'} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Prediction History */}
      <div className="card-cream p-6 space-y-3">
        <h2 className="text-xl font-bold">Prediction &amp; False-Positive History</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm text-left">
            <thead>
              <tr className="border-b text-xs uppercase" style={{ borderColor: 'var(--border)', color: 'var(--text-secondary)' }}>
                <th className="py-2 pr-3">Prediction</th>
                <th className="py-2 pr-3">Confidence</th>
                <th className="py-2 pr-3">Outcome</th>
                <th className="py-2">Timestamp</th>
              </tr>
            </thead>
            <tbody>
              {predictions.slice(0, 10).map((ev) => (
                <tr key={ev.id} className="border-b last:border-0" style={{ borderColor: 'var(--border)' }}>
                  <td className="py-2.5 pr-3 font-medium">{formatEventType(ev.event_type)}</td>
                  <td className="py-2.5 pr-3">{(ev.confidence_score * 100).toFixed(1)}%</td>
                  <td className="py-2.5 pr-3">
                    <StatusBadge value={ev.status} />
                  </td>
                  <td className="py-2.5 text-xs" style={{ color: 'var(--text-secondary)' }}>
                    {new Date(ev.created_at).toLocaleString()}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </AppShell>
  );
};
