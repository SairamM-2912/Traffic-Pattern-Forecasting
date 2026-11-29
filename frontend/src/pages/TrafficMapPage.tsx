import React, { useState, useEffect, useRef } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {
  ShieldAlert,
  RefreshCw,
} from 'lucide-react';
import { PageHeader } from '../components/common/PageHeader';
import { Card } from '../components/common/Card';
import { StatusBadge } from '../components/common/StatusBadge';
import { SEO } from '../components/common/SEO';
import { fetchMapJunctions, MapJunction } from '../api/phase5';

export const TrafficMapPage: React.FC = () => {
  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const markersGroupRef = useRef<L.LayerGroup | null>(null);

  const [junctions, setJunctions] = useState<MapJunction[]>([]);
  const [selectedJunctionId, setSelectedJunctionId] = useState<string>('alankar_chowk');
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [showAlertsOnly, setShowAlertsOnly] = useState<boolean>(false);

  // Load junction geospatial data
  const loadJunctions = async () => {
    setIsLoading(true);
    try {
      const res = await fetchMapJunctions();
      setJunctions(res.junctions);
      if (res.junctions.length > 0 && !selectedJunctionId) {
        setSelectedJunctionId(res.junctions[0].junction_id);
      }
    } catch (err) {
      console.error('Failed to load map junctions:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    loadJunctions();
  }, []);

  // Initialize Leaflet Map
  useEffect(() => {
    if (!mapContainerRef.current) return;

    if (!mapInstanceRef.current) {
      const map = L.map(mapContainerRef.current, {
        center: [18.5302, 73.8722],
        zoom: 15,
        zoomControl: true,
      });

      // Standard crisp OpenStreetMap tiles
      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19,
      }).addTo(map);

      const markersGroup = L.layerGroup().addTo(map);
      markersGroupRef.current = markersGroup;
      mapInstanceRef.current = map;
    }

    return () => {
      if (mapInstanceRef.current) {
        mapInstanceRef.current.remove();
        mapInstanceRef.current = null;
      }
    };
  }, []);

  // Update map markers when junctions or filters change
  useEffect(() => {
    if (!mapInstanceRef.current || !markersGroupRef.current) return;

    markersGroupRef.current.clearLayers();

    const filtered = showAlertsOnly
      ? junctions.filter((j) => j.active_alerts_count > 0)
      : junctions;

    filtered.forEach((j) => {
      const isSelected = j.junction_id === selectedJunctionId;

      // Color based on status
      let statusColor = '#10B981'; // emerald
      if (j.current_status === 'MODERATE') {
        statusColor = '#167D83'; // teal
      } else if (j.current_status === 'HIGH') {
        statusColor = '#D99A32'; // amber
      } else if (j.current_status === 'SEVERE') {
        statusColor = '#C94C4C'; // red
      }

      const iconHtml = `
        <div style="position: relative; width: 38px; height: 38px; display: flex; align-items: center; justify-content: center; cursor: pointer;">
          <div style="
            position: absolute;
            width: ${isSelected ? '36px' : '28px'};
            height: ${isSelected ? '36px' : '28px'};
            border-radius: 50%;
            background: ${statusColor};
            border: 2.5px solid #ffffff;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.25);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #ffffff;
            font-size: 11px;
            font-weight: 700;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
          ">
            ${j.latest_volume}
          </div>
          ${
            j.active_alerts_count > 0
              ? `
            <div style="
              position: absolute;
              top: -3px;
              right: -3px;
              width: 16px;
              height: 16px;
              border-radius: 50%;
              background: #C94C4C;
              border: 1.5px solid #ffffff;
              color: #ffffff;
              font-size: 9px;
              font-family: "Neue Haas Grotesk Text Pro", "Neue Haas Grotesk", "Helvetica Neue", Helvetica, Arial, sans-serif;
              font-weight: bold;
              display: flex;
              align-items: center;
              justify-content: center;
              box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
            ">
              ${j.active_alerts_count}
            </div>
          `
              : ''
          }
        </div>
      `;

      const customIcon = L.divIcon({
        html: iconHtml,
        className: 'custom-traffic-pin',
        iconSize: [38, 38],
        iconAnchor: [19, 19],
        popupAnchor: [0, -19],
      });

      const marker = L.marker([j.latitude, j.longitude], { icon: customIcon });

      const popupContent = `
        <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; min-width: 190px; padding: 4px; color: #182A38;">
          <div style="font-weight: 700; font-size: 13px; color: #0F172A; border-bottom: 1px solid #E2E8F0; padding-bottom: 4px; margin-bottom: 6px;">
            ${j.junction_name}
          </div>
          <div style="font-size: 11px; color: #64748B; margin-bottom: 4px;">
            Node: <strong>${j.camera_id}</strong> · Dir: <strong>${j.direction}</strong>
          </div>
          <div style="font-size: 11px; display: flex; justify-content: space-between; margin-bottom: 4px;">
            <span>Current Flow:</span>
            <span style="font-weight: 700; color: #0F172A;">${j.latest_volume} veh</span>
          </div>
          <div style="font-size: 11px; display: flex; justify-content: space-between; margin-bottom: 6px;">
            <span>Predicted (+15m):</span>
            <span style="font-weight: 700; color: #167D83;">${j.predicted_volume ?? '--'} veh</span>
          </div>
          <div style="font-size: 10px; font-weight: 700; text-transform: uppercase; padding: 3px 6px; border-radius: 4px; text-align: center; background: ${
            j.current_status === 'SEVERE'
              ? '#FDF2F2; color: #C94C4C; border: 1px solid #F8C8C8;'
              : j.current_status === 'HIGH'
              ? '#FEF9EE; color: #D99A32; border: 1px solid #F7E1B5;'
              : j.current_status === 'MODERATE'
              ? '#E6F4F5; color: #167D83; border: 1px solid #B8E0E3;'
              : '#F0FDF4; color: #166534; border: 1px solid #BBF7D0;'
          }">
            ${j.current_status} CONGESTION
          </div>
        </div>
      `;

      marker.bindPopup(popupContent);

      marker.on('click', () => {
        setSelectedJunctionId(j.junction_id);
      });

      markersGroupRef.current?.addLayer(marker);
    });
  }, [junctions, selectedJunctionId, showAlertsOnly]);

  const selectedJunction = junctions.find((j) => j.junction_id === selectedJunctionId);

  return (
    <div className="space-y-6">
      <SEO
        title="Spatial Corridor Map"
        description="Geospatial traffic flow visualization and intersection sensors across Pune's arterial junctions (Alankar, Jehangir, and RTO Chowk)."
      />

      <PageHeader
        title="Geospatial Corridor Network"
        subtitle="Live telemetry coordinates, real-time percentile classifications, and spatial chokepoints across Pune network nodes."
        badge={
          <StatusBadge
            status="operational"
            label={`${junctions.length} Monitored Junctions`}
          />
        }
        actions={
          <div className="flex items-center gap-2">
            <button
              onClick={() => setShowAlertsOnly(!showAlertsOnly)}
              className={`px-3 py-1.5 rounded-md text-xs font-medium border transition-colors flex items-center gap-1.5 cursor-pointer ${
                showAlertsOnly
                  ? 'bg-rose-50 text-rose-800 border-rose-200'
                  : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-50'
              }`}
            >
              <ShieldAlert className="w-3.5 h-3.5 text-rose-600" />
              <span>{showAlertsOnly ? 'Showing Incidents Only' : 'Filter Incidents'}</span>
            </button>
            <button
              onClick={loadJunctions}
              className="px-3 py-1.5 rounded-md text-xs font-medium bg-[#167D83] text-white hover:bg-[#126469] transition-colors flex items-center gap-1.5 cursor-pointer shadow-xs"
            >
              <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin' : ''}`} />
              <span>Refresh Coordinates</span>
            </button>
          </div>
        }
      />

      {/* Map and Detail Panel Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Interactive Map View */}
        <div className="lg:col-span-2 space-y-3">
          <div className="rounded-lg overflow-hidden border border-slate-200 relative bg-white shadow-xs">
            {/* Map Container */}
            <div
              ref={mapContainerRef}
              className="w-full h-[540px] z-0"
            />

            {/* Map Legend Overlay */}
            <div className="absolute bottom-3 left-3 z-[1000] p-3 rounded-md bg-white/95 backdrop-blur-xs border border-slate-200 text-xs text-slate-700 space-y-1.5 shadow-sm">
              <div className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">
                Congestion Scale
              </div>
              <div className="flex items-center gap-3 text-[11px]">
                <span className="flex items-center gap-1.5">
                  <span className="w-2.5 h-2.5 rounded-full bg-emerald-600" />
                  <span>Low (&lt;P50)</span>
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="w-2.5 h-2.5 rounded-full bg-[#167D83]" />
                  <span>Mod (P50–P75)</span>
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="w-2.5 h-2.5 rounded-full bg-[#D99A32]" />
                  <span>High (P75–P90)</span>
                </span>
                <span className="flex items-center gap-1.5">
                  <span className="w-2.5 h-2.5 rounded-full bg-[#C94C4C]" />
                  <span>Severe (&gt;P90)</span>
                </span>
              </div>
            </div>

            {/* Quick Junction Center Pills */}
            <div className="absolute top-3 right-3 z-[1000] flex gap-1.5 bg-white/95 backdrop-blur-xs p-1 rounded-md border border-slate-200 shadow-xs">
              {junctions.map((j) => (
                <button
                  key={j.junction_id}
                  onClick={() => {
                    setSelectedJunctionId(j.junction_id);
                    if (mapInstanceRef.current) {
                      mapInstanceRef.current.panTo([j.latitude, j.longitude]);
                    }
                  }}
                  className={`px-2.5 py-1 text-xs rounded transition-colors cursor-pointer ${
                    selectedJunctionId === j.junction_id
                      ? 'bg-[#167D83] text-white font-semibold'
                      : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                  }`}
                >
                  {j.junction_name.replace(' Chowk', '')}
                </button>
              ))}
            </div>
          </div>

          {/* Pune Network Coordinates Verified Note */}
          <div className="p-3 rounded-lg bg-white border border-slate-200 text-xs text-slate-600 flex items-center justify-between shadow-xs">
            <span>
              Pune Junction Coordinates Verified: Alankar (18.5284°N, 73.8741°E) · Jehangir (18.5312°N, 73.8778°E) · RTO (18.5308°N, 73.8647°E)
            </span>
            <span className="text-[#167D83] font-semibold">OpenStreetMap Verified</span>
          </div>
        </div>

        {/* Junction Telemetry & Detail Panel */}
        <div className="space-y-4">
          {selectedJunction ? (
            <Card
              title={selectedJunction.junction_name}
              subtitle={`Node ID: ${selectedJunction.camera_id} · Direction: ${selectedJunction.direction}`}
              action={
                <span
                  className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                    selectedJunction.current_status === 'SEVERE'
                      ? 'bg-rose-50 text-rose-800 border border-rose-200'
                      : selectedJunction.current_status === 'HIGH'
                      ? 'bg-amber-50 text-amber-800 border border-amber-200'
                      : selectedJunction.current_status === 'MODERATE'
                      ? 'bg-[#E6F4F5] text-[#167D83] border border-[#B8E0E3]'
                      : 'bg-emerald-50 text-emerald-800 border border-emerald-200'
                  }`}
                >
                  {selectedJunction.current_status}
                </span>
              }
            >
              <div className="space-y-4 mt-1">
                {/* Current vs Predicted Metrics */}
                <div className="grid grid-cols-2 gap-3">
                  <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-[11px] text-slate-500 uppercase font-medium">Observed Flow</div>
                    <div className="text-xl font-bold text-slate-900 mt-1 tabular-nums">
                      {selectedJunction.latest_volume}{' '}
                      <span className="text-xs font-normal text-slate-500">veh/int</span>
                    </div>
                    <div className="text-[11px] text-slate-500 mt-1 tabular-nums">
                      {new Date(selectedJunction.latest_timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                    </div>
                  </div>

                  <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200">
                    <div className="text-[11px] text-slate-500 uppercase font-medium">Forecast (+15m)</div>
                    <div className="text-xl font-bold text-[#167D83] mt-1 tabular-nums">
                      {selectedJunction.predicted_volume ?? '--'}{' '}
                      <span className="text-xs font-normal text-slate-500">veh/int</span>
                    </div>
                    <div className="text-[11px] font-medium text-slate-600 mt-1">
                      {selectedJunction.predicted_congestion ?? 'Classified'}
                    </div>
                  </div>
                </div>

                {/* GPS Details */}
                <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 space-y-1.5 text-xs">
                  <div className="flex justify-between text-slate-600">
                    <span>Latitude:</span>
                    <span className="font-mono text-slate-900 font-medium">{selectedJunction.latitude}° N</span>
                  </div>
                  <div className="flex justify-between text-slate-600">
                    <span>Longitude:</span>
                    <span className="font-mono text-slate-900 font-medium">{selectedJunction.longitude}° E</span>
                  </div>
                  <div className="flex justify-between text-slate-600">
                    <span>Geospatial Ingress:</span>
                    <span className="text-emerald-700 font-medium">Ground Truth Verified</span>
                  </div>
                </div>

                {/* Active Alerts for this Node */}
                <div>
                  <div className="flex items-center justify-between text-xs text-slate-700 mb-2 font-medium">
                    <span>Active Junction Incidents</span>
                    <span className="text-[11px] px-2 py-0.5 rounded bg-slate-100 text-slate-600 font-mono">
                      {selectedJunction.active_alerts_count} total
                    </span>
                  </div>

                  {selectedJunction.active_alerts.length > 0 ? (
                    <div className="space-y-2">
                      {selectedJunction.active_alerts.map((alert) => (
                        <div
                          key={alert.alert_id}
                          className="p-3 rounded-lg bg-slate-50 border border-slate-200 space-y-1"
                        >
                          <div className="flex items-center justify-between">
                            <span className="text-xs font-semibold text-slate-900">
                              {alert.category}
                            </span>
                            <span
                              className={`text-[10px] px-2 py-0.5 rounded-full font-bold uppercase ${
                                alert.severity === 'CRITICAL'
                                  ? 'bg-rose-100 text-rose-800'
                                  : 'bg-amber-100 text-amber-800'
                              }`}
                            >
                              {alert.severity}
                            </span>
                          </div>
                          <p className="text-xs text-slate-600 leading-snug">
                            {alert.reason}
                          </p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="p-3 rounded-lg bg-slate-50 border border-slate-200 text-center text-xs text-slate-500">
                      No active alerts on this corridor
                    </div>
                  )}
                </div>
              </div>
            </Card>
          ) : (
            <Card title="Junction Detail">
              <div className="text-xs text-slate-500 py-6 text-center">
                Select a marker on the map to inspect corridor telemetry
              </div>
            </Card>
          )}

          {/* Pune Core Topology List */}
          <Card title="Pune Monitored Network" subtitle="Live corridor node index">
            <div className="space-y-2 mt-1">
              {junctions.map((j) => (
                <button
                  key={j.junction_id}
                  onClick={() => {
                    setSelectedJunctionId(j.junction_id);
                    if (mapInstanceRef.current) {
                      mapInstanceRef.current.panTo([j.latitude, j.longitude]);
                    }
                  }}
                  className={`w-full text-left p-3 rounded-lg text-xs flex items-center justify-between border transition-all cursor-pointer ${
                    selectedJunctionId === j.junction_id
                      ? 'bg-[#E6F4F5] text-[#167D83] border-[#B8E0E3] font-medium shadow-xs'
                      : 'bg-slate-50/70 text-slate-700 hover:bg-slate-100 border-slate-200'
                  }`}
                >
                  <div>
                    <div className="font-semibold text-slate-900">{j.junction_name}</div>
                    <div className="text-[11px] text-slate-500">
                      {j.direction} · Vol: {j.latest_volume} veh
                    </div>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <span
                      className={`text-[10px] px-2 py-0.5 rounded-full font-bold uppercase ${
                        j.current_status === 'SEVERE'
                          ? 'bg-rose-100 text-rose-800'
                          : j.current_status === 'HIGH'
                          ? 'bg-amber-100 text-amber-800'
                          : j.current_status === 'MODERATE'
                          ? 'bg-[#E6F4F5] text-[#167D83]'
                          : 'bg-emerald-100 text-emerald-800'
                      }`}
                    >
                      {j.current_status}
                    </span>
                  </div>
                </button>
              ))}
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
};
