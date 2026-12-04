import React, { useEffect, useRef } from 'react';
import L from 'leaflet';

interface MapMarker {
  lat: number;
  lon: number;
  label: string;
}

interface OSMMapProps {
  latitude: number;
  longitude: number;
  label?: string;
  markers?: MapMarker[];
  height?: string;
}

export const OSMMap: React.FC<OSMMapProps> = ({
  latitude,
  longitude,
  label = 'Current Monitored Location',
  markers = [],
  height = '340px',
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    if (mapRef.current) {
      mapRef.current.remove();
      mapRef.current = null;
    }

    const map = L.map(containerRef.current).setView([latitude, longitude], 14);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 19,
    }).addTo(map);

    const primaryMarker = L.circleMarker([latitude, longitude], {
      radius: 10,
      color: '#50121F',
      fillColor: '#BD96A1',
      fillOpacity: 0.9,
      weight: 3,
    }).addTo(map);
    primaryMarker.bindPopup(`<strong>${label}</strong><br/>${latitude.toFixed(5)}, ${longitude.toFixed(5)}`).openPopup();

    markers.forEach((m) => {
      L.circleMarker([m.lat, m.lon], {
        radius: 7,
        color: '#380D17',
        fillColor: '#A52D3A',
        fillOpacity: 0.85,
        weight: 2,
      })
        .addTo(map)
        .bindPopup(`<strong>${m.label}</strong><br/>${m.lat.toFixed(5)}, ${m.lon.toFixed(5)}`);
    });

    mapRef.current = map;

    return () => {
      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
      }
    };
  }, [latitude, longitude, label, markers]);

  return (
    <div className="space-y-2">
      <div ref={containerRef} style={{ height, width: '100%' }} className="overflow-hidden" />
      <div className="flex items-center justify-between text-xs" style={{ color: 'var(--text-secondary)' }}>
        <span>
          OpenStreetMap Live View ({latitude.toFixed(5)}, {longitude.toFixed(5)})
        </span>
        <a
          href={`https://www.openstreetmap.org/?mlat=${latitude}&mlon=${longitude}#map=16/${latitude}/${longitude}`}
          target="_blank"
          rel="noreferrer"
          className="underline font-medium"
          style={{ color: 'var(--burgundy)' }}
        >
          Open Full OSM Map
        </a>
      </div>
    </div>
  );
};
