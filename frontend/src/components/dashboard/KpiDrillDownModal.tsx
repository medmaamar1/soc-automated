'use client';

import React, { useEffect, useState, useCallback } from 'react';
import { Modal } from '../shared/Modal';

interface Alert {
  id: string;
  level: number;
  title: string;
  description: string;
  time: string;
  agent: string;
  agent_ip: string;
  prediction: string;
  rag_triggered: boolean;
}

interface Agent {
  id: string;
  name: string;
  ip: string;
  status: string;
  os?: { name?: string; platform?: string; version?: string };
  lastKeepAlive?: string;
}

interface MttrData {
  mttr_seconds: number;
  mttr_display: string;
  method: string;
  alerts_analyzed: number;
  rule_groups_analyzed: number;
  error?: string;
}

type KpiType = 'total_alerts' | 'critical_alerts' | 'ai_detections' | 'active_agents' | 'events_processed' | 'mttr';

interface KpiDrillDownProps {
  kpiType: KpiType;
  kpiTitle: string;
  kpiValue: string | number;
  timeRange: string;
  onClose: () => void;
}

function formatTime(ts: string): string {
  try {
    const d = new Date(ts);
    return d.toLocaleString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit', second: '2-digit' });
  } catch {
    return ts;
  }
}

function kpiColor(type: KpiType): string {
  switch (type) {
    case 'critical_alerts': return '#ef4444';
    case 'ai_detections': return '#f59e0b';
    case 'active_agents': return '#3b82f6';
    case 'events_processed': return '#10b981';
    case 'mttr': return '#10b981';
    default: return '#64748b';
  }
}

function kpiGradient(type: KpiType): string {
  switch (type) {
    case 'critical_alerts': return 'linear-gradient(135deg, #fef2f2, #fff)';
    case 'ai_detections': return 'linear-gradient(135deg, #fffbeb, #fff)';
    case 'active_agents': return 'linear-gradient(135deg, #eff6ff, #fff)';
    case 'events_processed': return 'linear-gradient(135deg, #f0fdf4, #fff)';
    case 'mttr': return 'linear-gradient(135deg, #f0fdf4, #fff)';
    default: return 'linear-gradient(135deg, #f8fafc, #fff)';
  }
}

const SELECTION_STORAGE_KEY = 'kpi_drill_selected_ids';

