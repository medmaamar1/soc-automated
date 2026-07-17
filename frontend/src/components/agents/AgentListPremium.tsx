import React, { useEffect, useState } from 'react';

interface Agent {
  id: string;
  name: string;
  ip: string;
  status: string;
  os: {
    name: string;
    version: string;
    platform: string;
  };
  version: string;
  lastKeepAlive: string;
  health: {
    score: number;
    issues: string[];
  };
}

export default function AgentListPremium() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showAdd, setShowAdd] = useState(false);
  const [newAgent, setNewAgent] = useState({ name: '', ip: '' });
  const [selectedAgent, setSelectedAgent] = useState<string | null>(null);
  interface Inventory {
    hardware?: {
      cpu?: { name?: string; cores?: number };
      ram?: { total?: number };
    };
    os?: { name?: string; version?: string; kernel?: string };
    packages?: { name: string; version: string }[];
  }
  const [inventory, setInventory] = useState<Inventory | null>(null);

  useEffect(() => {
    const btn = document.getElementById('deploy-agent-btn');
    if (btn) {
      btn.onclick = () => setShowAdd(true);
    }
    return () => {
      if (btn) btn.onclick = null;
    };
  }, []);

  useEffect(() => {
    fetchAgents();
  }, []);

  const fetchAgents = async () => {
    setLoading(true);
    try {
      const response = await fetch(`/api/wazuh/agents`);
      if (!response.ok) throw new Error('Failed to fetch agents');
      const data = await response.json();
      const items = Array.isArray(data) ? data : (Array.isArray(data.affected_items) ? data.affected_items : []);

      const enriched = items.map((item: any) => ({
        id: item.id,
        name: item.name,
        ip: item.ip,
        status: item.status,
        os: {
          name: item.os?.name || 'Unknown',
          version: item.os?.version || '',
          platform: item.os?.platform || '',
        },
        version: item.version,
        lastKeepAlive: item.lastKeepAlive,
        health: {
          score: item.status === 'active' ? 98 : 0,
          issues: item.status === 'active' ? [] : ['Agent is disconnected'],
        },
      }));
      setAgents(enriched);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  };

  const fetchInventory = async (id: string) => {
    try {
      const [hw, os, pkgs] = await Promise.all([
        fetch(`/api/wazuh/agents/${id}/hardware`).then(r => r.json()),
        fetch(`/api/wazuh/agents/${id}/os`).then(r => r.json()),
        fetch(`/api/wazuh/agents/${id}/packages?limit=5`).then(r => r.json()),
      ]);
      setInventory({
        hardware: hw.affected_items?.[0] || hw,
        os: os.affected_items?.[0] || os,
        packages: pkgs.affected_items || pkgs,
      });
    } catch (err) {
      console.error('Failed to fetch inventory', err);
    }
  };

  const handleAgentClick = (id: string) => {
    setSelectedAgent(id);
    fetchInventory(id);
  };

  const handleAddAgent = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    try {
      const response = await fetch(`/api/wazuh/agents`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newAgent),
      });
      if (!response.ok) throw new Error('Failed to add agent');
      setShowAdd(false);
      setNewAgent({ name: '', ip: '' });
      fetchAgents();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleDeleteAgent = async (id: string, e: React.MouseEvent<HTMLButtonElement>) => {
    e.stopPropagation();
    if (!window.confirm('Delete this agent?')) return;
    try {
      const response = await fetch(`/api/wazuh/agents/${id}`, { method: 'DELETE' });
      if (!response.ok) throw new Error('Failed to delete agent');
      fetchAgents();
      if (selectedAgent === id) setSelectedAgent(null);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  return (
    <div className="premium-agent-panel">
      {/* Inventory Sidebar */}
      {selectedAgent && (
        <div className="inventory-drawer">
          <div className="drawer-header">
            <h3>System Inventory</h3>
            <button onClick={() => setSelectedAgent(null)} className="btn-close">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M18 6L6 18M6 6l12 12" />
              </svg>
            </button>
          </div>
          <div className="drawer-content">
            {inventory ? (
              <>
                <div className="inv-group">
                  <label>Hardware Architecture</label>
                  <p>{inventory.hardware?.cpu?.name || 'Loading...'} ({inventory.hardware?.cpu?.cores || 0} Cores)</p>
                  <p>RAM: {Math.round((inventory.hardware?.ram?.total || 0) / 1024 / 1024)} GB</p>
                </div>
                <div className="inv-group">
                  <label>Operating System</label>
                  <p>{inventory.os?.name} {inventory.os?.version}</p>
                  <p>Kernel: {inventory.os?.kernel}</p>
                </div>
                <div className="inv-group">
                  <label>Recent Packages</label>
                  {inventory.packages?.map((pkg: { name: string; version: string }) => (
                    <div key={pkg.name} className="pkg-item">
                      <span>{pkg.name}</span>
                      <small>{pkg.version}</small>
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <p>Loading details...</p>
            )}
          </div>
        </div>
      )}

      {/* Modal for adding agent */}
      {showAdd && (
        <div className="modal-overlay">
          <form className="premium-add-form" onSubmit={handleAddAgent}>
            <h2>Deploy New Agent</h2>
            <div className="input-group">
              <label>Agent Name</label>
              <input
                type="text"
                placeholder="e.g. sentinel-01"
                value={newAgent.name}
                onChange={e => setNewAgent({ ...newAgent, name: e.target.value })}
                required
              />
            </div>
            <div className="input-group">
              <label>IP Address</label>
              <input
                type="text"
                placeholder="e.g. 192.168.1.100"
                value={newAgent.ip}
                onChange={e => setNewAgent({ ...newAgent, ip: e.target.value })}
                required
              />
            </div>
            <div className="form-actions">
              <button type="button" className="btn-cancel" onClick={() => setShowAdd(false)}>Cancel</button>
              <button type="submit" className="btn-submit">Deploy Agent</button>
            </div>
          </form>
        </div>
      )}

      {/* Main Content */}
      {loading ? (
        <div className="premium-loading">
          <div className="spinner"></div>
          <span>Synchronizing agents...</span>
        </div>
      ) : error ? (
        <div className="premium-error">{error}</div>
      ) : agents.length === 0 ? (
        <div className="premium-empty">
          <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
            <path d="M12 8v4M12 16h.01"/>
          </svg>
          <h3>No Agents Found</h3>
          <p>Connect your Wazuh server to see deployed agents, or deploy a new agent using the button above.</p>
        </div>
      ) : (
        <div className="table-container">
          <table className="premium-table">
            <thead>
              <tr>
                <th>Agent Identification</th>
                <th>Network IP</th>
                <th>Current Status</th>
                <th>Health Score</th>
                <th>System / OS</th>
                <th>Version</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {agents.map(agent => (
                <tr
                  key={agent.id}
                  className={`premium-row ${selectedAgent === agent.id ? 'selected' : ''}`}
                  onClick={() => handleAgentClick(agent.id)}
                >
                  <td>
                    <div className="agent-identity">
                      <span className="agent-name">{agent.name}</span>
                      <span className="agent-id">ID: {agent.id}</span>
                    </div>
                  </td>
                  <td><span className="ip-badge">{agent.ip}</span></td>
                  <td>
                    <span className={`status-pill ${agent.status.toLowerCase()}`}>
                      <span className="dot"></span>
                      {agent.status}
                    </span>
                  </td>
                  <td>
                    <div className="health-score-cell">
                      <span className={`score-val ${agent.health.score > 80 ? 'good' : 'bad'}`}>
                        {agent.health.score}%
                      </span>
                    </div>
                  </td>
                  <td>
                    <div className="os-cell">
                      <span className="os-name">{agent.os.name}</span>
                      <span className="os-ver">{agent.os.version}</span>
                    </div>
                  </td>
                  <td><span className="ver-badge">v{agent.version}</span></td>
                  <td>
                    <button className="premium-delete-btn" onClick={e => handleDeleteAgent(agent.id, e)}>
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M3 6h18m-2 0v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6m3 0V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2" />
                      </svg>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <style jsx>{`
        .premium-agent-panel {
          width: 100%;
          min-height: 400px;
          position: relative;
        }

        .inventory-drawer {
          position: fixed;
          top: 0; right: 0; bottom: 0;
          width: 400px;
          background: white;
          box-shadow: -10px 0 30px rgba(0, 0, 0, 0.05);
          z-index: 1100;
          padding: 32px;
          display: flex;
          flex-direction: column;
          gap: 24px;
          animation: slideIn 0.3s ease;
        }

        @keyframes slideIn {
          from { transform: translateX(100%); }
          to { transform: translateX(0); }
        }

        .drawer-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .drawer-header h3 {
          font-size: 1.25rem;
          font-weight: 800;
          color: #0f172a;
        }

        .btn-close {
          background: none;
          border: none;
          cursor: pointer;
          color: #94a3b8;
        }

        .inv-group {
          margin-bottom: 24px;
        }

        .inv-group label {
          display: block;
          font-size: 11px;
          text-transform: uppercase;
          font-weight: 800;
          color: #64748b;
          margin-bottom: 8px;
        }

        .inv-group p {
          font-size: 14px;
          color: #1e293b;
          font-weight: 600;
          margin: 4px 0;
        }

        .pkg-item {
          display: flex;
          justify-content: space-between;
          font-size: 12px;
          padding: 6px 0;
          border-bottom: 1px solid #f8fafc;
        }

        .table-container {
          background: white;
          border-radius: 20px;
          border: 1px solid #f1f5f9;
          box-shadow: 0 4px 24px rgba(0, 0, 0, 0.02);
          overflow: hidden;
        }

        .premium-table {
          width: 100%;
          border-collapse: collapse;
          font-family: 'Plus Jakarta Sans', sans-serif;
        }

        .premium-table th {
          background: #fcfdfe;
          color: #64748b;
          font-size: 12px;
          font-weight: 700;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          padding: 20px 24px;
          text-align: left;
          border-bottom: 1px solid #f1f5f9;
        }

        .premium-table td {
          padding: 20px 24px;
          border-bottom: 1px solid #f8fafc;
          vertical-align: middle;
        }

        .premium-row {
          transition: all 0.2s ease;
          cursor: pointer;
        }

        .premium-row:hover { background: #fcfdfe; }
        .premium-row.selected { background: #f0f7ff; }

        .agent-identity {
          display: flex;
          flex-direction: column;
          gap: 2px;
        }

        .agent-name {
          font-weight: 700;
          color: #0f172a;
          font-size: 15px;
        }

        .agent-id {
          font-size: 12px;
          color: #94a3b8;
          font-weight: 500;
        }

        .ip-badge {
          background: #f1f5f9;
          color: #475569;
          padding: 4px 10px;
          border-radius: 8px;
          font-size: 13px;
          font-weight: 600;
          font-family: monospace;
        }

        .status-pill {
          display: inline-flex;
          align-items: center;
          gap: 6px;
          padding: 6px 12px;
          border-radius: 20px;
          font-size: 12px;
          font-weight: 700;
          text-transform: capitalize;
        }

        .status-pill.active { background: #ecfdf5; color: #059669; }
        .status-pill.disconnected { background: #fef2f2; color: #dc2626; }
        .status-pill .dot {
          width: 6px;
          height: 6px;
          border-radius: 50%;
          background: currentColor;
        }

        .health-score-cell {
          display: flex;
          align-items: center;
        }

        .score-val {
          font-size: 14px;
          font-weight: 800;
          padding: 2px 8px;
          border-radius: 6px;
        }

        .score-val.good { color: #10b981; background: #ecfdf5; }
        .score-val.bad { color: #ef4444; background: #fef2f2; }

        .os-cell {
          display: flex;
          flex-direction: column;
        }

        .os-name {
          font-weight: 600;
          color: #334155;
          font-size: 14px;
        }

        .os-ver {
          font-size: 12px;
          color: #94a3b8;
        }

        .ver-badge {
          color: #64748b;
          font-size: 13px;
          font-weight: 600;
        }

        .premium-delete-btn {
          background: transparent;
          color: #94a3b8;
          border: none;
          padding: 8px;
          border-radius: 10px;
          cursor: pointer;
          transition: all 0.2s;
        }

        .premium-delete-btn:hover {
          background: #fef2f2;
          color: #ef4444;
        }

        .modal-overlay {
          position: fixed;
          top: 0; left: 0; right: 0; bottom: 0;
          background: rgba(15, 23, 42, 0.4);
          backdrop-filter: blur(8px);
          display: flex;
          align-items: center;
          justify-content: center;
          z-index: 2000;
          animation: modalFadeIn 0.3s ease;
        }

        @keyframes modalFadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }

        .premium-add-form {
          background: white;
          padding: 40px;
          border-radius: 24px;
          width: 480px;
          box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
        }

        .premium-add-form h2 {
          margin: 0 0 24px;
          font-size: 24px;
          font-weight: 800;
          color: #0f172a;
        }

        .input-group {
          margin-bottom: 20px;
        }

        .input-group label {
          display: block;
          font-size: 12px;
          font-weight: 700;
          color: #64748b;
          text-transform: uppercase;
          margin-bottom: 8px;
        }

        .input-group input {
          width: 100%;
          padding: 12px 16px;
          border-radius: 12px;
          border: 1.5px solid #e2e8f0;
          font-size: 15px;
          font-weight: 500;
          transition: border-color 0.2s;
          box-sizing: border-box;
        }

        .input-group input:focus {
          border-color: #3b82f6;
          outline: none;
        }

        .form-actions {
          display: flex;
          gap: 12px;
          margin-top: 32px;
        }

        .btn-cancel {
          flex: 1;
          background: #f8fafc;
          border: none;
          padding: 14px;
          border-radius: 12px;
          font-weight: 700;
          color: #64748b;
          cursor: pointer;
        }

        .btn-submit {
          flex: 2;
          background: #0f172a;
          border: none;
          padding: 14px;
          border-radius: 12px;
          font-weight: 700;
          color: white;
          cursor: pointer;
        }

        .premium-loading {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 16px;
          padding: 60px;
          color: #64748b;
          font-weight: 600;
        }

        .spinner {
          width: 32px;
          height: 32px;
          border: 3px solid #f1f5f9;
          border-top-color: #3b82f6;
          border-radius: 50%;
          animation: spin 1s linear infinite;
        }

        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        .premium-error {
          padding: 24px;
          color: #dc2626;
          background: #fef2f2;
          border-radius: 12px;
          font-weight: 600;
        }

        .premium-empty {
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          padding: 80px 40px;
          text-align: center;
          background: white;
          border-radius: 20px;
          border: 1px solid #f1f5f9;
        }

        .premium-empty svg {
          color: #94a3b8;
          margin-bottom: 24px;
        }

        .premium-empty h3 {
          margin: 0 0 12px;
          font-size: 20px;
          font-weight: 700;
          color: #1e293b;
        }

        .premium-empty p {
          margin: 0;
          font-size: 14px;
          color: #64748b;
          max-width: 400px;
          line-height: 1.6;
        }
      `}</style>
    </div>
  );
}