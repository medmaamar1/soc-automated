'use client';

import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { BarChart, DonutChart, StatCard } from '../shared/Charts';
import { DataError } from '../shared/DataError';
import { DataTable, Column } from '../shared/DataTable';
import { Modal } from '../shared/Modal';
import type { MitreTactic, MitreTechnique, MitreAlert } from '../../services/mitre';

const TACTICS_ORDER = [
  'reconnaissance', 'resource-development', 'initial-access', 'execution',
  'persistence', 'privilege-escalation', 'defense-evasion', 'credential-access',
  'discovery', 'lateral-movement', 'collection', 'command-and-control',
  'exfiltration', 'impact'
];

const TACTIC_COLORS: Record<string, string> = {
  'reconnaissance': '#8b5cf6',
  'resource-development': '#a855f7',
  'initial-access': '#ef4444',
  'execution': '#f97316',
  'persistence': '#f59e0b',
  'privilege-escalation': '#eab308',
  'defense-evasion': '#84cc16',
  'credential-access': '#22c55e',
  'discovery': '#10b981',
  'lateral-movement': '#14b8a6',
  'collection': '#06b6d4',
  'command-and-control': '#0ea5e9',
  'exfiltration': '#3b82f6',
  'impact': '#6366f1'
};

const TACTIC_LABELS: Record<string, string> = {
  'reconnaissance': 'Reconnaissance',
  'resource-development': 'Resource Development',
  'initial-access': 'Initial Access',
  'execution': 'Execution',
  'persistence': 'Persistence',
  'privilege-escalation': 'Privilege Escalation',
  'defense-evasion': 'Defense Evasion',
  'credential-access': 'Credential Access',
  'discovery': 'Discovery',
  'lateral-movement': 'Lateral Movement',
  'collection': 'Collection',
  'command-and-control': 'Command & Control',
  'exfiltration': 'Exfiltration',
  'impact': 'Impact'
};

interface MitreStats {
  total_alerts: number;
  techniques_observed: number;
  tactics_covered: number;
  critical_techniques: number;
}