export default function KpiDrillDownModal({ kpiType, kpiTitle, kpiValue, timeRange, onClose }: KpiDrillDownProps) {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [mttrData, setMttrData] = useState<MttrData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [animateIn, setAnimateIn] = useState(false);

  const color = kpiColor(kpiType);
  const gradient = kpiGradient(kpiType);

  const isSelectable = kpiType === 'total_alerts' || kpiType === 'critical_alerts' || kpiType === 'ai_detections' || kpiType === 'active_agents';

  useEffect(() => {
    requestAnimationFrame(() => setAnimateIn(true));
  }, []);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError(null);
      try {
        switch (kpiType) {
          case 'total_alerts': {
            const res = await fetch(`/api/wazuh/alerts?limit=50&time_range=${timeRange}`);
            if (res.ok) { const d = await res.json(); setAlerts(Array.isArray(d) ? d : []); }
            else { setError('Failed to fetch alerts'); }
            break;
          }
          case 'critical_alerts': {
            const res = await fetch(`/api/wazuh/alerts?limit=50&min_level=12&time_range=${timeRange}`);
            if (res.ok) { const d = await res.json(); setAlerts(Array.isArray(d) ? d : []); }
            else { setError('Failed to fetch critical alerts'); }
            break;
          }
          case 'ai_detections': {
            const res = await fetch(`/api/wazuh/alerts?limit=100&time_range=${timeRange}`);
            if (res.ok) { const d = await res.json(); setAlerts((Array.isArray(d) ? d : []).filter((a: Alert) => a.prediction === 'Malicious')); }
            else { setError('Failed to fetch AI detections'); }
            break;
          }
          case 'active_agents': {
            const res = await fetch('/api/wazuh/agents');
            if (res.ok) {
              const d = await res.json();
              const items = Array.isArray(d) ? d : (d.affected_items || []);
              setAgents(items);
            } else { setError('Failed to fetch agents'); }
            break;
          }
          case 'mttr': {
            const res = await fetch(`/api/wazuh/stats/mttr?time_range=${timeRange}`);
            if (res.ok) { const d = await res.json(); setMttrData(d); }
            else { setError('Failed to fetch MTTR data'); }
            break;
          }
          case 'events_processed':
            break;
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [kpiType, timeRange]);

  const toggleSelect = useCallback((id: string) => {
    setSelectedIds(prev => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id); else next.add(id);
      return next;
    });
  }, []);

  const toggleSelectAll = useCallback(() => {
    const items = kpiType === 'active_agents' ? agents : alerts;
    if (selectedIds.size === items.length) {
      setSelectedIds(new Set());
    } else {
      setSelectedIds(new Set(items.map(i => i.id)));
    }
  }, [alerts, agents, kpiType, selectedIds]);

  const selectedCount = selectedIds.size;
  const totalCount = kpiType === 'active_agents' ? agents.length : alerts.length;

  const handleExplainWithAI = () => {
    const items = kpiType === 'active_agents' ? agents : alerts;
    const sendItems = selectedCount > 0 ? items.filter(i => selectedIds.has(i.id)) : items;
    const label = kpiType === 'active_agents' ? 'agents' : 'alerts';

    let prompt = '';
    switch (kpiType) {
      case 'total_alerts':
      case 'critical_alerts':
      case 'ai_detections': {
        const levelCounts: Record<string, number> = {};
        (sendItems as Alert[]).forEach(a => {
          const lvl = a.level >= 12 ? 'Critical' : a.level >= 10 ? 'High' : a.level >= 7 ? 'Medium' : 'Low';
          levelCounts[lvl] = (levelCounts[lvl] || 0) + 1;
        });
        prompt = `Analyze these ${kpiTitle} from the SOC dashboard (${timeRange}):\n\n` +
          `Sent ${sendItems.length} of ${items.length} total ${label}\n` +
          `Severity breakdown: ${JSON.stringify(levelCounts)}\n\n` +
           `${label}:\n${(sendItems as Alert[]).slice(0, 30).map(a => `- [Level ${a.level}] ${a.title} on ${a.agent} (${a.prediction}) at ${formatTime(a.time)}`).join('\n')}\n\n` +
          `What patterns, threats, or anomalies do you see? Any recommended actions?`;
        break;
      }
      case 'active_agents': {
        const statusCounts: Record<string, number> = {};
        (sendItems as Agent[]).forEach(a => { statusCounts[a.status] = (statusCounts[a.status] || 0) + 1; });
        prompt = `Analyze these selected agents from the SOC dashboard:\n\n` +
          `Sent ${sendItems.length} of ${items.length} total agents\n` +
          `Status breakdown: ${JSON.stringify(statusCounts)}\n\n` +
          `Agents:\n${(sendItems as Agent[]).slice(0, 30).map(a => `- ${a.name || a.id} | IP: ${a.ip || 'N/A'} | Status: ${a.status}`).join('\n')}\n\n` +
          `What should the SOC do about these agents?`;
        break;
      }
      case 'events_processed': {
        prompt = `From the SOC dashboard (${timeRange}), the Events Processed count is ${kpiValue}. ` +
          `Explain what this metric means and how it relates to total alerts.`;
        break;
      }
      case 'mttr': {
        if (mttrData) {
          prompt = `Analyze this MTTR data from the SOC dashboard (${timeRange}):\n\n` +
            `MTTR: ${mttrData.mttr_display}\nAlerts analyzed: ${mttrData.alerts_analyzed}\nRule patterns: ${mttrData.rule_groups_analyzed}\n\n` +
            `Is this MTTR good or bad? How can it be improved?`;
        } else {
          prompt = `Explain what MTTR means in a SOC context.`;
        }
        break;
      }
    }

    window.dispatchEvent(new CustomEvent('analyze-with-ai', { detail: { message: prompt } }));
  };

  const renderAlertsTable = () => {
    if (alerts.length === 0) {
      return <div className="empty-state"><span className="empty-icon">&#128276;</span><span>No alerts found for this period</span></div>;
    }
    const allSelected = selectedIds.size === alerts.length && alerts.length > 0;
    return (
      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              {isSelectable && <th className="col-check"><div className="ck-box"><input type="checkbox" id="sel-all" checked={allSelected} onChange={toggleSelectAll} /><label htmlFor="sel-all" /></div></th>}
              <th className="col-time">Time</th>
              <th className="col-level">Level</th>
              <th className="col-rule">Rule</th>
              <th className="col-agent">Agent</th>
              <th className="col-pred">Prediction</th>
            </tr>
          </thead>
          <tbody>
            {alerts.map((a, i) => {
              const levelClass = a.level >= 12 ? 'critical' : a.level >= 10 ? 'high' : a.level >= 7 ? 'medium' : 'low';
              const sel = selectedIds.has(a.id);
              return (
                <tr key={a.id || i} className={sel ? 'selected' : ''} onClick={() => isSelectable && toggleSelect(a.id)}>
                  {isSelectable && <td className="col-check" onClick={e => e.stopPropagation()}><div className="ck-box"><input type="checkbox" id={`ck-${a.id}`} checked={sel} onChange={() => toggleSelect(a.id)} /><label htmlFor={`ck-${a.id}`} /></div></td>}
                  <td className="cell-time">{formatTime(a.time)}</td>
                  <td><span className={`level-badge level-${levelClass}`}>{a.level}</span></td>
                  <td className="cell-rule">{a.title || a.description}</td>
                  <td className="cell-agent">{a.agent}</td>
                  <td><span className={`pred-badge ${a.prediction === 'Malicious' ? 'malicious' : 'benign'}`}>{a.prediction}</span></td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    );
  };

  const renderAgentsTable = () => {
    if (agents.length === 0) {
      return <div className="empty-state"><span className="empty-icon">&#128187;</span><span>No agents found</span></div>;
    }
    const allSelected = selectedIds.size === agents.length && agents.length > 0;
    return (
      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              {isSelectable && <th className="col-check"><div className="ck-box"><input type="checkbox" id="sel-all-agents" checked={allSelected} onChange={toggleSelectAll} /><label htmlFor="sel-all-agents" /></div></th>}
              <th>ID</th>
              <th>Name</th>
              <th>IP</th>
              <th>Status</th>
              <th>OS</th>
            </tr>
          </thead>
          <tbody>
            {agents.map((a, i) => {
              const sel = selectedIds.has(a.id);
              return (
              <tr key={a.id || i} className={sel ? 'selected' : ''} onClick={() => isSelectable && toggleSelect(a.id)}>
                {isSelectable && <td className="col-check" onClick={e => e.stopPropagation()}><div className="ck-box"><input type="checkbox" id={`ck-${a.id}`} checked={sel} onChange={() => toggleSelect(a.id)} /><label htmlFor={`ck-${a.id}`} /></div></td>}
                <td className="cell-mono">{a.id}</td>
                <td>{a.name}</td>
                <td className="cell-mono">{a.ip || '-'}</td>
                <td><span className={`status-badge ${a.status === 'active' ? 'active' : a.status === 'disconnected' ? 'disconnected' : 'never'}`}>{a.status}</span></td>
                <td className="cell-muted">{a.os?.name || a.os?.platform || '-'}</td>
              </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    );
  };

  const renderMttr = () => {
    if (!mttrData) return <div className="empty-state"><span className="empty-icon">&#128200;</span><span>No MTTR data available</span></div>;
    return (
      <div className="mttr-section">
        <div className="mttr-hero" style={{ background: `linear-gradient(135deg, ${color}08, ${color}04)` }}>
          <div className="mttr-ring" style={{ borderColor: color }}>
            <span className="mttr-value" style={{ color }}>{mttrData.mttr_display}</span>
          </div>
          <span className="mttr-label">Mean Time to Respond</span>
        </div>
        <div className="mttr-grid">
          <div className="mttr-stat"><span className="stat-num" style={{ color }}>{mttrData.alerts_analyzed}</span><span className="stat-label">Alerts Analyzed</span></div>
          <div className="mttr-stat"><span className="stat-num" style={{ color }}>{mttrData.rule_groups_analyzed}</span><span className="stat-label">Rule Patterns</span></div>
          <div className="mttr-stat"><span className="stat-num" style={{ color }}>{mttrData.method}</span><span className="stat-label">Method</span></div>
        </div>
      </div>
    );
  };

  const renderEventsProcessed = () => (
    <div className="events-section">
      <div className="events-value" style={{ color }}>{kpiValue}</div>
      <p className="events-desc">Total security events processed across all active agents in the last {timeRange}. This includes all log sources monitored by Wazuh agents.</p>
    </div>
  );

  const kpiIcon = () => {
    switch (kpiType) {
      case 'total_alerts': return <><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></>;
      case 'critical_alerts': return <><path d="M12 2v20M12 2l8 8-8-8-8 8 8-8"/><path d="M4 12h16"/></>;
      case 'ai_detections': return <><path d="M12 2l1.5 5H18l-4 3 1.5 5-4-3-4 3L7 10 3 7h5.5L12 2z"/></>;
      case 'active_agents': return <><rect x="2" y="3" width="20" height="14" rx="2" ry="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></>;
      case 'events_processed': return <><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></>;
      case 'mttr': return <><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></>;
    }
  };

  return (
    <Modal isOpen={true} onClose={onClose} title="" size="xl" hideHeader>
      <div className={`drilldown-modal ${animateIn ? 'animate-in' : ''}`}>
        <div className="dd-accent-bar" style={{ background: color }} />

        <div className="dd-header">
          <button className="dd-close-btn" onClick={onClose}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
            </svg>
          </button>
          <div className="dd-header-left">
            <div className="dd-icon-circle" style={{ background: `${color}10`, color }}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">{kpiIcon()}</svg>
            </div>
            <div>
              <div className="dd-title-label">{kpiTitle}</div>
              <div className="dd-title-value">{kpiValue}</div>
            </div>
          </div>
          <div className="dd-header-right">
            {!loading && !error && <div className="dd-pill" style={{ borderColor: `${color}25`, color: '#64748b' }}>{timeRange}</div>}
          </div>
        </div>

        {loading && (
          <div className="loading-state">
            <div className="spinner" style={{ borderTopColor: color }} />
            <span className="loading-text">Loading {kpiTitle.toLowerCase()}...</span>
          </div>
        )}

        {error && (
          <div className="error-state">
            <span>&#9888;</span>
            <span>{error}</span>
          </div>
        )}

        {!loading && !error && (
          <div className="dd-body">
            {kpiType === 'active_agents' && renderAgentsTable()}
            {(kpiType === 'total_alerts' || kpiType === 'critical_alerts' || kpiType === 'ai_detections') && renderAlertsTable()}
            {kpiType === 'mttr' && renderMttr()}
            {kpiType === 'events_processed' && renderEventsProcessed()}
          </div>
        )}

        <div className="dd-footer">
          <div className="df-left">
            {isSelectable && !loading && (
              selectedCount > 0
                ? <span className="sel-badge"><span className="sel-dot" style={{ background: color }} />{selectedCount} selected</span>
                : <span className="sel-hint">Select rows or send all</span>
            )}
          </div>
          <div className="df-right">
            <button className="ai-btn" onClick={handleExplainWithAI} disabled={loading}>
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M12 2l1.5 5H18l-4 3 1.5 5-4-3-4 3L7 10 3 7h5.5L12 2z"/>
              </svg>
              <span>{selectedCount > 0 ? `Analyze Selected (${selectedCount})` : 'Analyze All with AI'}</span>
            </button>
          </div>
        </div>
      </div>

      <style jsx>{`
        .drilldown-modal {
          opacity: 0;
          transform: translateY(16px);
          transition: opacity 0.4s cubic-bezier(0.16, 1, 0.3, 1), transform 0.4s cubic-bezier(0.16, 1, 0.3, 1);
          display: flex;
          flex-direction: column;
          height: 100%;
        }
        .drilldown-modal.animate-in {
          opacity: 1;
          transform: translateY(0);
        }

        .dd-accent-bar {
          height: 3px;
          flex-shrink: 0;
          margin: -24px -24px 0 -24px;
          border-radius: 16px 16px 0 0;
        }

        .dd-header {
          display: flex;
          justify-content: space-between;
          align-items: flex-start;
          padding: 20px 0 16px 0;
          position: relative;
        }
        .dd-close-btn {
          position: absolute;
          top: 16px;
          right: 0;
          background: #f1f5f9;
          border: none;
          width: 32px;
          height: 32px;
          border-radius: 8px;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          transition: all 0.15s;
        }
        .dd-close-btn:hover {
          background: #e2e8f0;
        }
        .dd-close-btn:active {
          transform: scale(0.95);
        }
        .dd-header-left {
          display: flex;
          align-items: center;
          gap: 16px;
        }
        .dd-icon-circle {
          width: 44px;
          height: 44px;
          border-radius: 14px;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
        }
        .dd-title-label {
          font-size: 11px;
          font-weight: 700;
          color: #94a3b8;
          text-transform: uppercase;
          letter-spacing: 0.06em;
          margin-bottom: 1px;
        }
        .dd-title-value {
          font-size: 28px;
          font-weight: 800;
          color: #0f172a;
          letter-spacing: -0.03em;
          line-height: 1.1;
        }
        .dd-header-right {
          display: flex;
          align-items: center;
          padding-top: 4px;
        }
        .dd-pill {
          font-size: 11px;
          font-weight: 600;
          padding: 5px 14px;
          border-radius: 20px;
          border: 1px solid;
          background: white;
        }

        .dd-body {
          flex: 1;
          min-height: 180px;
          padding: 8px 0 0 0;
        }

        .table-wrap {
          overflow-x: auto;
          max-height: 50vh;
          overflow-y: auto;
          border-radius: 16px;
          padding: 4px 4px 0 4px;
          background: #f1f5f9;
        }
        .table-wrap::-webkit-scrollbar { width: 5px; height: 5px; }
        .table-wrap::-webkit-scrollbar-track { background: transparent; }
        .table-wrap::-webkit-scrollbar-thumb { background: #cbd5e1; border-radius: 3px; }
        .data-table {
          width: 100%;
          border-collapse: separate;
          border-spacing: 0 8px;
          font-size: 13px;
        }
        .data-table th {
          padding: 10px 20px;
          text-align: left;
          font-weight: 600;
          color: #64748b;
          font-size: 10.5px;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          border: none;
          background: #f1f5f9;
          position: sticky;
          top: 0;
          z-index: 2;
        }
        .data-table td {
          padding: 14px 20px;
          border: none;
          background: white;
          color: #334155;
          box-shadow: 0 1px 3px rgba(0,0,0,0.04);
          transition: box-shadow 0.15s, background 0.15s;
        }
        .data-table tbody tr {
          cursor: default;
          transition: transform 0.15s;
        }
        .data-table tbody tr:hover td {
          box-shadow: 0 4px 16px rgba(0,0,0,0.08);
        }
        .data-table tbody tr:hover {
          transform: translateY(-1px);
        }
        .data-table tbody tr td:first-child {
          border-radius: 12px 0 0 12px;
          padding-left: 20px;
        }
        .data-table tbody tr td:last-child {
          border-radius: 0 12px 12px 0;
          padding-right: 20px;
        }
        .data-table tbody tr.selected td {
          background: #f0f7ff;
          box-shadow: inset 3px 0 0 #3b82f6, 0 1px 3px rgba(0,0,0,0.04);
        }
        .data-table tbody tr.selected:hover td {
          box-shadow: inset 3px 0 0 #3b82f6, 0 4px 16px rgba(0,0,0,0.08);
        }
        .col-check {
          width: 52px;
          text-align: center;
        }
        .col-time { width: 150px; }
        .col-level { width: 60px; }
        .col-pred { width: 100px; }

        .ck-box {
          position: relative;
          display: inline-flex;
          align-items: center;
          justify-content: center;
          width: 24px;
          height: 24px;
        }
        .ck-box input {
          position: absolute;
          opacity: 0;
          width: 0;
          height: 0;
        }
        .ck-box label {
          width: 24px;
          height: 24px;
          border-radius: 8px;
          border: 2px solid #d1d5db;
          background: white;
          cursor: pointer;
          transition: all 0.15s;
          display: block;
          position: relative;
        }
        .ck-box:hover label {
          border-color: #94a3b8;
          box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        }
        .ck-box input:checked + label {
          background: #3b82f6;
          border-color: #3b82f6;
          box-shadow: 0 2px 8px rgba(59,130,246,0.25);
        }
        .ck-box input:checked + label::after {
          content: '';
          position: absolute;
          top: 4px;
          left: 8px;
          width: 5px;
          height: 10px;
          border: solid white;
          border-width: 0 2.5px 2.5px 0;
          transform: rotate(45deg);
        }
        .cell-time {
          white-space: nowrap;
          font-size: 12px;
          color: #64748b;
          font-variant-numeric: tabular-nums;
        }
        .cell-rule {
          max-width: 280px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
          font-weight: 500;
        }
        .cell-agent {
          font-weight: 600;
        }
        .cell-mono {
          font-family: 'SF Mono', 'Fira Code', monospace;
          font-size: 12px;
        }
        .cell-muted {
          color: #94a3b8;
          font-size: 12px;
        }

        .level-badge {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          min-width: 30px;
          padding: 2px 8px;
          border-radius: 8px;
          font-size: 11px;
          font-weight: 700;
        }
        .level-critical { background: #fef2f2; color: #dc2626; }
        .level-high { background: #fff7ed; color: #ea580c; }
        .level-medium { background: #fefce8; color: #ca8a04; }
        .level-low { background: #f0fdf4; color: #16a34a; }

        .pred-badge {
          display: inline-flex;
          align-items: center;
          gap: 4px;
          padding: 2px 10px;
          border-radius: 20px;
          font-size: 10.5px;
          font-weight: 700;
          text-transform: uppercase;
          letter-spacing: 0.03em;
        }
        .pred-badge.malicious { background: #fef2f2; color: #dc2626; }
        .pred-badge.benign { background: #f0fdf4; color: #16a34a; }

        .status-badge {
          display: inline-flex;
          align-items: center;
          gap: 5px;
          padding: 3px 10px;
          border-radius: 20px;
          font-size: 11px;
          font-weight: 600;
        }
        .status-badge::before {
          content: '';
          width: 6px;
          height: 6px;
          border-radius: 50%;
        }
        .status-badge.active { background: #f0fdf4; color: #16a34a; }
        .status-badge.active::before { background: #16a34a; }
        .status-badge.disconnected { background: #fffbeb; color: #d97706; }
        .status-badge.disconnected::before { background: #d97706; }
        .status-badge.never { background: #fef2f2; color: #dc2626; }
        .status-badge.never::before { background: #dc2626; }

        .empty-state {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          gap: 12px;
          height: 160px;
          color: #94a3b8;
          font-size: 14px;
        }
        .empty-icon {
          font-size: 32px;
          opacity: 0.4;
        }

        .loading-state {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 16px;
          padding: 60px 0;
          color: #64748b;
        }
        .loading-text {
          font-size: 13px;
          font-weight: 500;
        }
        .spinner {
          width: 30px;
          height: 30px;
          border: 3px solid #e2e8f0;
          border-top-color: #3b82f6;
          border-radius: 50%;
          animation: spin 0.7s linear infinite;
        }
        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        .error-state {
          display: flex;
          align-items: center;
          gap: 10px;
          padding: 14px 18px;
          background: #fef2f2;
          border: 1px solid #fecaca;
          border-radius: 10px;
          color: #dc2626;
          font-size: 13px;
          font-weight: 500;
        }

        .mttr-section {
          display: flex;
          flex-direction: column;
          gap: 20px;
          padding: 4px 0;
        }
        .mttr-hero {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 16px;
          padding: 36px 24px;
          background: #f8fafc;
          border-radius: 16px;
          border: 1px solid #f1f5f9;
        }
        .mttr-ring {
          width: 100px;
          height: 100px;
          border-radius: 50%;
          border: 4px solid;
          display: flex;
          align-items: center;
          justify-content: center;
          background: white;
          box-shadow: 0 4px 16px rgba(0,0,0,0.04);
        }
        .mttr-value {
          font-size: 24px;
          font-weight: 800;
          letter-spacing: -0.03em;
        }
        .mttr-label {
          font-size: 11px;
          color: #94a3b8;
          text-transform: uppercase;
          font-weight: 700;
          letter-spacing: 0.06em;
        }
        .mttr-grid {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 12px;
        }
        .mttr-stat {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 6px;
          padding: 20px 12px;
          background: white;
          border: 1px solid #f1f5f9;
          border-radius: 12px;
        }
        .stat-num {
          font-size: 20px;
          font-weight: 800;
          color: #0f172a;
        }
        .stat-label {
          font-size: 10px;
          color: #94a3b8;
          text-transform: uppercase;
          font-weight: 700;
          letter-spacing: 0.04em;
          text-align: center;
        }

        .events-section {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 20px;
          padding: 40px 24px;
          background: #f8fafc;
          border-radius: 16px;
          border: 1px solid #f1f5f9;
        }
        .events-value {
          font-size: 60px;
          font-weight: 800;
          letter-spacing: -0.03em;
          line-height: 1;
        }
        .events-desc {
          font-size: 14px;
          color: #64748b;
          text-align: center;
          max-width: 480px;
          line-height: 1.7;
        }

        .dd-footer {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 16px 0 4px 0;
          margin-top: 16px;
          border-top: 1px solid #f1f5f9;
        }
        .df-left {
          display: flex;
          align-items: center;
        }
        .sel-hint {
          font-size: 12px;
          color: #94a3b8;
        }
        .sel-badge {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          padding: 5px 14px;
          background: #f1f5f9;
          border-radius: 20px;
          font-size: 12px;
          font-weight: 700;
          color: #475569;
        }
        .sel-dot {
          width: 7px;
          height: 7px;
          border-radius: 50%;
        }
        .df-right {
          display: flex;
          align-items: center;
        }
        .ai-btn {
          display: flex;
          align-items: center;
          gap: 8px;
          padding: 10px 22px;
          color: white;
          border: none;
          border-radius: 10px;
          font-size: 13px;
          font-weight: 700;
          cursor: pointer;
          transition: all 0.2s;
          background: #0f172a;
          box-shadow: 0 4px 12px rgba(15,23,42,0.15);
        }
        .ai-btn:hover {
          transform: translateY(-1px);
          box-shadow: 0 6px 20px rgba(15,23,42,0.2);
        }
        .ai-btn:active {
          transform: translateY(0);
          box-shadow: 0 2px 8px rgba(15,23,42,0.15);
        }
        .ai-btn:disabled {
          opacity: 0.4;
          cursor: not-allowed;
          transform: none;
          box-shadow: none;
        }

        @media (max-width: 768px) {
          .dd-header { flex-direction: column; gap: 12px; }
          .dd-header-right { align-self: flex-start; }
          .dd-footer { flex-direction: column; gap: 12px; }
          .df-right { width: 100%; }
          .ai-btn { width: 100%; justify-content: center; }
          .mttr-grid { grid-template-columns: 1fr; }
          .mttr-ring { width: 80px; height: 80px; }
          .mttr-value { font-size: 20px; }
        }
      `}</style>
    </Modal>
  );
}
