'use client';

import React, { useEffect, useState } from 'react';

export interface AlertItem {
  id: string | number;
  level: number;
  title: string;
  description: string;
  time: string;
  agent?: string;
  prediction?: string;
}

interface SecurityAlertListProps {
  timeRange?: string;
}

export default function SecurityAlertList({ timeRange = '24h' }: SecurityAlertListProps) {
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [loading, setLoading] = useState(true);

  async function fetchAlerts() {
    try {
      let res;
      try {
        res = await fetch(`/api/wazuh/alerts?limit=6&time_range=${timeRange}`);
      } catch (fetchErr) {
        console.error('DEBUG: Fetch to backend failed:', fetchErr);
        setLoading(false);
        return;
      }
      if (res.ok) {
        const data = await res.json();
        setAlerts(data);
      }
    } catch (e) {
      console.error("Failed to fetch alerts", e);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchAlerts();
    const interval = setInterval(fetchAlerts, 10000);
    return () => clearInterval(interval);
  }, [timeRange]);

  const getLevelColor = (level: number) => {
    if (level >= 12) return '#ef4444';
    if (level >= 7) return '#f59e0b';
    return '#3b82f6';
  };

  if (loading && alerts.length === 0) {
    return <div style={{ padding: '20px', color: 'var(--muted)', fontSize: '14px' }}>Loading real-time alerts...</div>;
  }

  return (
    <div className="alert-list">
      {alerts.map(alert => (
        <div key={alert.id} className="alert-item">
          <div className="badge" style={{ backgroundColor: getLevelColor(alert.level) }}>
            Lvl {alert.level}
          </div>
          <div className="content">
            <div className="title">
              {alert.title}
              {alert.prediction === 'Malicious' && <span className="ml-tag">AI Detected</span>}
            </div>
            <div className="desc">{alert.description}</div>
            <div className="meta">
              <span className="agent">{alert.agent}</span> • <span className="time">{new Date(alert.time).toLocaleTimeString()}</span>
            </div>
          </div>
        </div>
      ))}
      <style jsx>{`
        .alert-list { display: flex; flex-direction: column; gap: 12px; }
        .alert-item {
          display: flex; align-items: flex-start; gap: 16px;
          padding: 14px 0; border-bottom: 1px solid var(--panel-border);
        }
        .alert-item:last-child { border: none; }
        .badge {
          color: white; font-size: 10px; font-weight: bold;
          padding: 5px 8px; border-radius: 6px; min-width: 50px; text-align: center;
          margin-top: 2px;
        }
        .content { flex: 1; display: flex; flex-direction: column; gap: 2px; }
        .title { 
          font-weight: 600; font-size: 14px; color: var(--text); 
          display: flex; align-items: center; gap: 8px;
        }
        .ml-tag {
          background: #fee2e2; color: #ef4444; font-size: 10px; 
          padding: 2px 6px; border-radius: 4px; font-weight: 700;
          text-transform: uppercase;
        }
        .desc { font-size: 13px; color: var(--muted); line-height: 1.4; }
        .meta { font-size: 11px; color: var(--muted); margin-top: 4px; opacity: 0.8; }
        .agent { font-weight: 600; color: var(--text); }
      `}</style>
    </div>
  );
}
