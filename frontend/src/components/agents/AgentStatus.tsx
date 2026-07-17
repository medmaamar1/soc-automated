'use client';

import React, { useEffect, useState } from 'react';

interface Agent {
  status: string;
}

export default function AgentStatus() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAgents = async () => {
      try {
        const response = await fetch('/api/wazuh/agents');
        if (response.ok) {
          const data = await response.json();
          setAgents(Array.isArray(data) ? data : (data.affected_items || []));
        }
      } catch (err) {
        console.error('Failed to fetch agents for status', err);
      } finally {
        setLoading(false);
      }
    };
    fetchAgents();
  }, []);

  const getStats = () => {
    const active = agents.filter(a => a.status === 'active').length;
    const disconnected = agents.filter(a => a.status === 'disconnected').length;
    const never = agents.filter(a => a.status === 'never_connected').length;
    const total = agents.length || 1;

    return [
      { label: 'Active', count: active, color: '#10b981', percent: Math.round((active / total) * 100) },
      { label: 'Disconnected', count: disconnected, color: '#f59e0b', percent: Math.round((disconnected / total) * 100) },
      { label: 'Never connected', count: never, color: '#ef4444', percent: Math.round((never / total) * 100) },
    ];
  };

  const stats = getStats();
  const [showSidebar, setShowSidebar] = React.useState(false);
  const [sidebarPrompt, setSidebarPrompt] = React.useState("");

  const handleSparkClick = (s: typeof stats[0]) => {
    setSidebarPrompt(`Explain the status '${s.label}' (Count: ${s.count}, Percent: ${s.percent}%). What actions should a SOC analyst take for agents in this state?`);
    setShowSidebar(true);
  };

  if (loading) return <div style={{ fontSize: '12px', color: '#94a3b8' }}>Syncing agents...</div>;

  return (
    <div className="agent-status">
      <div className="status-grid">
        {stats.map(s => (
          <div key={s.label} className="status-box">
             <div className="status-header">
                <span className="dot" style={{ backgroundColor: s.color }}></span>
                <span className="label">{s.label}</span>
                <button
                  className="spark-btn"
                  title="Ask AI about this status"
                  onClick={() => handleSparkClick(s)}
                  style={{ marginLeft: 8, background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}
                >
                  <svg width="16" height="16" viewBox="0 0 20 20" fill="none">
                    <path d="M10 2l1.5 5H17l-4 3 1.5 5-4-3-4 3L7 10 3 7h5.5L10 2z" stroke="#3b82f6" strokeWidth="1.5" fill="#e0f2fe" />
                  </svg>
                </button>
             </div>
             <div className="status-value">{s.count}</div>
             <div className="progress">
                <div className="fill" style={{ width: `${s.percent}%`, backgroundColor: s.color }}></div>
             </div>
          </div>
        ))}
      </div>

      {/* AssistantSidebar integration (pseudo, needs actual import/wiring) */}
      {showSidebar && (
        <div className="assistant-sidebar-overlay">
          {/* Replace below with <AssistantSidebar initialPrompt={sidebarPrompt} onClose={() => setShowSidebar(false)} /> */}
          <div className="assistant-sidebar-mock">
            <button onClick={() => setShowSidebar(false)} style={{ float: 'right', margin: 8 }}>Close</button>
            <div style={{ padding: 16 }}>
              <strong>AI Assistant:</strong>
              <div style={{ marginTop: 8 }}>{sidebarPrompt}</div>
            </div>
          </div>
        </div>
      )}

      <style jsx>{`
        .agent-status { width: 100%; }
        .status-grid {
          display: flex;
          flex-direction: column;
          gap: 16px;
        }
        .status-header {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 4px;
        }
        .dot { width: 6px; height: 6px; border-radius: 50%; }
        .label { font-size: 11px; color: #64748b; text-transform: uppercase; font-weight: 600; }
        .status-value { font-size: 18px; font-weight: 700; color: #1e293b; }
        .progress { height: 4px; background: #f1f5f9; border-radius: 2px; margin-top: 8px; }
        .fill { height: 100%; border-radius: 2px; }
        .spark-btn {
          display: flex;
          align-items: center;
          background: none;
          border: none;
          cursor: pointer;
          padding: 0;
        }
        .spark-btn svg {
          vertical-align: middle;
        }
        .assistant-sidebar-overlay {
          position: fixed;
          top: 0;
          right: 0;
          width: 350px;
          height: 100vh;
          background: #fff;
          box-shadow: -2px 0 8px rgba(0,0,0,0.08);
          z-index: 1000;
        }
        .assistant-sidebar-mock {
          height: 100%;
          display: flex;
          flex-direction: column;
        }
      `}</style>
    </div>
  );
}
