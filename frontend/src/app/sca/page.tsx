'use client';
import React, { useEffect, useState } from "react";
import { Modal } from "../../components/shared/Modal";

interface SCACheck {
  policy_id: string;
  id: number;
  title: string;
  result: 'passed' | 'failed';
  reason?: string;
  score?: number;
  pass_count?: number;
  fail_count?: number;
  agent_name?: string;
  agent_id?: string;
}

interface SCADetail {
  id: number;
  title: string;
  description: string;
  result: 'passed' | 'failed';
  rationale: string;
  compliance: string[];
}

export default function SCAPage() {
  const [data, setData] = useState<SCACheck[]>([]);
  const [stats, setStats] = useState({ total: 0, passed: 0, failed: 0 });
  const [loading, setLoading] = useState(true);
  const [selectedPolicy, setSelectedPolicy] = useState<{ title: string; agent_name: string; policy_id: string; agent_id: string } | null>(null);
  const [detailChecks, setDetailChecks] = useState<SCADetail[]>([]);
  const [detailLoading, setDetailLoading] = useState(false);

  useEffect(() => {
    fetch('/api/wazuh/sca/summary')
      .then(res => res.json())
      .then((res) => {
        setData(res.checks || []);
        if (res.total !== undefined) {
          setStats({
            total: res.total,
            passed: res.passed || 0,
            failed: res.failed || 0
          });
        }
        setLoading(false);
      })
      .catch(err => {
        console.error("SCA Fetch Error:", err);
        setLoading(false);
      });
  }, []);

  const openPolicyDetail = async (check: SCACheck) => {
    setSelectedPolicy({ title: check.title, agent_name: check.agent_name || '', policy_id: check.policy_id, agent_id: check.agent_id || '' });
    setDetailLoading(true);
    try {
      const res = await fetch(`/api/wazuh/sca/${check.agent_id}/checks?policy_id=${check.policy_id}`);
      if (!res.ok) throw new Error('Failed to load');
      const data = await res.json();
      setDetailChecks(data.checks || []);
    } catch {
      setDetailChecks([]);
    }
    setDetailLoading(false);
  };

  const closeDetail = () => {
    setSelectedPolicy(null);
    setDetailChecks([]);
  };

  return (
    <div className="container">
      <div className="header-row">
        <h1>Security Configuration Assessment</h1>
        <p className="subtitle">Continuously monitor agents for misconfigurations</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon gray"><span className="icon-text">P</span></div>
          <div className="stat-info">
            <h3>Total Policies</h3>
            <p className="big-num">{stats.total}</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon green"><span className="icon-text">P</span></div>
          <div className="stat-info">
            <h3>Passing</h3>
            <p className="big-num green-text">{stats.passed}</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon red"><span className="icon-text">F</span></div>
          <div className="stat-info">
            <h3>Failing</h3>
            <p className="big-num red-text">{stats.failed}</p>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon blue"><span className="icon-text">%</span></div>
          <div className="stat-info">
            <h3>Compliance Rate</h3>
            <p className="big-num blue-text">
              {stats.total > 0 ? Math.round((stats.passed / stats.total) * 100) : 0}%
            </p>
          </div>
        </div>
      </div>

      <div className="premium-table-wrapper">
        <table className="sca-table">
          <thead>
            <tr>
              <th>Policy / Requirement</th>
              <th>Agent</th>
              <th>Status</th>
              <th>Pass / Fail Checks</th>
              <th>Score</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
              <tr><td colSpan={5} className="loading-cell">Loading configuration checks...</td></tr>
            ) : data.length > 0 ? (
              data.map((check, index) => (
                <tr key={`check-${index}`} className="clickable-row" onClick={() => openPolicyDetail(check)}>
                  <td>
                    <div className="policy-info">
                      <span className="policy-title">{check.title}</span>
                      <span className="policy-id">{check.policy_id}</span>
                    </div>
                  </td>
                  <td>
                    <span className="agent-badge">{check.agent_name || 'Unknown'}</span>
                  </td>
                  <td>
                    <span className={`status-badge ${check.result}`}>
                      {check.result.toUpperCase()}
                    </span>
                  </td>
                  <td>
                    <div className="check-counts">
                      <span className="pass-count">{check.pass_count || 0} passed</span>
                      <span className="fail-count">{check.fail_count || 0} failed</span>
                    </div>
                  </td>
                  <td>
                    <div className="score-wrapper">
                      <div className="score-bar-bg">
                        <div
                          className={`score-bar-fill ${check.result}`}
                          style={{ width: `${check.score || 0}%` }}
                        ></div>
                      </div>
                      <span className="score-text">{check.score || 0}%</span>
                    </div>
                  </td>
                </tr>
              ))
            ) : (
              <tr><td colSpan={5} className="empty-cell">No SCA data found. Ensure agents have run a scan.</td></tr>
            )}
          </tbody>
        </table>
      </div>

      <Modal
        isOpen={!!selectedPolicy}
        onClose={closeDetail}
        title={selectedPolicy?.title || 'Policy Details'}
        size="xl"
      >
        {selectedPolicy && (
          <div style={{ marginBottom: 16, color: '#64748b', fontSize: 14 }}>
            Policy: <strong>{selectedPolicy.policy_id}</strong> &mdash; Agent: <strong>{selectedPolicy.agent_name}</strong>
          </div>
        )}
        {detailLoading ? (
          <div style={{ padding: '40px', textAlign: 'center', color: '#64748b' }}>Loading checks...</div>
        ) : detailChecks.length === 0 ? (
          <div style={{ padding: '40px', textAlign: 'center', color: '#64748b' }}>No individual check data available for this policy.</div>
        ) : (
          <div style={{ maxHeight: '60vh', overflowY: 'auto' }}>
            <table className="detail-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Title</th>
                  <th>Result</th>
                  <th>Rationale</th>
                </tr>
              </thead>
              <tbody>
                {detailChecks.map((check, i) => (
                  <tr key={check.id || i}>
                    <td style={{ fontSize: 12, color: '#94a3b8', width: 40 }}>{check.id}</td>
                    <td style={{ maxWidth: 350 }}>
                      <div style={{ fontWeight: 500, color: '#0f172a' }}>{check.title}</div>
                      {check.description && <div style={{ fontSize: 12, color: '#64748b', marginTop: 2 }}>{check.description}</div>}
                    </td>
                    <td style={{ width: 100 }}>
                      <span className={`detail-badge ${check.result}`}>
                        {check.result.toUpperCase()}
                      </span>
                    </td>
                    <td style={{ fontSize: 12, color: '#64748b', maxWidth: 300, lineHeight: 1.4 }}>
                      {check.rationale || '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Modal>

      <style jsx>{`
        .container {
          padding: 32px;
          background: #f8fafc;
          min-height: 100vh;
        }

        .header-row {
          margin-bottom: 32px;
        }

        h1 {
          font-size: 28px;
          font-weight: 800;
          color: #0f172a;
          margin: 0 0 8px 0;
          letter-spacing: -0.02em;
        }

        .subtitle {
          font-size: 14px;
          color: #64748b;
          margin: 0;
        }

        .stats-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
          gap: 20px;
          margin-bottom: 32px;
        }

        .stat-card {
          background: #ffffff;
          padding: 24px;
          border-radius: 16px;
          border: 1px solid rgba(0,0,0,0.04);
          box-shadow: 0 4px 15px rgba(0,0,0,0.02);
          display: flex;
          align-items: center;
          gap: 20px;
          transition: transform 0.2s;
        }

        .stat-card:hover {
          transform: translateY(-2px);
          box-shadow: 0 8px 25px rgba(0,0,0,0.04);
        }

        .stat-icon {
          width: 54px;
          height: 54px;
          border-radius: 14px;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 20px;
          font-weight: 800;
          color: #0f172a;
        }

        .icon-text { font-size: 20px; font-weight: 800; }
        .stat-icon.gray { background: #f1f5f9; }
        .stat-icon.green { background: #dcfce7; }
        .stat-icon.red { background: #fee2e2; }
        .stat-icon.blue { background: #e0e7ff; }

        .stat-info h3 {
          font-size: 13px;
          font-weight: 600;
          color: #64748b;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          margin: 0 0 4px 0;
        }

        .big-num {
          font-size: 28px;
          font-weight: 800;
          color: #0f172a;
          margin: 0;
        }
        .green-text { color: #10b981; }
        .red-text { color: #ef4444; }
        .blue-text { color: #3b82f6; }

        .premium-table-wrapper {
          background: #ffffff;
          border-radius: 16px;
          border: 1px solid rgba(0,0,0,0.04);
          box-shadow: 0 4px 20px rgba(0,0,0,0.02);
          overflow: hidden;
        }

        .sca-table {
          width: 100%;
          border-collapse: collapse;
          text-align: left;
        }

        .sca-table th {
          background: #f8fafc;
          padding: 16px 24px;
          font-size: 12px;
          font-weight: 700;
          color: #64748b;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          border-bottom: 1px solid #e2e8f0;
        }

        .sca-table td {
          padding: 20px 24px;
          border-bottom: 1px solid #f1f5f9;
          vertical-align: middle;
        }

        .sca-table tr:last-child td {
          border-bottom: none;
        }

        .clickable-row { cursor: pointer; }
        .clickable-row:hover td {
          background: #f0f7ff;
        }

        .policy-info {
          display: flex;
          flex-direction: column;
          gap: 6px;
        }

        .policy-title {
          font-size: 14px;
          font-weight: 600;
          color: #0f172a;
        }

        .policy-id {
          font-family: monospace;
          font-size: 12px;
          color: #94a3b8;
        }

        .agent-badge {
          display: inline-block;
          padding: 6px 12px;
          background: #f1f5f9;
          color: #475569;
          border-radius: 8px;
          font-size: 13px;
          font-weight: 600;
        }

        .check-counts {
          display: flex;
          gap: 12px;
          font-size: 13px;
          font-weight: 500;
        }

        .pass-count { color: #10b981; }
        .fail-count { color: #ef4444; }

        .score-wrapper {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .score-bar-bg {
          width: 120px;
          height: 8px;
          background: #e2e8f0;
          border-radius: 4px;
          overflow: hidden;
        }

        .score-bar-fill {
          height: 100%;
          border-radius: 4px;
          transition: width 0.5s ease;
        }

        .score-bar-fill.passed { background: #10b981; }
        .score-bar-fill.failed { background: #ef4444; }

        .score-text {
          font-size: 13px;
          font-weight: 700;
          color: #0f172a;
          width: 40px;
        }

        .status-badge {
          padding: 6px 14px;
          border-radius: 20px;
          font-size: 12px;
          font-weight: 700;
          letter-spacing: 0.05em;
        }

        .status-badge.passed {
          background: #dcfce7;
          color: #166534;
          border: 1px solid #bbf7d0;
        }

        .status-badge.failed {
          background: #fee2e2;
          color: #991b1b;
          border: 1px solid #fecaca;
        }

        .loading-cell, .empty-cell {
          text-align: center;
          color: #64748b;
          padding: 40px !important;
          font-size: 14px;
        }

        :global(.detail-table) {
          width: 100%;
          border-collapse: collapse;
        }

        :global(.detail-table th) {
          background: #f8fafc;
          padding: 12px 16px;
          font-size: 11px;
          font-weight: 700;
          color: #64748b;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          text-align: left;
          border-bottom: 2px solid #e2e8f0;
          position: sticky;
          top: 0;
          z-index: 1;
        }

        :global(.detail-table td) {
          padding: 12px 16px;
          border-bottom: 1px solid #f1f5f9;
          font-size: 13px;
          vertical-align: top;
        }

        :global(.detail-table tr:hover td) {
          background: #f8fafc;
        }

        :global(.detail-badge) {
          display: inline-block;
          padding: 3px 10px;
          border-radius: 12px;
          font-size: 11px;
          font-weight: 700;
          letter-spacing: 0.03em;
        }

        :global(.detail-badge.passed) {
          background: #dcfce7;
          color: #166534;
        }

        :global(.detail-badge.failed) {
          background: #fee2e2;
          color: #991b1b;
        }
      `}</style>
    </div>
  );
}
