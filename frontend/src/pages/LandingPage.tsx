import React from 'react';
import { Link } from 'react-router-dom';
import { Activity, ArrowRight, BellRing, Brain, MapPin, Shield, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const LandingPage: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="min-h-screen flex flex-col" style={{ backgroundColor: 'var(--cream)' }}>
      {/* Top Navigation */}
      <header
        className="px-6 lg:px-12 py-5 flex items-center justify-between border-b"
        style={{ backgroundColor: 'var(--cream-light)', borderColor: 'var(--border)' }}
      >
        <div className="flex items-center gap-3">
          <div
            className="w-10 h-10 rounded-xl flex items-center justify-center"
            style={{ backgroundColor: 'var(--burgundy)', color: 'var(--cream-light)' }}
          >
            <Shield className="w-5 h-5" />
          </div>
          <div>
            <span className="font-serif-display text-2xl font-bold" style={{ color: 'var(--burgundy)' }}>
              AegisPulse
            </span>
          </div>
        </div>
        <div className="flex items-center gap-3">
          {user ? (
            <Link to="/dashboard" className="btn-burgundy px-5 py-2.5 text-sm inline-flex items-center gap-2">
              Open Rescue Console <ArrowRight className="w-4 h-4" />
            </Link>
          ) : (
            <>
              <Link to="/login" className="btn-outline-burgundy px-4 py-2 text-sm">
                Sign In
              </Link>
              <Link to="/register" className="btn-burgundy px-5 py-2 text-sm">
                Create Account
              </Link>
            </>
          )}
        </div>
      </header>

      {/* Hero Section */}
      <main className="flex-1">
        <section className="max-w-7xl mx-auto px-6 lg:px-12 py-16 lg:py-24 grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-7 space-y-6">
            <span
              className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-semibold uppercase tracking-widest"
              style={{ backgroundColor: 'var(--pink-light)', color: 'var(--burgundy-dark)' }}
            >
              Local-First AI Safety Telemetry
            </span>
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold leading-tight">
              Automatic Emergency Detection &amp; Smart Rescue Intelligence
            </h1>
            <p className="text-base sm:text-lg leading-relaxed max-w-2xl" style={{ color: 'var(--text-secondary)' }}>
              AegisPulse continuously analyzes 6-axis MPU6050 motion kinematics and optional MAX30102 biometrics using
              on-premise Scikit-learn models to detect road accidents, sudden falls, and abnormal movement—activating
              timed verification, live OpenStreetMap location sharing, and instant rescue alerts with zero external API keys.
            </p>
            <div className="flex flex-wrap gap-4 pt-2">
              <Link to={user ? '/dashboard' : '/register'} className="btn-burgundy px-6 py-3 text-sm inline-flex items-center gap-2">
                Launch Monitoring System <ArrowRight className="w-4 h-4" />
              </Link>
              <Link to="/login" className="btn-outline-burgundy px-6 py-3 text-sm">
                Demo Operator Login
              </Link>
            </div>
          </div>

          <div className="lg:col-span-5">
            <div
              className="p-8 rounded-2xl shadow-lg space-y-5"
              style={{ backgroundColor: 'var(--burgundy)', color: 'var(--cream-light)' }}
            >
              <div className="flex items-center justify-between">
                <span className="text-xs uppercase tracking-widest" style={{ color: 'var(--pink-light)' }}>
                  Autonomous Pipeline
                </span>
                <span
                  className="px-2.5 py-1 rounded-full text-xs font-semibold"
                  style={{ backgroundColor: 'var(--dusty-pink)', color: 'var(--burgundy-dark)' }}
                >
                  100% Local AI
                </span>
              </div>
              <h2 className="text-2xl font-bold" style={{ color: 'var(--cream-light)' }}>
                Zero-Delay Escalation Architecture
              </h2>
              <div className="space-y-4 text-sm">
                {[
                  ['01. Edge Sensor Stream', 'MPU6050 accelerometer, gyroscope & MAX30102 pulse telemetry'],
                  ['02. Scikit-learn Classification', '15 kinematic features with confidence & false-positive filter'],
                  ['03. Non-Blocking Countdown', '15s user verification that auto-escalates when unresponsive'],
                  ['04. OpenStreetMap Rescue Dispatch', 'Privacy-aware GPS pin & local alert dispatch to contacts'],
                ].map(([heading, desc]) => (
                  <div
                    key={heading}
                    className="p-3.5 rounded-xl"
                    style={{ backgroundColor: 'rgba(251, 247, 241, 0.08)', border: '1px solid rgba(216, 186, 194, 0.2)' }}
                  >
                    <div className="font-semibold" style={{ color: 'var(--pink-light)' }}>
                      {heading}
                    </div>
                    <div className="text-xs mt-0.5 opacity-90">{desc}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>

        {/* Capabilities Grid */}
        <section className="max-w-7xl mx-auto px-6 lg:px-12 pb-20">
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {[
              {
                icon: <Brain className="w-5 h-5" />,
                title: 'Local ML Detection',
                desc: 'Trained RandomForest pipeline distinguishes road impacts, falls, tremors, and daily motion.',
              },
              {
                icon: <Activity className="w-5 h-5" />,
                title: 'IoT Sensor Telemetry',
                desc: 'Real-time MPU6050 & MAX30102 simulator with configurable scenarios and live waveform charts.',
              },
              {
                icon: <MapPin className="w-5 h-5" />,
                title: 'OpenStreetMap GPS',
                desc: 'Browser geolocation & simulated GPS routes rendered on Leaflet OpenStreetMap with privacy modes.',
              },
              {
                icon: <BellRing className="w-5 h-5" />,
                title: 'Smart Rescue Alerts',
                desc: 'Priority contact dispatch, browser notifications, audit logging, and CSV/PDF incident exports.',
              },
            ].map((card) => (
              <div key={card.title} className="card-cream p-6 space-y-3">
                <div
                  className="w-10 h-10 rounded-xl flex items-center justify-center"
                  style={{ backgroundColor: 'rgba(189, 150, 161, 0.25)', color: 'var(--burgundy)' }}
                >
                  {card.icon}
                </div>
                <h3 className="text-xl font-bold">{card.title}</h3>
                <p className="text-sm leading-relaxed" style={{ color: 'var(--text-secondary)' }}>
                  {card.desc}
                </p>
              </div>
            ))}
          </div>
        </section>
      </main>

      <footer
        className="px-6 lg:px-12 py-6 border-t flex flex-wrap items-center justify-between gap-4 text-xs"
        style={{ backgroundColor: 'var(--cream-light)', borderColor: 'var(--border)', color: 'var(--text-secondary)' }}
      >
        <div className="flex items-center gap-2">
          <ShieldCheck className="w-4 h-4" style={{ color: 'var(--burgundy)' }} />
          <span>AegisPulse Smart Rescue Platform — Local-First Architecture</span>
        </div>
        <span>No external API keys required</span>
      </footer>
    </div>
  );
};
