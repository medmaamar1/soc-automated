import React, { useEffect, useState } from 'react';

// Retro-futuristic fonts
import '@fontsource/orbitron/700.css';
import '@fontsource/share-tech-mono/400.css';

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

export default function AgentListRetro() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showAdd, setShowAdd] = useState(false);
  const [newAgent, setNewAgent] = useState({ name: '', ip: '' });

  useEffect(() => {
    fetchAgents();
  }, []);

  const fetchAgents = async () => {
    setLoading(true);
    try {
      const response = await fetch(`/api/wazuh/agents`);
      if (!response.ok) throw new Error('Failed to fetch agents');
      const data = await response.json();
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
      setAgents(data.affected_items.map((item: WazuhAgent) => ({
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
      })));
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  };

  const handleAddAgent = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const response = await fetch(`/api/wazuh/agents`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newAgent)
      });
      if (!response.ok) throw new Error('Failed to add agent');
      setShowAdd(false);
      setNewAgent({ name: '', ip: '' });
      fetchAgents();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  const handleDeleteAgent = async (id: string) => {
    if (!window.confirm('Delete this agent?')) return;
    try {
      const response = await fetch(`/api/wazuh/agents/${id}`, { method: 'DELETE' });
      if (!response.ok) throw new Error('Failed to delete agent');
      fetchAgents();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  return (
    <div className="retro-agent-panel">
      <div className="retro-header">
        <h1>WAZUH AGENTS</h1>
        <button className="retro-add-btn" onClick={() => setShowAdd(true)}>
          + Add Agent
        </button>
      </div>
      {showAdd && (
        <form className="retro-add-form" onSubmit={handleAddAgent}>
          <input
            type="text"
            placeholder="Agent Name"
            value={newAgent.name}
            onChange={e => setNewAgent({ ...newAgent, name: e.target.value })}
            required
          />
          <input
            type="text"
            placeholder="IP Address"
            value={newAgent.ip}
            onChange={e => setNewAgent({ ...newAgent, ip: e.target.value })}
            required
          />
          <button type="submit">Create</button>
          <button type="button" onClick={() => setShowAdd(false)}>Cancel</button>
        </form>
      )}
      {loading ? (
        <div className="retro-loading">Loading agents...</div>
      ) : error ? (
        <div className="retro-error">{error}</div>
      ) : (
        <table className="retro-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>IP</th>
              <th>Status</th>
              <th>OS</th>
              <th>Version</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {agents.map(agent => (
              <tr key={agent.id} className="retro-row">
                <td>{agent.id}</td>
                <td>{agent.name}</td>
                <td>{agent.ip}</td>
                <td><span className={`retro-status ${agent.status.toLowerCase()}`}>{agent.status}</span></td>
                <td>{agent.os.name} {agent.os.version}</td>
                <td>{agent.version}</td>
                <td>
                  <button className="retro-delete-btn" onClick={() => handleDeleteAgent(agent.id)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <style jsx>{`
        .retro-agent-panel {
          background: linear-gradient(135deg, #181c24 80%, #1a1f2b 100%);
          border: 2px solid #00ffe7;
          border-radius: 18px;
          box-shadow: 0 0 32px #00ffe7cc, 0 2px 32px #000a;
          padding: 2.5rem 2rem 2rem 2rem;
          margin: 2rem auto;
          max-width: 900px;
          font-family: 'Share Tech Mono', 'Orbitron', monospace;
          position: relative;
          overflow: hidden;
        }
        .retro-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 2rem;
        }
        .retro-header h1 {
          font-family: 'Orbitron', 'Share Tech Mono', monospace;
          font-size: 2.5rem;
          color: #00ffe7;
          letter-spacing: 0.15em;
          text-shadow: 0 0 8px #00ffe7, 0 0 2px #fff;
        }
        .retro-add-btn {
          background: #181c24;
          color: #00ffe7;
          border: 2px solid #00ffe7;
          border-radius: 8px;
          font-family: 'Orbitron', 'Share Tech Mono', monospace;
          font-size: 1.1rem;
          padding: 0.5rem 1.5rem;
          cursor: pointer;
          box-shadow: 0 0 12px #00ffe7aa;
          transition: background 0.2s, box-shadow 0.2s;
          animation: neon-pulse 1.5s infinite alternate;
        }
        .retro-add-btn:hover {
          background: #00ffe7;
          color: #181c24;
          box-shadow: 0 0 24px #00ffe7, 0 0 8px #fff;
        }
        @keyframes neon-pulse {
          0% { box-shadow: 0 0 8px #00ffe7aa; }
          100% { box-shadow: 0 0 32px #00ffe7cc, 0 0 16px #fff; }
        }
        .retro-add-form {
          display: flex;
          gap: 1rem;
          margin-bottom: 2rem;
          background: #23283a;
          padding: 1rem 1.5rem;
          border-radius: 10px;
          border: 1.5px solid #00ffe7;
          box-shadow: 0 0 12px #00ffe744;
        }
        .retro-add-form input {
          background: #10131a;
          color: #00ffe7;
          border: 1.5px solid #00ffe7;
          border-radius: 6px;
          padding: 0.5rem 1rem;
          font-family: 'Share Tech Mono', monospace;
          font-size: 1rem;
        }
        .retro-add-form button {
          background: #00ffe7;
          color: #181c24;
          border: none;
          border-radius: 6px;
          font-family: 'Orbitron', 'Share Tech Mono', monospace;
          font-size: 1rem;
          padding: 0.5rem 1.2rem;
          cursor: pointer;
          margin-left: 0.5rem;
          transition: background 0.2s, color 0.2s;
        }
        .retro-add-form button[type='button'] {
          background: #23283a;
          color: #00ffe7;
          border: 1.5px solid #00ffe7;
        }
        .retro-add-form button:hover {
          background: #00ffe7;
          color: #181c24;
        }
        .retro-loading, .retro-error {
          color: #00ffe7;
          font-family: 'Share Tech Mono', monospace;
          font-size: 1.2rem;
          margin: 2rem 0;
        }
        .retro-table {
          width: 100%;
          border-collapse: separate;
          border-spacing: 0 0.5rem;
          font-family: 'Share Tech Mono', monospace;
        }
        .retro-table th {
          background: #23283a;
          color: #00ffe7;
          font-size: 1rem;
          padding: 0.75rem 1rem;
          border-bottom: 2px solid #00ffe7;
          text-align: left;
        }
        .retro-table td {
          background: #181c24;
          color: #fff;
          font-size: 1rem;
          padding: 0.75rem 1rem;
          border-bottom: 1px solid #23283a;
          box-shadow: 0 2px 12px #00ffe722;
        }
        .retro-row {
          animation: scanline-in 0.7s cubic-bezier(.77,0,.18,1) both;
        }
        @keyframes scanline-in {
          0% { opacity: 0; transform: translateY(-24px) scaleY(0.8); filter: blur(4px); }
          100% { opacity: 1; transform: none; filter: none; }
        }
        .retro-status {
          padding: 0.2em 0.8em;
          border-radius: 8px;
          font-weight: bold;
          letter-spacing: 0.08em;
          background: #23283a;
          border: 1.5px solid #00ffe7;
          color: #00ffe7;
          box-shadow: 0 0 8px #00ffe7aa;
        }
        .retro-status.active {
          background: #00ffe7;
          color: #181c24;
        }
        .retro-delete-btn {
          background: #23283a;
          color: #ff3c7d;
          border: 1.5px solid #ff3c7d;
          border-radius: 6px;
          font-family: 'Orbitron', 'Share Tech Mono', monospace;
          font-size: 1rem;
          padding: 0.3rem 1rem;
          cursor: pointer;
          transition: background 0.2s, color 0.2s, box-shadow 0.2s;
        }
        .retro-delete-btn:hover {
          background: #ff3c7d;
          color: #fff;
          box-shadow: 0 0 16px #ff3c7d88;
        }
      `}</style>
    </div>
  );
}
