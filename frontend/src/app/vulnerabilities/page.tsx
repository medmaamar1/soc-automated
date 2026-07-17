'use client';

import React, { useState, useEffect } from 'react';
import PatchDetailsModal from '../../components/vulnerabilities/PatchDetailsModal';
import VulnerabilitySummary from '../../components/vulnerabilities/VulnerabilitySummary';

export default function VulnerabilitiesPage() {
  const [agentsList, setAgentsList] = useState<any[]>([]);
  const [selectedAgentId, setSelectedAgentId] = useState<string>('');
  const [cves, setCves] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  // Stats
  const totalCves = cves.length;
  const criticalCves = cves.filter(c => c.severity === 'Critical' || (c.score && c.score >= 9)).length;
  const highCves = cves.filter(c => c.severity === 'High' || (c.score && c.score >= 7 && c.score < 9)).length;

  const [modalOpen, setModalOpen] = useState(false);
  const [selectedCVE, setSelectedCVE] = useState<any | null>(null);

  useEffect(() => {
    fetch(`/api/wazuh/agents`)
      .then(res => res.json())
      .then((agents: any) => {
        const items = Array.isArray(agents) ? agents : agents.affected_items || [];
        const validAgents = items.filter((a: any) => a.id && a.id !== '000');
        setAgentsList(validAgents);
        if (validAgents.length > 0 && !validAgents.find((a: any) => a.id === selectedAgentId)) {
          setSelectedAgentId(validAgents[0].id);
        }
      })
      .catch(err => console.error("Failed to fetch agents", err));
  }, []);

  useEffect(() => {
    if (!selectedAgentId) return;
    setLoading(true);
    setCves([]);
    fetch(`/api/wazuh/vulnerability/${selectedAgentId}`)
      .then(res => res.json())
      .then(data => {
        setLoading(false);
        const rawItems = data?.data?.affected_items || data?.affected_items || (Array.isArray(data) ? data : []);
        const mapped = rawItems.map((item: any) => ({
          id: item.cve || item.name || 'Unknown',
          severity: item.severity || 'Unknown',
          score: item.cvss ? (item.cvss.cvss3?.base_score || item.cvss.cvss2?.base_score || 0) : 0,
          asset: item.agent_id || selectedAgentId,
          status: item.status || 'Fix available'
        }));
        setCves(mapped);
      })
      .catch(err => {
        console.error("Failed to fetch vulnerabilities", err);
        setLoading(false);
      });
  }, [selectedAgentId]);

  const handlePatchDetails = (cve: any) => {
    setSelectedCVE(cve);
    setModalOpen(true);
  };

  const handleCloseModal = () => {
    setModalOpen(false);
    setSelectedCVE(null);
  };

  return (
    <div className="vuln-page">
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '32px' }}>
        <h1 style={{ margin: 0 }}>Vulnerability Management</h1>
        <select 
          value={selectedAgentId} 
          onChange={(e) => setSelectedAgentId(e.target.value)}
          style={{ padding: '8px 12px', borderRadius: '8px', border: '1px solid #e2e8f0', background: 'white', fontWeight: '600', color: '#0f172a' }}
        >
          {agentsList.map(a => (
            <option key={a.id} value={a.id}>{a.name || a.id} ({a.id})</option>
          ))}
          {agentsList.length === 0 && <option value="">No agents available</option>}
        </select>
      </div>

      <div className="vuln-grid">
        <div className="main-panel panel">
          <div className="panel-header">
            <h3>Top Detected Vulnerabilities (NVD)</h3>
            <span className="info">Real-time</span>
          </div>
          
          <div className="cve-list">
            {loading ? (
              <div style={{ padding: '24px', textAlign: 'center', color: '#64748b' }}>Loading vulnerabilities...</div>
            ) : cves.length === 0 ? (
              <div style={{ padding: '48px 24px', textAlign: 'center', color: '#94a3b8', background: 'rgba(255,255,255,0.02)', borderRadius: '12px', border: '1px dashed #cbd5e1' }}>
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" style={{ marginBottom: '12px', opacity: 0.5 }}><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>
                <h3 style={{ margin: '0 0 8px 0', color: '#64748b' }}>No Vulnerabilities Detected</h3>
                <p style={{ margin: 0, fontSize: '13px' }}>The Wazuh vulnerability scanner did not return any CVEs for this agent.</p>
              </div>
            ) : (
              cves.map(cve => (
                <div key={cve.id} className="cve-item">
                  <div className="cve-id-box">
                    <div className="id">{cve.id}</div>
                    <div className="asset">Asset: {cve.asset}</div>
                  </div>
                  <div className="cve-score">
                     <div className="score-val" style={{ color: cve.score >= 9 ? '#ef4444' : '#f59e0b' }}>{cve.score}</div>
                     <div className="score-label">CVSS</div>
                  </div>
                  <div className="cve-status">
                     <span className="status-label">{cve.status}</span>
                  </div>
                  <button className="detail-btn" onClick={() => handlePatchDetails(cve)}>Patch Details</button>
                </div>
              ))
            )}
          </div>
        </div>

        <div className="side-panel">
          <div className="panel">
            <h3>Enterprise Overview</h3>
            <VulnerabilitySummary total={totalCves} critical={criticalCves} high={highCves} />
          </div>
          
          <div className="panel mt-gap report-card">
            <h3>Risk Summary</h3>
            <p>{totalCves} total vulnerabilities detected ({criticalCves} critical, {highCves} high).</p>
          </div>
        </div>
      </div>

      <PatchDetailsModal open={modalOpen} onClose={handleCloseModal} cve={selectedCVE} />
      <style jsx>{`
        .vuln-page { animation: fadeIn 0.4s ease-out; }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        h1 { font-size: 24px; font-weight: 800; color: var(--text); }

        .vuln-grid { display: grid; grid-template-columns: 2fr 1fr; gap: 24px; }
        .panel { background: var(--card); border: 1px solid var(--panel-border); border-radius: 12px; padding: 24px; }
        .panel-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 24px; }
        .panel h3 { font-size: 16px; margin: 0; }
        .info { font-size: 11px; color: var(--muted); }
        .mt-gap { margin-top: 24px; }

        .cve-list { display: flex; flex-direction: column; gap: 16px; }
        .cve-item {
          display: flex; align-items: center; gap: 24px; padding: 16px;
          background: rgba(255,255,255,0.02); border-radius: 12px; border: 1px solid var(--panel-border);
        }
        .cve-id-box { flex: 1; }
        .id { font-weight: 700; color: var(--text); font-size: 15px; }
        .asset { font-size: 12px; color: var(--muted); margin-top: 4px; }
        
        .cve-score { text-align: center; border-left: 1px solid var(--panel-border); padding-left: 24px; }
        .score-val { font-size: 20px; font-weight: 800; }
        .score-label { font-size: 10px; color: var(--muted); text-transform: uppercase; }

        .status-label { font-size: 12px; color: var(--accent); font-weight: 600; }
        .detail-btn { background: var(--card); border: 1px solid var(--accent); color: var(--accent); padding: 8px 16px; border-radius: 8px; font-size: 12px; font-weight: 600; cursor: pointer; transition: all 0.2s; }
        .detail-btn:hover { background: var(--accent); color: white; }

        .report-card strong { color: #f59e0b; }
        .report-card p { font-size: 13px; color: var(--muted); line-height: 1.6; margin: 16px 0; }
        .gen-btn { width: 100%; background: var(--accent); color: white; border: none; padding: 10px; border-radius: 8px; font-weight: 600; cursor: pointer; }
      `}</style>
    </div>
  );
}
