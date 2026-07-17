'use client';

import React, { useState, useEffect, useCallback } from 'react';
import { api } from '../../services/api';
import { DataError } from '../shared/DataError';
import { DataTable, Column } from '../shared/DataTable';
import { FilterBar, FilterConfig } from '../shared/FilterBar';
import { Modal } from '../shared/Modal';
import type { LogEntry, LogFilters, LogStats } from '../../services/logs';

const SEVERITY_COLORS: Record<string, string> = {
  critical: '#ef4444',
  high: '#f97316',
  medium: '#f59e0b',
  low: '#10b981',
  info: '#3b82f6',
};

export default function LogExplorer() {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [stats, setStats] = useState<LogStats | null>(null);
  const [selectedLog, setSelectedLog] = useState<LogEntry | null>(null);
  const [filters, setFilters] = useState<LogFilters>({ limit: 50 });
  const [totalCount, setTotalCount] = useState(0);
  const [exporting, setExporting] = useState(false);

  useEffect(() => {
    fetchLogs();
  }, [filters]);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchLogs = async () => {
    setError(null);
    setLoading(true);
    try {
      const params: Record<string, string | number> = {};
      if (filters.search) params.search = filters.search;
      if (filters.agent_id) params.agent_id = filters.agent_id;
      if (filters.rule_id) params.rule_id = filters.rule_id;
      if (filters.level) params.level = filters.level;
      if (filters.severity) params.severity = filters.severity;
      if (filters.source) params.source = filters.source;
      if (filters.start_time) params.start_time = filters.start_time;
      if (filters.end_time) params.end_time = filters.end_time;
      params.limit = filters.limit || 50;
      if (filters.offset) params.offset = filters.offset;

      const res = await api.get<any>('/api/logs', params);
      const payloadData = res.data?.data || res.data;
      if (payloadData) {
        setLogs(Array.isArray(payloadData) ? payloadData : []);
      }
      if (res.total !== undefined) setTotalCount(res.total);
    } catch (error) {
      console.error('Failed to fetch logs:', error);
      setError('Failed to load logs.');
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      const res = await api.get<LogStats>('/api/logs/stats');
      if (res.data) setStats(res.data);
    } catch (error) {
      console.error('Failed to fetch stats:', error);
    }
  };

  const handleFilter = useCallback((values: Record<string, unknown>) => {
    setFilters(prev => ({
      ...prev,
      search: values.search as string,
      agent_id: values.agent_id as string,
      severity: values.severity as string,
      level: values.level as number,
      start_time: (values.start_time as string[])?.[0],
      end_time: (values.start_time as string[])?.[1],
      limit: 50,
      offset: 0,
    }));
  }, []);

  const handleExport = async (format: 'csv' | 'json' | 'txt') => {
    setExporting(true);
    try {
      let content: string;
      let filename: string;
      let mimeType: string;

      if (format === 'json') {
        content = JSON.stringify(logs, null, 2);
        filename = `logs-${Date.now()}.json`;
        mimeType = 'application/json';
      } else if (format === 'csv') {
        const headers = ['timestamp', 'agent', 'source', 'severity', 'message'];
        const rows = logs.map(l => [l.timestamp, l.agent_name, l.source, l.severity, `"${l.message}"`]);
        content = [headers.join(','), ...rows.map(r => r.join(','))].join('\n');
        filename = `logs-${Date.now()}.csv`;
        mimeType = 'text/csv';
      } else {
        content = logs.map(l => `[${l.timestamp}] ${l.source}: ${l.full_log}`).join('\n');
        filename = `logs-${Date.now()}.txt`;
        mimeType = 'text/plain';
      }

      const blob = new Blob([content], { type: mimeType });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      a.click();
      URL.revokeObjectURL(url);
    } finally {
      setExporting(false);
    }
  };

  const filterConfigs: FilterConfig[] = [
    { key: 'start_time', type: 'daterange', label: 'Time Range' },
    { key: 'severity', type: 'select', label: 'Severity', options: [
      { value: 'critical', label: 'Critical' },
      { value: 'high', label: 'High' },
      { value: 'medium', label: 'Medium' },
      { value: 'low', label: 'Low' },
      { value: 'info', label: 'Info' },
    ]},
    { key: 'agent_id', type: 'text', label: 'Agent ID', placeholder: 'Filter by agent' },
  ];

  const columns: Column<LogEntry>[] = [
    { key: 'timestamp', header: 'Time', width: '160px', sortable: true, render: (l) => new Date(l.timestamp).toLocaleString() },
    { key: 'agent_name', header: 'Agent', width: '130px', render: (l) => <span style={styles.agentTag}>{l.agent_name}</span> },
    { key: 'source', header: 'Source', width: '100px' },
    { key: 'severity', header: 'Severity', width: '90px', render: (l) => (
      <span style={{ ...styles.severityBadge, background: SEVERITY_COLORS[l.severity] + '20', color: SEVERITY_COLORS[l.severity] }}>
        {l.severity.toUpperCase()}
      </span>
    )},
    { key: 'message', header: 'Message', render: (l) => (
      <span style={styles.message} title={l.message}>{l.message.length > 80 ? l.message.slice(0, 80) + '...' : l.message}</span>
    )},
    { key: 'rule_id', header: 'Rule', width: '70px', render: (l) => <code style={styles.code}>#{l.rule_id}</code> },
  ];

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div>
          <h1 style={styles.title}>Log Explorer</h1>
          <p style={styles.subtitle}>Deep dive into security events and system logs</p>
        </div>
        <div style={styles.headerActions}>
          <span style={styles.countBadge}>{totalCount.toLocaleString()} events</span>
          <div style={styles.exportGroup}>
            <button className="premium-btn" onClick={() => handleExport('csv')} disabled={exporting}>CSV</button>
            <button className="premium-btn" onClick={() => handleExport('json')} disabled={exporting}>JSON</button>
            <button className="premium-btn" onClick={() => handleExport('txt')} disabled={exporting}>TXT</button>
          </div>
        </div>
      </div>

      <div style={styles.filterWrapper}>
        <FilterBar
          filters={filterConfigs}
          onFilter={handleFilter}
          showSearch={true}
          searchPlaceholder="Search raw logs, agents, or rules..."
        />
      </div>

      {error ? (
        <DataError message={error} onRetry={fetchLogs} />
      ) : (
        <div className="premium-table-wrapper">
          <DataTable
            data={logs}
            columns={columns}
            keyField="id"
            loading={loading}
            emptyMessage="No logs found matching your criteria"
            onRowClick={(log) => setSelectedLog(log)}
            pageSize={25}
          />
        </div>
      )}

      {selectedLog && (
        <Modal
          isOpen={!!selectedLog}
          onClose={() => setSelectedLog(null)}
          title="Security Event Details"
          size="lg"
        >
          <div style={styles.detailGrid}>
            <div style={styles.detailSection}>
              <h4 style={styles.detailTitle}>Event Metadata</h4>
              <div style={styles.detailRows}>
                <div style={styles.detailRow}><span style={styles.detailLabel}>Timestamp</span><span style={styles.detailValue}>{new Date(selectedLog.timestamp).toLocaleString()}</span></div>
                <div style={styles.detailRow}><span style={styles.detailLabel}>Agent</span><span style={styles.detailValue}>{selectedLog.agent_name} <span style={styles.mutedId}>({selectedLog.agent_id})</span></span></div>
                <div style={styles.detailRow}><span style={styles.detailLabel}>Source</span><span style={styles.detailValue}>{selectedLog.source}</span></div>
                <div style={styles.detailRow}><span style={styles.detailLabel}>Location</span><code style={styles.detailCode}>{selectedLog.location}</code></div>
                <div style={styles.detailRow}><span style={styles.detailLabel}>Rule Triggered</span><code style={styles.detailCode}>#{selectedLog.rule_id} - {selectedLog.rule_description}</code></div>
                <div style={styles.detailRow}>
                  <span style={styles.detailLabel}>Severity</span>
                  <span style={{ ...styles.severityBadge, background: SEVERITY_COLORS[selectedLog.severity] + '15', color: SEVERITY_COLORS[selectedLog.severity], border: `1px solid ${SEVERITY_COLORS[selectedLog.severity]}30` }}>
                    {selectedLog.severity.toUpperCase()} (Level {selectedLog.level})
                  </span>
                </div>
              </div>
            </div>

            {selectedLog.tags && selectedLog.tags.length > 0 && (
              <div style={styles.detailSection}>
                <h4 style={styles.detailTitle}>Classification Tags</h4>
                <div style={styles.tagsList}>
                  {selectedLog.tags.map(tag => <span key={tag} style={styles.tag}>{tag}</span>)}
                </div>
              </div>
            )}

            <div style={styles.detailSection}>
              <h4 style={styles.detailTitle}>Parsed Message</h4>
              <p style={styles.detailMessage}>{selectedLog.message}</p>
            </div>

            <div style={styles.detailSection}>
              <h4 style={styles.detailTitle}>Raw Log Payload</h4>
              <pre style={styles.fullLog}>{selectedLog.full_log}</pre>
            </div>
          </div>
        </Modal>
      )}

      <style jsx>{`
        .premium-btn {
          background: #ffffff;
          border: 1px solid #e2e8f0;
          color: #0f172a;
          border-radius: 10px;
          padding: 8px 18px;
          font-size: 13px;
          font-weight: 600;
          cursor: pointer;
          transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
          box-shadow: 0 1px 2px rgba(0,0,0,0.03);
          display: flex;
          align-items: center;
          justify-content: center;
        }
        .premium-btn:hover:not(:disabled) {
          border-color: #cbd5e1;
          background: #f8fafc;
          transform: translateY(-1px);
          box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        }
        .premium-btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }
        .premium-table-wrapper {
          background: #ffffff;
          border-radius: 16px;
          border: 1px solid rgba(0,0,0,0.05);
          box-shadow: 0 8px 30px rgba(0,0,0,0.03);
          overflow: hidden;
          margin-top: 16px;
        }
      `}</style>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: { padding: '32px 40px', background: '#ffffff', minHeight: '100vh' },
  header: { display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '32px' },
  title: { fontSize: '28px', fontWeight: 800, color: '#0f172a', margin: '0 0 6px', letterSpacing: '-0.02em' },
  subtitle: { fontSize: '15px', color: '#64748b', margin: 0, fontWeight: 500 },
  headerActions: { display: 'flex', alignItems: 'center', gap: '20px' },
  countBadge: { padding: '6px 14px', background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '20px', fontSize: '13px', fontWeight: 600, color: '#475569' },
  exportGroup: { display: 'flex', gap: '8px' },
  filterWrapper: { marginBottom: '24px' },
  agentTag: { padding: '4px 10px', background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', fontSize: '12px', fontWeight: 600, color: '#334155' },
  severityBadge: { padding: '4px 10px', borderRadius: '6px', fontSize: '11px', fontWeight: 700, letterSpacing: '0.02em' },
  message: { fontSize: '13.5px', color: '#334155', fontWeight: 500 },
  code: { fontSize: '12px', padding: '3px 8px', background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', color: '#475569', fontFamily: 'monospace' },
  detailGrid: { display: 'flex', flexDirection: 'column', gap: '24px', padding: '8px' },
  detailSection: { paddingBottom: '20px', borderBottom: '1px solid rgba(0,0,0,0.04)' },
  detailTitle: { fontSize: '12px', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.05em', margin: '0 0 16px' },
  detailRows: { display: 'flex', flexDirection: 'column', gap: '12px' },
  detailRow: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '14px' },
  detailLabel: { color: '#64748b', fontWeight: 500 },
  detailValue: { color: '#0f172a', fontWeight: 600 },
  mutedId: { color: '#94a3b8', fontWeight: 400, fontSize: '13px' },
  detailCode: { fontSize: '13px', padding: '4px 10px', background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', color: '#0f172a', fontFamily: 'monospace' },
  tagsList: { display: 'flex', flexWrap: 'wrap', gap: '8px' },
  tag: { padding: '6px 14px', background: 'rgba(37, 99, 235, 0.08)', border: '1px solid rgba(37, 99, 235, 0.1)', color: '#2563eb', borderRadius: '20px', fontSize: '13px', fontWeight: 600 },
  detailMessage: { margin: 0, fontSize: '15px', color: '#0f172a', lineHeight: 1.6, fontWeight: 500, background: '#f8fafc', padding: '16px', borderRadius: '12px', border: '1px solid #e2e8f0' },
  fullLog: { margin: 0, padding: '16px', background: '#0f172a', color: '#e2e8f0', borderRadius: '12px', fontSize: '13px', fontFamily: 'monospace', overflow: 'auto', maxHeight: '250px', whiteSpace: 'pre-wrap', lineHeight: 1.5, boxShadow: 'inset 0 2px 4px rgba(0,0,0,0.2)' },
};
