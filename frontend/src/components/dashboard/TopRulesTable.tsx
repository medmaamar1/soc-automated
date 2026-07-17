'use client';

import React, { useState, useEffect } from 'react';
import { DataError } from '../shared/DataError';
import { Modal } from '../shared/Modal';

interface RuleData {
  rule: string;
  count: number;
  level: string;
}

interface TopRulesTableProps {
  data?: RuleData[];
}

interface AlertItem {
  id: string;
  level: number;
  title: string;
  description: string;
  time: string;
  agent: string;
  agent_ip: string;
  prediction: string;
}

export default function TopRulesTable({ data: incomingData }: TopRulesTableProps) {
  const data = incomingData;
  const [selectedRule, setSelectedRule] = useState<string | null>(null);
  const [ruleAlerts, setRuleAlerts] = useState<AlertItem[]>([]);
  const [alertsLoading, setAlertsLoading] = useState(false);
  const [alertsError, setAlertsError] = useState<string | null>(null);

  useEffect(() => {
    if (!selectedRule) return;
    setAlertsLoading(true);
    setAlertsError(null);
    fetch(`/api/wazuh/alerts?limit=50&min_level=3&time_range=24h&rule=${encodeURIComponent(selectedRule)}`)
      .then(r => r.ok ? r.json() : Promise.reject('Failed to load'))
      .then(data => { setRuleAlerts(data); setAlertsLoading(false); })
      .catch(err => { setAlertsError(String(err)); setAlertsLoading(false); });
  }, [selectedRule]);

  const getLevelColor = (level: string) => {
    switch (level.toLowerCase()) {
      case 'critical': return '#ef4444';
      case 'high': return '#f59e0b';
      case 'medium': return '#facc15';
      case 'low': return '#4ade80';
      default: return '#94a3b8';
    }
  };

  const getAlertLevelColor = (level: number) => {
    if (level >= 12) return '#ef4444';
    if (level >= 10) return '#f59e0b';
    if (level >= 7) return '#facc15';
    return '#4ade80';
  };

  const handleSparkClick = (rule: RuleData) => {
    const prompt = `Explain the significance of rule '${rule.rule}' (Severity: ${rule.level}, Count: ${rule.count}). What actions should a SOC analyst take?`;
    window.dispatchEvent(new CustomEvent('analyze-with-ai', { detail: { message: prompt } }));
  };

  if (!data || data.length === 0) {
    return <DataError message="No rule data available." />;
  }

  return (
    <div className="top-rules">
      <table>
        <thead>
          <tr>
            <th>Rule Name / ID</th>
            <th>Count</th>
            <th>Severity</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {data.map((rule, idx) => (
            <tr key={idx}>
              <td>
                <div className="rule-info">
                  <span className="rule-name clickable" onClick={() => setSelectedRule(rule.rule)}>{rule.rule}</span>
                </div>
              </td>
              <td><span className="count-badge">{rule.count}</span></td>
              <td><span className="sev-badge" style={{ backgroundColor: getLevelColor(rule.level) }}>{rule.level}</span></td>
              <td>
                <button
                  className="spark-btn"
                  title="Ask AI about this rule"
                  onClick={() => handleSparkClick(rule)}
                  style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}
                >
                  <svg width="16" height="16" viewBox="0 0 20 20" fill="none">
                    <path d="M10 2l1.5 5H17l-4 3 1.5 5-4-3-4 3L7 10 3 7h5.5L10 2z" stroke="#3b82f6" strokeWidth="1.5" fill="#e0f2fe" />
                  </svg>
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <Modal
        isOpen={!!selectedRule}
        onClose={() => { setSelectedRule(null); setRuleAlerts([]); }}
        title={`Alerts — ${selectedRule || ''}`}
        size="xl"
      >
        {alertsLoading ? (
          <div style={{ padding: '40px', textAlign: 'center', color: '#64748b' }}>Loading alerts...</div>
        ) : alertsError ? (
          <DataError message={alertsError} />
        ) : ruleAlerts.length === 0 ? (
          <div style={{ padding: '40px', textAlign: 'center', color: '#64748b' }}>No alerts found for this rule.</div>
        ) : (
          <table className="alert-table">
            <thead>
              <tr>
                <th>Time</th>
                <th>Level</th>
                <th>Title</th>
                <th>Agent</th>
                <th>Prediction</th>
              </tr>
            </thead>
            <tbody>
              {ruleAlerts.map((alert, i) => (
                <tr key={alert.id || i}>
                  <td style={{ whiteSpace: 'nowrap', fontSize: '12px', color: '#64748b' }}>{alert.time}</td>
                  <td>
                    <span style={{
                      display: 'inline-block', padding: '2px 8px', borderRadius: '4px',
                      fontSize: '11px', fontWeight: 700, color: 'white',
                      backgroundColor: getAlertLevelColor(alert.level)
                    }}>{alert.level}</span>
                  </td>
                  <td style={{ maxWidth: '300px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {alert.title}
                  </td>
                  <td style={{ fontSize: '13px' }}>{alert.agent}</td>
                  <td>
                    <span style={{
                      padding: '2px 8px', borderRadius: '4px', fontSize: '11px', fontWeight: 600,
                      color: alert.prediction === 'Malicious' ? '#ef4444' : '#22c55e',
                      background: alert.prediction === 'Malicious' ? '#fef2f2' : '#f0fdf4'
                    }}>{alert.prediction}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Modal>

      <style jsx>{`
        .top-rules { width: 100%; border-radius: 12px; background: #ffffff; border: 1px solid #e2e8f0; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); overflow: hidden; }
        table { width: 100%; border-collapse: collapse; text-align: left; }
        th { font-size: 11px; text-transform: uppercase; color: #64748b; padding: 12px; border-bottom: 1px solid #e2e8f0; }
        td { padding: 12px; border-bottom: 1px solid #e2e8f0; font-size: 13px; }
        tr:last-child td { border: none; }
        .rule-info { display: flex; flex-direction: column; gap: 2px; }
        .rule-name { color: var(--text); font-weight: 500; }
        .clickable { cursor: pointer; transition: color 0.15s; }
        .clickable:hover { color: #2563eb; text-decoration: underline; }
        .rule-id { font-size: 11px; color: #64748b; }
        .count-badge { font-weight: 700; color: var(--text); }
        .sev-badge { color: white; font-size: 10px; font-weight: 700; padding: 2px 8px; border-radius: 4px; text-transform: uppercase; }
        tr:hover td { background: #f8fafc; }
        .spark-btn { display: flex; align-items: center; }
        .spark-btn svg { vertical-align: middle; }

        .alert-table { width: 100%; border-collapse: collapse; }
        .alert-table th { font-size: 11px; text-transform: uppercase; color: #64748b; padding: 10px 12px; border-bottom: 2px solid #e2e8f0; text-align: left; }
        .alert-table td { padding: 10px 12px; border-bottom: 1px solid #f1f5f9; font-size: 13px; }
        .alert-table tr:hover td { background: #f8fafc; }
      `}</style>
    </div>
  );
}
