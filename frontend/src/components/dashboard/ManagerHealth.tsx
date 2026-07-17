'use client';

import React, { useState, useEffect } from 'react';

interface ManagerStatus {
  [service: string]: string;
}

interface ManagerInfo {
  version: string;
  installation_date: string;
  type: string;
  cluster: {
    name: string;
    node_name: string;
  };
}

export default function ManagerHealth() {
  const [status, setStatus] = useState<ManagerStatus | null>(null);
  const [info, setInfo] = useState<ManagerInfo | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    try {
      const [statusRes, infoRes] = await Promise.all([
        fetch(`/api/wazuh/manager/status`),
        fetch(`/api/wazuh/manager/info`)
      ]);

      if (statusRes.ok) {
        const data = await statusRes.json();
        const rawStatus = data.affected_items?.[0] || data;
        setStatus(rawStatus);
      }
      if (infoRes.ok) {
        const data = await infoRes.json();
        setInfo(data.affected_items?.[0] || data);
      }
    } catch (err) {
      console.error('Failed to fetch manager health', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  if (loading) return <div className="loading">Updating system status...</div>;

  const services = status ? Object.entries(status) : [];
  const coreServices = ['apid', 'authd', 'analysisd', 'remoted', 'syscheckd', 'db', 'monitord'];
  
  const core = services.filter(([svc]) => coreServices.some(c => svc.endsWith(c)));
  const others = services.filter(([svc]) => !coreServices.some(c => svc.endsWith(c)));

  const allRunning = core.every(([_, state]) => state === 'running');

  return (
    <div className="manager-health">
      <div className="health-card-modern">
        <div className="card-header">
           <div className="header-left">
              <div className={`status-icon-glow ${allRunning ? 'glow-green' : 'glow-red'}`}>
                 <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                    <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
                 </svg>
              </div>
              <div className="title-area">
                <h3>Wazuh Manager</h3>
                <span className="node-id">{info?.cluster?.node_name || 'unknown'}</span>
              </div>
           </div>
           <div className="header-right">
              <span className={`global-status-pill ${allRunning ? 'all-good' : 'has-issues'}`}>
                {allRunning ? 'ALL SYSTEMS OPERATIONAL' : 'SYSTEM ISSUES DETECTED'}
              </span>
           </div>
        </div>

        <div className="metric-row">
            <div className="metric-box">
                <span className="m-label">ENVIRONMENT</span>
                <span className="m-value">{info?.type?.toUpperCase() || 'N/A'}</span>
            </div>
            <div className="metric-box">
                <span className="m-label">VERSION</span>
                <span className="m-value">{info?.version || 'N/A'}</span>
            </div>
            <div className="metric-box">
                <span className="m-label">AVG LATENCY</span>
                <span className="m-value">N/A</span>
            </div>
        </div>

        <div className="service-section">
          <label>CORE SERVICES</label>
          <div className="service-grid">
            {core.map(([svc, state]) => (
              <div key={svc} className={`service-item ${state === 'running' ? 'is-up' : 'is-down'}`}>
                <div className="svc-top">
                  <span className="svc-tag">{svc.replace('wazuh-', '')}</span>
                  <div className={`svc-indicator ${state === 'running' ? 'up' : 'down'}`}></div>
                </div>
                <span className="svc-stateText">{state.toUpperCase()}</span>
              </div>
            ))}
          </div>
        </div>

        {others.length > 0 && (
          <div className="others-section">
            <details>
              <summary>Show Auxiliary Processes ({others.length})</summary>
              <div className="mini-grid">
                {others.map(([svc, state]) => (
                  <div key={svc} className="mini-item">
                    <span className="mini-name">{svc.replace('wazuh-', '')}</span>
                    <span className={`mini-status ${state === 'running' ? 'up' : 'down'}`}>{state}</span>
                  </div>
                ))}
              </div>
            </details>
          </div>
        )}
      </div>

      <style jsx>{`
        .manager-health {
          width: 100%;
          color: var(--text);
        }
        .health-card-modern {
          background: #ffffff;
          border: 1px solid #e2e8f0;
          border-radius: 16px;
          padding: 24px;
          box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
        }
        .card-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 24px;
        }
        .header-left {
          display: flex;
          gap: 16px;
          align-items: center;
        }
        .status-icon-glow {
          width: 48px;
          height: 48px;
          border-radius: 12px;
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
        }
        .glow-green {
          background: #10b981;
          box-shadow: 0 0 20px rgba(16, 185, 129, 0.4);
        }
        .glow-red {
          background: #ef4444;
          box-shadow: 0 0 20px rgba(239, 68, 68, 0.4);
        }
        .status-icon-glow svg { width: 28px; height: 28px; }
        
        .title-area h3 {
          margin: 0;
          font-size: 1.25rem;
          font-weight: 700;
          letter-spacing: -0.02em;
        }
        .node-id {
          font-size: 0.8rem;
          color: #94a3b8;
          font-family: ui-monospace, SFMono-Regular, monospace;
        }

        .global-status-pill {
          font-size: 0.7rem;
          font-weight: 800;
          padding: 6px 12px;
          border-radius: 99px;
          letter-spacing: 0.05em;
        }
        .all-good { background: rgba(16, 185, 129, 0.1); color: #10b981; border: 1px solid rgba(16, 185, 129, 0.2); }
        .has-issues { background: rgba(239, 68, 68, 0.1); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.2); }

        .metric-row {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 16px;
          margin-bottom: 24px;
        }
        .metric-box {
          background: #f8fafc;
          padding: 12px;
          border-radius: 10px;
          display: flex;
          flex-direction: column;
          gap: 4px;
        }
        .m-label { font-size: 0.6rem; color: #64748b; font-weight: 700; }
        .m-value { font-size: 0.95rem; font-weight: 600; color: var(--text); }

        .service-section label {
          display: block;
          font-size: 0.7rem;
          font-weight: 800;
          color: #475569;
          margin-bottom: 12px;
          letter-spacing: 0.1em;
        }
        .service-grid {
          display: grid;
          grid-template-columns: repeat(auto-fill, minmax(110px, 1fr));
          gap: 12px;
        }
        .service-item {
          background: #f8fafc;
          padding: 12px;
          border-radius: 12px;
          border: 1px solid #e2e8f0;
          transition: transform 0.2s;
        }
        .service-item:hover { transform: translateY(-2px); border-color: #334155; }
        .svc-top {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;
        }
        .svc-tag { font-size: 0.75rem; font-weight: 600; color: #94a3b8; }
        .svc-indicator { width: 8px; height: 8px; border-radius: 50%; }
        .svc-indicator.up { background: #10b981; box-shadow: 0 0 8px #10b981; }
        .svc-indicator.down { background: #ef4444; box-shadow: 0 0 8px #ef4444; }
        .svc-stateText { font-size: 0.65rem; font-weight: 800; color: #64748b; }

        .others-section {
          margin-top: 24px;
          padding-top: 16px;
          border-top: 1px solid #e2e8f0;
        }
        summary {
          font-size: 0.75rem;
          color: #64748b;
          cursor: pointer;
          user-select: none;
        }
        .mini-grid {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: 8px;
          margin-top: 12px;
        }
        .mini-item {
          display: flex;
          justify-content: space-between;
          padding: 4px 8px;
          background: #f8fafc;
          border-radius: 4px;
        }
        .mini-name { font-size: 0.7rem; color: #94a3b8; }
        .mini-status { font-size: 0.65rem; }
        .mini-status.up { color: #10b981; }
        .mini-status.down { color: #ef4444; }

        .loading {
          padding: 40px;
          text-align: center;
          color: #94a3b8;
          font-weight: 600;
          animation: pulse 2s infinite;
        }
        @keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.5; } 100% { opacity: 1; } }
      `}</style>
    </div>
  );
}

