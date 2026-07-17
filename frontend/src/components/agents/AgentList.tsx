'use client';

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
}

export default function AgentList() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchAgents();
  }, []);

  const fetchAgents = async () => {
    try {
      setLoading(true);
      const response = await fetch(`/api/wazuh/agents`);
      if (!response.ok) throw new Error('Failed to fetch agents');
      const data = await response.json();
      
      // Map Wazuh API response to our interface
      type WazuhAgent = {
        id: string;
        name: string;
        ip: string;
        status: string;
        os?: {
          name?: string;
          version?: string;
          platform?: string;
        };
        version: string;
        lastKeepAlive: string;
      };
      const mappedAgents = data.affected_items.map((item: WazuhAgent) => ({
        id: item.id,
        name: item.name,
        ip: item.ip,
        status: item.status,
        os: {
          name: item.os?.name || 'Unknown',
          version: item.os?.version || '',
          platform: item.os?.platform || ''
        },
        version: item.version,
        lastKeepAlive: item.lastKeepAlive
      }));
      setAgents(mappedAgents);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="loading">Loading agents...</div>;
  if (error) return <div className="error">Error: {error}</div>;

  return (
    <div className="agent-list-container">
      <div className="panel-header">
        <h3>Connected Agents</h3>
        <span className="count">{agents.length} total</span>
      </div>
      
      <div className="table-wrapper">
        <table className="agents-table">
          <thead>
            <tr>
              <th>Agent</th>
              <th>IP Address</th>
              <th>Status</th>
              <th>OS / Platform</th>
              <th>Version</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {agents.map(agent => (
              <tr key={agent.id}>
                <td>
                  <div className="agent-name">{agent.name}</div>
                  <div className="agent-id">ID: {agent.id}</div>
                </td>
                <td>{agent.ip}</td>
                <td>
                  <span className={`status-badge ${agent.status.toLowerCase()}`}>
                    {agent.status}
                  </span>
                </td>
                <td>
                  <div className="os-info">{agent.os.name}</div>
                  <div className="os-version">{agent.os.version}</div>
                </td>
                <td>{agent.version}</td>
                <td>
                   <button className="btn-icon" title="View Details">
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
                   </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <style jsx>{`
        .agent-list-container { width: 100%; }
        .panel-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; }
        .count { font-size: 12px; color: #64748b; background: #f1f5f9; padding: 2px 8px; border-radius: 10px; font-weight: 600; }
        
        .table-wrapper { overflow-x: auto; }
        .agents-table { width: 100%; border-collapse: collapse; }
        th { text-align: left; font-size: 11px; text-transform: uppercase; color: #64748b; padding: 12px; border-bottom: 1px solid #f1f5f9; letter-spacing: 0.05em; }
        td { padding: 16px 12px; border-bottom: 1px solid #f1f5f9; font-size: 13px; vertical-align: middle; }
        
        .agent-name { font-weight: 600; color: #0f172a; }
        .agent-id { font-size: 11px; color: #94a3b8; }
        
        .status-badge { font-size: 10px; font-weight: 800; padding: 4px 8px; border-radius: 6px; text-transform: uppercase; display: inline-block; }
        .status-badge.active { background: #ecfdf5; color: #10b981; }
        .status-badge.disconnected { background: #fff7ed; color: #f59e0b; }
        .status-badge.never_connected { background: #fef2f2; color: #ef4444; }
        .status-badge.pending { background: #eff6ff; color: #3b82f6; }

        .os-info { font-weight: 500; color: #334155; }
        .os-version { font-size: 11px; color: #94a3b8; }

        .btn-icon { background: none; border: none; color: #64748b; cursor: pointer; padding: 4px; border-radius: 4px; transition: all 0.2s; }
        .btn-icon:hover { background: #f1f5f9; color: #2563eb; }

        .loading, .error { padding: 40px; text-align: center; color: #64748b; font-size: 14px; }
        .error { color: #ef4444; background: #fef2f2; border-radius: 8px; }
      `}</style>
    </div>
  );
}
