'use client';

import React, { useState, useEffect } from 'react';
import { api } from '../../services/api';
import { LineChart, BarChart, DonutChart, StatCard } from '../shared/Charts';
import { DataError } from '../shared/DataError';
import type { AlertTrend, SeverityTrend, TopAlert, DashboardTrend } from '../../services/stats';

type TimeRangeKey = '1h' | '24h' | '7d' | '30d' | '90d';

const TIME_RANGES: { key: TimeRangeKey; label: string }[] = [
  { key: '1h', label: '1 Hour' },
  { key: '24h', label: '24 Hours' },
  { key: '7d', label: '7 Days' },
  { key: '30d', label: '30 Days' },
  { key: '90d', label: '90 Days' },
];

export default function TrendCharts() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [timeRange, setTimeRange] = useState<TimeRangeKey>('24h');
  const [trends, setTrends] = useState<DashboardTrend | null>(null);

  useEffect(() => {
    fetchTrends();
  }, [timeRange]);

  const fetchTrends = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.get<DashboardTrend>('/api/stats/trends', { time_range: timeRange });
      if (res.data) {
        setTrends(res.data);
      } else {
        setError('No trend data returned from API.');
      }
    } catch (error) {
      setError('Failed to fetch trend data.');
    } finally {
      setLoading(false);
    }
  };

  const severityChartData = trends?.severities.map(s => ({
    label: s.severity,
    value: s.data.reduce((sum, d) => sum + d.value, 0),
    color: s.color,
  })) || [];

  const topRulesData = trends?.top_rules.slice(0, 5).map(r => ({
    label: `#${r.rule_id}`,
    value: r.count,
    color: r.severity >= 10 ? '#ef4444' : r.severity >= 7 ? '#f59e0b' : '#10b981',
  })) || [];

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div>
          <h1 style={styles.title}>Statistical Trends</h1>
          <p style={styles.subtitle}>Historical analysis and trend predictions</p>
        </div>
        <div style={styles.timeRangeSelector}>
          {TIME_RANGES.map(range => (
            <button
              key={range.key}
              style={{
                ...styles.rangeBtn,
                background: timeRange === range.key ? '#2563eb' : 'white',
                color: timeRange === range.key ? 'white' : '#64748b',
              }}
              onClick={() => setTimeRange(range.key)}
            >
              {range.label}
            </button>
          ))}
        </div>
      </div>

      {error ? (
        <DataError message={error} onRetry={fetchTrends} />
      ) : loading ? (
        <div style={styles.loading}>Loading trends...</div>
      ) : (
        <>
          <div style={styles.statsRow}>
            <StatCard
              title="Total Alerts"
              value={trends?.alerts.total || 0}
              change={trends?.alerts.change_percent}
              color="#2563eb"
              icon={<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"></path></svg>}
            />
            <StatCard
              title="Critical Alerts"
              value={trends?.severities[0]?.data.reduce((sum, d) => sum + d.value, 0) || 0}
              color="#ef4444"
              icon={<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path></svg>}
            />
          </div>

          <div style={styles.chartsGrid}>
            <div style={styles.chartCard}>
              <h3 style={styles.chartTitle}>Alert Volume Over Time</h3>
              <LineChart
                data={trends?.alerts.data || []}
                height={280}
                color="#2563eb"
                fill={true}
              />
            </div>

            <div style={styles.chartCard}>
              <h3 style={styles.chartTitle}>By Severity</h3>
              <DonutChart
                data={severityChartData}
                size={200}
                centerValue={trends?.alerts.total || 0}
                centerLabel="total"
              />
            </div>

            <div style={styles.chartCard}>
              <h3 style={styles.chartTitle}>Top Rules by Volume</h3>
              <BarChart
                data={topRulesData}
                height={280}
                horizontal={true}
              />
            </div>

            <div style={styles.chartCard}>
              <h3 style={styles.chartTitle}>Severity Trends</h3>
              <div style={styles.stackedArea}>
                {trends?.severities.slice(0, 3).map((s, i) => (
                  <div key={s.severity} style={styles.legendItem}>
                    <div style={{ width: '12px', height: '12px', borderRadius: '2px', background: s.color }} />
                    <span style={styles.legendLabel}>{s.severity}</span>
                  </div>
                ))}
              </div>
              <LineChart
                data={trends?.severities[0]?.data.map((d, i) => ({
                  label: d.label,
                  value: trends.severities.reduce((sum, s) => sum + s.data[i].value, 0),
                })) || []}
                height={200}
                color="#2563eb"
                fill={true}
              />
            </div>
          </div>

          <div style={styles.tableCard}>
            <h3 style={styles.chartTitle}>Top Alerting Rules</h3>
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>Rule</th>
                  <th style={styles.th}>Description</th>
                  <th style={styles.th}>Count</th>
                  <th style={styles.th}>Last Occurrence</th>
                  <th style={styles.th}>Change</th>
                </tr>
              </thead>
              <tbody>
                {trends?.top_rules.map(rule => (
                  <tr key={rule.rule_id} style={styles.tr}>
                    <td style={styles.td}><code style={styles.code}>#{rule.rule_id}</code></td>
                    <td style={styles.td}>{rule.description}</td>
                    <td style={styles.td}><strong>{rule.count}</strong></td>
                    <td style={styles.td}>{new Date(rule.last_occurrence).toLocaleString()}</td>
                    <td style={styles.td}>
                      <span style={{
                        color: rule.change > 0 ? '#ef4444' : rule.change < 0 ? '#10b981' : '#64748b',
                        fontWeight: 600,
                      }}>
                        {rule.change > 0 ? '+' : ''}{rule.change}%
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: { padding: '32px', background: '#f8fafc', minHeight: '100vh' },
  header: { display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '24px' },
  title: { fontSize: '24px', fontWeight: 800, color: '#0f172a', margin: '0 0 4px' },
  subtitle: { fontSize: '14px', color: '#64748b', margin: 0 },
  timeRangeSelector: { display: 'flex', background: 'white', border: '1px solid #e5e7eb', borderRadius: '8px', padding: '4px' },
  rangeBtn: { padding: '8px 12px', border: 'none', borderRadius: '6px', fontSize: '12px', fontWeight: 600, cursor: 'pointer', transition: 'all 0.2s' },
  loading: { textAlign: 'center', padding: '64px', color: '#64748b' },
  statsRow: { display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '24px' },
  chartsGrid: { display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '16px', marginBottom: '24px' },
  chartCard: { background: 'white', borderRadius: '12px', border: '1px solid #e5e7eb', padding: '20px' },
  chartTitle: { fontSize: '14px', fontWeight: 700, color: '#0f172a', margin: '0 0 16px' },
  stackedArea: { display: 'flex', gap: '16px', marginBottom: '12px', flexWrap: 'wrap' },
  legendItem: { display: 'flex', alignItems: 'center', gap: '6px' },
  legendLabel: { fontSize: '12px', color: '#64748b' },
  tableCard: { background: 'white', borderRadius: '12px', border: '1px solid #e5e7eb', padding: '20px' },
  table: { width: '100%', borderCollapse: 'collapse' },
  th: { padding: '12px', textAlign: 'left', fontSize: '11px', fontWeight: 600, color: '#64748b', textTransform: 'uppercase', borderBottom: '1px solid #f1f5f9' },
  tr: { borderBottom: '1px solid #f1f5f9' },
  td: { padding: '12px', fontSize: '13px', color: '#334155' },
  code: { padding: '2px 6px', background: '#f1f5f9', borderRadius: '4px', fontSize: '11px' },
};
