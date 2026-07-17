'use client';

import React, { useState } from 'react';
import SecurityAlertList from '../../components/dashboard/SecurityAlertList';
import DashboardControls from '../../components/dashboard/DashboardControls';

export default function AlertsPage() {
  const [timeRange, setTimeRange] = useState('24h');
  const [exporting, setExporting] = useState(false);

  const handleCsvExport = async () => {
    setExporting(true);
    try {
      const res = await fetch(`/api/wazuh/alerts?limit=5000&time_range=${timeRange}`);
      const data = await res.json();
      const alerts = data.value || data.alerts || data || [];
      const headers = ['ID', 'Timestamp', 'Agent', 'Level', 'Title', 'Description', 'Prediction'];
      const rows = (Array.isArray(alerts) ? alerts : []).map((a: any) => [
        a.id || '',
        a.time || a.timestamp || '',
        a.agent || a.agent_name || '',
        a.level || a.rule?.level || '',
        a.title || a.rule?.description || '',
        a.description || '',
        a.prediction || '',
      ]);
      const csv = [headers.join(','), ...rows.map(r => r.map(c => `"${String(c).replace(/"/g, '""')}"`).join(','))].join('\n');
      const blob = new Blob([csv], { type: 'text/csv' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `alerts-${new Date().toISOString().slice(0, 10)}.csv`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      console.error('CSV export failed', err);
    } finally {
      setExporting(false);
    }
  };

  return (
    <div className="alerts-page">
      <div className="page-header">
        <h1>Security Alerts</h1>
        <DashboardControls timeRange={timeRange} onTimeRangeChange={setTimeRange} />
      </div>

      <div className="alerts-content panel">
        <div className="filters-bar">
          <input type="text" placeholder="Search by agent, rule, or description..." className="search-input" />
          <div className="filter-group">
            <select className="filter-select">
              <option>All Severities</option>
              <option>Critical (12+)</option>
              <option>High (7-11)</option>
              <option>Medium (3-6)</option>
            </select>
            <button className="export-btn" onClick={handleCsvExport} disabled={exporting}>
              {exporting ? 'Exporting...' : 'CSV Export'}
            </button>
          </div>
        </div>
        
        <SecurityAlertList timeRange={timeRange} />
      </div>

      <style jsx>{`
        .alerts-page {
          animation: fadeIn 0.4s ease-out;
        }
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .page-header {
          margin-bottom: 32px;
        }
        h1 { font-size: 24px; font-weight: 800; color: var(--text); margin-bottom: 24px; }
        .panel {
          background: var(--card);
          border: 1px solid var(--panel-border);
          border-radius: 12px;
          padding: 24px;
        }
        .filters-bar {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 24px;
          gap: 20px;
        }
        .search-input {
          flex: 1;
          background: rgba(255,255,255,0.03);
          border: 1px solid var(--panel-border);
          color: var(--text);
          padding: 10px 16px;
          border-radius: 8px;
          font-size: 14px;
        }
        .filter-group { display: flex; gap: 12px; }
        .filter-select {
          background: rgba(255,255,255,0.03);
          border: 1px solid var(--panel-border);
          color: var(--text);
          padding: 0 16px;
          border-radius: 8px;
          font-size: 13px;
        }
        .export-btn {
          background: var(--card);
          border: 1px solid var(--panel-border);
          color: var(--text);
          padding: 8px 16px;
          border-radius: 8px;
          font-size: 13px;
          font-weight: 600;
          cursor: pointer;
        }
      `}</style>
    </div>
  );
}
