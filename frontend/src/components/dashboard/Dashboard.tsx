'use client';

import React, { useState, useEffect } from 'react';
import { DataError } from '../shared/DataError';
import KPICard from './KPICard';
import SeverityDonut from './SeverityDonut';
import TopRulesTable from './TopRulesTable';
import AgentStatus from '../agents/AgentStatus';
import DashboardControls from './DashboardControls';
import ManagerHealth from './ManagerHealth';
import KpiDrillDownModal from './KpiDrillDownModal';

interface DashboardStats {
  kpis: {
    total_alerts: number;
    critical_alerts: number;
    ai_detections: number;
    active_agents: number;
    events_processed: string;
  };
  severity_distribution: Array<{ name: string; value: number }>;
  top_rules: Array<{ rule: string; count: number; level: string }>;
}


export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [statsError, setStatsError] = useState<string | null>(null);
  const [timeRange, setTimeRange] = useState('24h');
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [drillDownKpi, setDrillDownKpi] = useState<{ type: string; title: string; value: string | number } | null>(null);

  const [mttr, setMttr] = useState('0s');

  const fetchStats = async () => {
    try {
      const [statsRes, mttrRes] = await Promise.all([
        fetch(`/api/wazuh/stats?time_range=${timeRange}`),
        fetch(`/api/wazuh/stats/mttr?time_range=${timeRange}`),
      ]);
      if (statsRes.ok) {
        const data = await statsRes.json();
        setStats(data);
      } else {
        console.error('DEBUG: Dashboard fetch failed', statsRes.status, statsRes.statusText);
        setStatsError('Failed to load dashboard statistics.');
      }
      if (mttrRes.ok) {
        const mttrData = await mttrRes.json();
        setMttr(mttrData.mttr || '0s');
      }
    } catch (err) {
      console.error('DEBUG: Failed to fetch dashboard stats', err);
      setStatsError('Failed to load dashboard statistics.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
    if (!autoRefresh) return;
    const interval = setInterval(fetchStats, 10000);
    return () => clearInterval(interval);
  }, [timeRange, autoRefresh]);




  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', color: '#8892b0' }}>
        Loading dashboard metrics...
      </div>
    );
  }

  return (
    <div className="dashboard">
      <div className="dashboard-header">
        <div className="header-left">
          <h1>Security Overview</h1>
          <p className="subtitle">Real-time monitoring and threat detection</p>
        </div>
        <DashboardControls 
          timeRange={timeRange} 
          onTimeRangeChange={setTimeRange} 
          onRefresh={fetchStats}
          autoRefresh={autoRefresh}
          onAutoRefreshChange={setAutoRefresh}
        />
      </div>

      {statsError ? (
        <DataError message={statsError} onRetry={fetchStats} />
      ) : (
        <div className="kpi-grid">
          <KPICard title="Total Alerts" value={stats?.kpis.total_alerts ?? 0} icon="bell" onClick={() => setDrillDownKpi({ type: 'total_alerts', title: 'Total Alerts', value: stats?.kpis.total_alerts ?? 0 })} />
          <KPICard title="Critical Alerts" value={stats?.kpis.critical_alerts ?? 0} icon="shield" variant="critical" onClick={() => setDrillDownKpi({ type: 'critical_alerts', title: 'Critical Alerts', value: stats?.kpis.critical_alerts ?? 0 })} />
          <KPICard title="AI Detections" value={stats?.kpis.ai_detections ?? 0} icon="brain" variant="warning" onClick={() => setDrillDownKpi({ type: 'ai_detections', title: 'AI Detections', value: stats?.kpis.ai_detections ?? 0 })} />
          <KPICard title="Active Agents" value={stats?.kpis.active_agents ?? 0} icon="activity" variant="info" onClick={() => setDrillDownKpi({ type: 'active_agents', title: 'Active Agents', value: stats?.kpis.active_agents ?? 0 })} />
          <KPICard title="Events Processed" value={stats?.kpis.events_processed ?? "0"} icon="database" onClick={() => setDrillDownKpi({ type: 'events_processed', title: 'Events Processed', value: stats?.kpis.events_processed ?? "0" })} />
          <KPICard title="MTTR" value={mttr} icon="clock" variant="success" onClick={() => setDrillDownKpi({ type: 'mttr', title: 'MTTR', value: mttr })} />
        </div>
      )}

      <div className="dashboard-grid">
        <div className="grid-main">
          <section className="chart-section card">
            <SeverityDonut data={stats?.severity_distribution} />
          </section>
          
          <section className="table-section card">
            <TopRulesTable data={stats?.top_rules} />
          </section>
        </div>

        <div className="grid-sidebar">
          <section className="status-section card">
            <AgentStatus />
          </section>
          
          <section className="manager-section card">
            <ManagerHealth />
          </section>
        </div>
      </div>

      {drillDownKpi && (
        <KpiDrillDownModal
          kpiType={drillDownKpi.type as any}
          kpiTitle={drillDownKpi.title}
          kpiValue={drillDownKpi.value}
          timeRange={timeRange}
          onClose={() => setDrillDownKpi(null)}
        />
      )}
      <style jsx>{`
        .dashboard {
          display: flex;
          flex-direction: column;
          gap: 24px;
        }
        .dashboard-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }
        .subtitle {
          color: #8892b0;
          font-size: 0.9rem;
          margin-top: 4px;
        }
        .kpi-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: 16px;
        }
        .dashboard-grid {
          display: grid;
          grid-template-columns: 2fr 1fr;
          gap: 24px;
        }
        .grid-main {
          display: flex;
          flex-direction: column;
          gap: 24px;
        }
        .grid-sidebar {
          display: flex;
          flex-direction: column;
          gap: 24px;
        }
        .card {
          background: #ffffff;
          border-radius: 12px;
          padding: 24px;
          border: 1px solid #e0e0e0;
          box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }
        .info-card h3 {
          margin-bottom: 16px;
          font-size: 1rem;
          color: #1a1a1a;
        }
        .health-item {
          display: flex;
          justify-content: space-between;
          padding: 12px 0;
          border-bottom: 1px solid #f0f0f0;
        }
        .health-item:last-child {
          border-bottom: none;
        }
        .health-item span:first-child {
          color: #666666;
        }
        .status-badge {
          padding: 2px 8px;
          border-radius: 4px;
          font-size: 0.8rem;
          font-weight: 600;
        }
        .status-ok {
          background: rgba(100, 255, 218, 0.1);
          color: #64ffda;
        }
        .status-warning {
          background: rgba(255, 167, 38, 0.1);
          color: #ffa726;
        }
        @media (max-width: 1200px) {
          .dashboard-grid {
            grid-template-columns: 1fr;
          }
        }
      `}</style>
    </div>
  );
}




