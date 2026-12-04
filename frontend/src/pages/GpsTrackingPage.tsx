import React, { useCallback, useEffect, useState } from 'react';
import { Compass, MapPin, Navigation } from 'lucide-react';
import { apiRequest } from '../api/client';
import { AppShell } from '../components/AppShell';
import { OSMMap } from '../components/OSMMap';
import type { LocationItem } from '../types';

export const GpsTrackingPage: React.FC = () => {
  const [history, setHistory] = useState<LocationItem[]>([]);
  const [latest, setLatest] = useState<LocationItem | null>(null);
  const [manualCoords, setManualCoords] = useState({ latitude: 37.7749, longitude: -122.4194, address_label: 'Civic Center Corridor' });
  const [statusMsg, setStatusMsg] = useState('');

  const loadLocations = useCallback(async () => {
    const [lat, hist] = await Promise.all([
      apiRequest<LocationItem | null>('/gps/latest'),
      apiRequest<LocationItem[]>('/gps/history?limit=25'),
    ]);
    setLatest(lat);
    setHistory(hist);
  }, []);

  useEffect(() => {
    void loadLocations();
  }, [loadLocations]);

  const handleBrowserGeo = () => {
    if (!('geolocation' in navigator)) {
      setStatusMsg('Browser geolocation is unavailable; use Simulated GPS or manual coordinates.');
      return;
    }
    setStatusMsg('Requesting browser GPS coordinates...');
    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        await apiRequest('/gps/update', {
          method: 'POST',
          body: JSON.stringify({
            latitude: pos.coords.latitude,
            longitude: pos.coords.longitude,
            accuracy_meters: pos.coords.accuracy || 15,
            source: 'browser_gps',
            address_label: 'Live Browser Geolocation',
          }),
        });
        setStatusMsg('Updated live browser GPS fix.');
        await loadLocations();
      },
      () => {
        setStatusMsg('Browser location permission denied or unavailable. Simulated GPS remains ready.');
      },
    );
  };

  const handleSimulateGps = async () => {
    await apiRequest('/gps/simulate', { method: 'POST' });
    setStatusMsg('Recorded new simulated GPS movement point.');
    await loadLocations();
  };

  const handleManualSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest('/gps/update', {
      method: 'POST',
      body: JSON.stringify({
        latitude: manualCoords.latitude,
        longitude: manualCoords.longitude,
        source: 'simulated_gps',
        address_label: manualCoords.address_label,
      }),
    });
    setStatusMsg('Manual coordinates saved.');
    await loadLocations();
  };

  const mapLat = latest?.latitude ?? 37.7749;
  const mapLon = latest?.longitude ?? -122.4194;

  return (
    <AppShell
      title="GPS Tracking & OpenStreetMap"
      subtitle="Browser geolocation, simulated route telemetry, and privacy-respecting coordinate history"
    >
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 card-cream p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <MapPin className="w-5 h-5" style={{ color: 'var(--burgundy)' }} />
              <h2 className="text-xl font-bold">OpenStreetMap Live Position</h2>
            </div>
            <div className="flex gap-2">
              <button type="button" onClick={handleBrowserGeo} className="btn-outline-burgundy px-3 py-1.5 text-xs inline-flex items-center gap-1.5 cursor-pointer">
                <Navigation className="w-3.5 h-3.5" /> Browser GPS
              </button>
              <button type="button" onClick={() => void handleSimulateGps()} className="btn-burgundy px-3 py-1.5 text-xs inline-flex items-center gap-1.5 cursor-pointer">
                <Compass className="w-3.5 h-3.5" /> Simulate Movement
              </button>
            </div>
          </div>

          {statusMsg && (
            <div className="px-3 py-2 rounded-xl text-xs font-medium" style={{ backgroundColor: 'var(--cream)', color: 'var(--burgundy)' }}>
              {statusMsg}
            </div>
          )}

          <OSMMap
            latitude={mapLat}
            longitude={mapLon}
            label={latest?.address_label || 'Monitored Position'}
            markers={history.slice(1, 6).map((h) => ({ lat: h.latitude, lon: h.longitude, label: h.address_label }))}
            height="360px"
          />
        </div>

        <div className="lg:col-span-5 space-y-6">
          <form onSubmit={handleManualSubmit} className="card-cream p-6 space-y-4">
            <h2 className="text-xl font-bold">Set Custom Coordinates</h2>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>
                  Latitude
                </label>
                <input
                  type="number"
                  step="0.0001"
                  className="input-cream text-sm"
                  value={manualCoords.latitude}
                  onChange={(e) => setManualCoords((p) => ({ ...p, latitude: Number(e.target.value) }))}
                />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>
                  Longitude
                </label>
                <input
                  type="number"
                  step="0.0001"
                  className="input-cream text-sm"
                  value={manualCoords.longitude}
                  onChange={(e) => setManualCoords((p) => ({ ...p, longitude: Number(e.target.value) }))}
                />
              </div>
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1" style={{ color: 'var(--text-secondary)' }}>
                Location Label
              </label>
              <input
                type="text"
                className="input-cream text-sm"
                value={manualCoords.address_label}
                onChange={(e) => setManualCoords((p) => ({ ...p, address_label: e.target.value }))}
              />
            </div>
            <button type="submit" className="w-full btn-burgundy py-2 text-sm cursor-pointer">
              Publish GPS Fix
            </button>
          </form>

          <div className="card-cream p-6 space-y-3">
            <h2 className="text-xl font-bold">Location History</h2>
            <div className="space-y-2.5 max-h-64 overflow-y-auto pr-1">
              {history.map((loc) => (
                <div key={loc.id} className="p-3 rounded-xl text-xs flex items-center justify-between" style={{ backgroundColor: 'var(--cream)' }}>
                  <div>
                    <div className="font-semibold">{loc.address_label}</div>
                    <div style={{ color: 'var(--text-secondary)' }}>
                      {loc.latitude.toFixed(5)}, {loc.longitude.toFixed(5)} • {loc.source}
                    </div>
                  </div>
                  <a href={loc.osm_url} target="_blank" rel="noreferrer" className="underline font-semibold" style={{ color: 'var(--burgundy)' }}>
                    Map
                  </a>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
};