export default function MitreDashboard() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [stats, setStats] = useState<MitreStats | null>(null);
  const [tactics, setTactics] = useState<MitreTactic[]>([]);
  const [alerts, setAlerts] = useState<MitreAlert[]>([]);
  const [selectedTactic, setSelectedTactic] = useState<MitreTactic | null>(null);
  const [selectedTechnique, setSelectedTechnique] = useState<MitreTechnique | null>(null);

  useEffect(() => {
    fetchMitreData();
  }, []);

  const fetchMitreData = async () => {
    setError(null);
    setLoading(true);
    try {
      const [statsRes, tacticsRes, alertsRes] = await Promise.all([
        api.get<MitreStats>('/api/wazuh/mitre/stats'),
        api.get<MitreTactic[]>('/api/wazuh/mitre/tactics'),
        api.get<MitreAlert[]>('/api/wazuh/mitre/alerts', { limit: 100 })
      ]);

      if (statsRes.data) setStats(statsRes.data);
      if (tacticsRes.data) setTactics(tacticsRes.data);
      if (alertsRes.data) setAlerts(alertsRes.data);
    } catch (error) {
      console.error('Failed to fetch MITRE data:', error);
      setError('Failed to load MITRE data.');
    } finally {
      setLoading(false);
    }
  };

  const tacticsChartData = tactics.map(t => ({
    label: TACTIC_LABELS[t.name] || t.name,
    value: t.techniques.reduce((sum, tech) => sum + tech.count, 0),
    color: TACTIC_COLORS[t.name] || '#64748b'
  }));

  const topTechniques = tactics
    .flatMap(t => t.techniques)
    .sort((a, b) => b.count - a.count)
    .slice(0, 10);

  const techniqueColumns: Column<MitreTechnique>[] = [
    { key: 'id', header: 'ID', width: '80px' },
    { key: 'name', header: 'Technique', sortable: true },
    { key: 'tactic', header: 'Tactic', render: (t) => <span style={getSeverityStyle(t.severity)}>{TACTIC_LABELS[t.tactic] || t.tactic}</span> },
    { key: 'count', header: 'Alerts', sortable: true, render: (t) => <strong>{t.count}</strong> },
    {
      key: 'severity',
      header: 'Severity',
      render: (t) => (
        <span style={{ ...styles.severityBadge, background: getSeverityBg(t.severity), color: getSeverityColor(t.severity) }}>
          {t.severity.toUpperCase()}
        </span>
      )
    },
  ];

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div>
          <h1 style={styles.title}>MITRE ATT&CK</h1>
          <p style={styles.subtitle}>Visualize threats mapped to the MITRE ATT&CK framework</p>
        </div>
        <button style={styles.refreshBtn} onClick={fetchMitreData} disabled={loading}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M23 4v6h-6M1 20v-6h6"></path>
            <path d="M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15"></path>
          </svg>
          Refresh
        </button>
      </div>

      <div style={styles.statsGrid}>
        <StatCard title="Total Alerts" value={stats?.total_alerts || 0} color="#2563eb"
          icon={<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"></path></svg>} />
        <StatCard title="Techniques Observed" value={stats?.techniques_observed || 0} color="#10b981"
          icon={<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"></circle><path d="M12 16v-4M12 8h.01"></path></svg>} />
        <StatCard title="Tactics Covered" value={stats?.tactics_covered || 0} color="#8b5cf6"
          icon={<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>} />
        <StatCard title="Critical Techniques" value={stats?.critical_techniques || 0} color="#ef4444"
          icon={<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path></svg>} />
      </div>

      {error ? (
        <DataError message={error} onRetry={fetchMitreData} />
      ) : (
        <div style={styles.chartsRow}>
          <div style={styles.chartCard}>
            <h3 style={styles.chartTitle}>Alerts by Tactic</h3>
            {loading ? (
              <div style={styles.loading}>Loading...</div>
            ) : (
              <BarChart data={tacticsChartData} height={220} />
            )}
          </div>

          <div style={styles.chartCard}>
            <h3 style={styles.chartTitle}>Technique Distribution</h3>
            {loading ? (
              <div style={styles.loading}>Loading...</div>
            ) : (
              <DonutChart
                data={tacticsChartData.slice(0, 6)}
                size={180}
                centerValue={stats?.techniques_observed || 0}
                centerLabel="techniques"
              />
            )}
          </div>
        </div>
      )}

      <div style={styles.matrixSection}>
        <h3 style={styles.chartTitle}>ATT&CK Navigator</h3>
        <div style={styles.tacticGrid}>
          {TACTICS_ORDER.map(tacticName => {
            const tactic = tactics.find(t => t.name === tacticName);
            const isActive = !!tactic;
            const totalCount = tactic?.techniques.reduce((sum, t) => sum + t.count, 0) || 0;

            return (
              <div
                key={tacticName}
                style={{
                  ...styles.tacticCell,
                  background: isActive ? TACTIC_COLORS[tacticName] : '#f1f5f9',
                  color: isActive ? 'white' : '#94a3b8',
                  cursor: isActive ? 'pointer' : 'default',
                  opacity: isActive ? 1 : 0.5,
                }}
                onClick={() => isActive && setSelectedTactic(tactic)}
                title={TACTIC_LABELS[tacticName]}
              >
                <span style={styles.tacticName}>{TACTIC_LABELS[tacticName]}</span>
                {isActive && <span style={styles.tacticCount}>{totalCount}</span>}
              </div>
            );
          })}
        </div>
      </div>

      <div style={styles.tableSection}>
        <h3 style={styles.chartTitle}>Top Techniques</h3>
        <DataTable
          data={topTechniques}
          columns={techniqueColumns}
          keyField="id"
          loading={loading}
          emptyMessage="No MITRE ATT&CK data available. The current alerts do not contain MITRE technique mappings — this is expected if the triggering rules lack MITRE attribution fields."
          onRowClick={(tech) => setSelectedTechnique(tech)}
        />
      </div>

      {selectedTactic && (
        <Modal
          isOpen={!!selectedTactic}
          onClose={() => setSelectedTactic(null)}
          title={`${TACTIC_LABELS[selectedTactic.name]} - Techniques`}
          size="lg"
        >
          <p style={styles.modalDesc}>{selectedTactic.description}</p>
          <DataTable
            data={selectedTactic.techniques}
            columns={techniqueColumns}
            keyField="id"
            onRowClick={(tech) => setSelectedTechnique(tech)}
          />
        </Modal>
      )}

      {selectedTechnique && (
        <Modal
          isOpen={!!selectedTechnique}
          onClose={() => setSelectedTechnique(null)}
          title={`${selectedTechnique.id} - ${selectedTechnique.name}`}
          size="md"
        >
          <div style={styles.techDetail}>
            <div style={styles.techMeta}>
              <span style={styles.techBadge}>{selectedTechnique.severity.toUpperCase()}</span>
              <span style={styles.techTactic}>{TACTIC_LABELS[selectedTechnique.tactic]}</span>
            </div>
            <p style={styles.techDesc}>{selectedTechnique.description}</p>
            <div style={styles.techStats}>
              <div style={styles.techStat}>
                <span style={styles.techStatLabel}>Alert Count</span>
                <span style={styles.techStatValue}>{selectedTechnique.count}</span>
              </div>
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}

function getSeverityColor(severity: string): string {
  const colors: Record<string, string> = { critical: '#ef4444', high: '#f97316', medium: '#f59e0b', low: '#10b981' };
  return colors[severity] || '#64748b';
}

function getSeverityBg(severity: string): string {
  const colors: Record<string, string> = { critical: '#fef2f2', high: '#fff7ed', medium: '#fffbeb', low: '#ecfdf5' };
  return colors[severity] || '#f8fafc';
}

function getSeverityStyle(severity: string): React.CSSProperties {
  return { color: getSeverityColor(severity), fontWeight: 600, fontSize: '12px' };
}

const styles: Record<string, React.CSSProperties> = {
  container: { padding: '32px', background: '#f8fafc', minHeight: '100vh' },
  header: { display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '24px' },
  title: { fontSize: '24px', fontWeight: 800, color: '#0f172a', margin: '0 0 4px' },
  subtitle: { fontSize: '14px', color: '#64748b', margin: 0 },
  refreshBtn: { display: 'flex', alignItems: 'center', gap: '8px', padding: '10px 16px', background: 'white', border: '1px solid #e5e7eb', borderRadius: '8px', fontSize: '13px', fontWeight: 600, cursor: 'pointer' },
  statsGrid: { display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '24px' },
  chartsRow: { display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '24px' },
  chartCard: { background: 'white', borderRadius: '12px', border: '1px solid #e5e7eb', padding: '20px' },
  chartTitle: { fontSize: '14px', fontWeight: 700, color: '#0f172a', margin: '0 0 16px' },
  loading: { padding: '48px', textAlign: 'center', color: '#64748b' },
  matrixSection: { background: 'white', borderRadius: '12px', border: '1px solid #e5e7eb', padding: '20px', marginBottom: '24px' },
  tacticGrid: { display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: '8px' },
  tacticCell: { padding: '12px 8px', borderRadius: '8px', textAlign: 'center', transition: 'all 0.2s', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '4px' },
  tacticName: { fontSize: '9px', fontWeight: 600, textTransform: 'uppercase', lineHeight: 1.2 },
  tacticCount: { fontSize: '14px', fontWeight: 700 },
  tableSection: { background: 'white', borderRadius: '12px', border: '1px solid #e5e7eb', padding: '20px' },
  severityBadge: { padding: '2px 8px', borderRadius: '4px', fontSize: '10px', fontWeight: 700 },
  modalDesc: { color: '#64748b', marginBottom: '16px' },
  techDetail: { display: 'flex', flexDirection: 'column', gap: '16px' },
  techMeta: { display: 'flex', gap: '12px', alignItems: 'center' },
  techBadge: { padding: '4px 12px', borderRadius: '6px', fontSize: '11px', fontWeight: 700, background: '#fef2f2', color: '#ef4444' },
  techTactic: { fontSize: '12px', color: '#64748b' },
  techDesc: { color: '#334155', lineHeight: 1.6, margin: 0 },
  techStats: { display: 'flex', gap: '24px', paddingTop: '16px', borderTop: '1px solid #f1f5f9' },
  techStat: { display: 'flex', flexDirection: 'column', gap: '4px' },
  techStatLabel: { fontSize: '11px', color: '#64748b', textTransform: 'uppercase' },
  techStatValue: { fontSize: '24px', fontWeight: 700, color: '#0f172a' },
};
