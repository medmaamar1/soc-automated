'use client';

import React, { useState, useEffect } from 'react';
import IncidentCard, { Incident } from './IncidentCard';
import { DataError } from '../shared/DataError';

export default function IncidentListPage() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchIncidents = async () => {
    setError(null);
    setLoading(true);
    try {
      const res = await fetch('/api/incidents');
      if (!res.ok) throw new Error('Failed to load incidents');
      const data = await res.json();
      setIncidents(Array.isArray(data) ? data : (data?.data || []));
    } catch (err) {
      setError('Failed to load incidents.');
      console.error('Failed to fetch incidents:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchIncidents();
  }, []);

  if (loading) {
    return <div style={{ padding: 32, color: '#64748b' }}>Loading incidents...</div>;
  }

  if (error) {
    return (
      <div style={{ maxWidth: 900, margin: '0 auto', padding: 32 }}>
        <DataError message={error} onRetry={fetchIncidents} />
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 900, margin: '0 auto', padding: 32 }}>
      <h2>Incident Queue</h2>
      {incidents.length === 0 ? (
        <p style={{ color: '#64748b' }}>No incidents found.</p>
      ) : (
        incidents.map((incident) => (
          <IncidentCard key={incident.alert_id} incident={incident} />
        ))
      )}
    </div>
  );
}
