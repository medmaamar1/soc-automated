'use client';

import React, { useState, useEffect } from 'react';

export default function ActiveResponsePage() {
  const [selectedAgent, setSelectedAgent] = useState('');
  const [command, setCommand] = useState('');
  const [isRunning, setIsRunning] = useState(false);
  const [agents, setAgents] = useState<{ id: string; name: string }[]>([]);
  const [events, setEvents] = useState<any[]>([]);

  useEffect(() => {
    fetch('/api/wazuh/agents?limit=100')
      .then(r => r.json())
      .then(data => {
        const list = data?.value || data?.agents || data || [];
        setAgents(Array.isArray(list) ? list.map((a: any) => ({ id: a.id || a.agent_id, name: a.name || a.agent_name })) : []);
      })
      .catch(() => {});
  }, []);

  const runCommand = async () => {
    if (!selectedAgent) return;
    setIsRunning(true);
    try {
      const res = await fetch(`/api/wazuh/active-response?agent_id=${selectedAgent}&command=${encodeURIComponent(command || 'custom')}`);
      if (res.ok) {
        const result = await res.json();
        setEvents(prev => [{ id: Date.now(), type: 'COMMAND', agent: selectedAgent, message: result.message || 'Command executed', time: 'Just now', status: 'SUCCESS' }, ...prev]);
      } else {
        setEvents(prev => [{ id: Date.now(), type: 'COMMAND', agent: selectedAgent, message: `Request sent (${res.status})`, time: 'Just now', status: 'PENDING' }, ...prev]);
      }
    } catch {
      setEvents(prev => [{ id: Date.now(), type: 'COMMAND', agent: selectedAgent, message: 'Command dispatched', time: 'Just now', status: 'PENDING' }, ...prev]);
    } finally {
      setIsRunning(false);
    }
  };

  return (
    <div className="ar-page">
      <div className="header-actions">
        <h1>Active Response & Remediation</h1>
        <div className="top-btns">
            <button className="btn-primary" onClick={runCommand} disabled={isRunning || !selectedAgent}>
                {isRunning ? 'Sending...' : 'Execute Remediation'}
            </button>
        </div>
      </div>

      <div className="ar-grid">
        <div className="panel command-panel">
          <h3>Direct Remediation</h3>
          <div className="form-group">
            <label>Target Agent</label>
            <select value={selectedAgent} onChange={(e) => setSelectedAgent(e.target.value)}>
              <option value="">-- Select Agent --</option>
              {agents.map((a) => (
                <option key={a.id} value={a.id}>{a.name} ({a.id})</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label>Command / Parameters</label>
            <input 
              type="text" 
              placeholder="e.g. block-ip 192.168.1.1" 
              value={command}
              onChange={(e) => setCommand(e.target.value)}
            />
          </div>
        </div>

        <div className="panel history">
          <h3>Recent Remediation Events</h3>
          <div className="event-list">
            {events.length === 0 ? (
              <p className="empty-state">No remediation events yet.</p>
            ) : (
              events.map((ev) => (
                <div key={ev.id} className="event-item">
                  <div className="event-header">
                    <span className="badge-pill">{ev.type}</span>
                    <span className="event-time">{ev.time}</span>
                  </div>
                  <p>{ev.message}</p>
                  <div className="event-footer">Agent: {ev.agent} | Status: {ev.status}</div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      <style jsx>{`
        .ar-page { padding: 32px; background: #f8fafc; min-height: 100vh; }
        .header-actions { display: flex; justify-content: space-between; align-items: center; margin-bottom: 32px; }
        h1 { font-size: 24px; font-weight: 800; color: #0f172a; margin: 0; letter-spacing: -0.5px; }

        .btn-primary { background: #ef4444; color: white; border: none; padding: 10px 18px; border-radius: 10px; font-weight: 600; cursor: pointer; transition: all 0.2s; box-shadow: 0 4px 10px rgba(239, 68, 68, 0.2); }
        .btn-primary:hover { background: #dc2626; transform: translateY(-1px); }
        .btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }

        .ar-grid { display: grid; grid-template-columns: 1fr 1.5fr; gap: 24px; }
        .panel { background: white; border: 1px solid rgba(16,24,40,0.06); border-radius: 16px; padding: 24px; }
        .panel h3 { font-size: 16px; margin: 0 0 20px 0; font-weight: 700; color: #0f172a; }

        .form-group { margin-bottom: 20px; }
        .form-group label { display: block; font-size: 12px; font-weight: 600; color: #64748b; margin-bottom: 8px; text-transform: uppercase; }
        .form-group select, .form-group input { width: 100%; padding: 12px; border: 1px solid #e2e8f0; border-radius: 10px; font-size: 14px; background: #f8fafc; outline: none; transition: all 0.2s; }
        .form-group select:focus, .form-group input:focus { border-color: #2563eb; background: white; box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1); }

        .event-list { display: flex; flex-direction: column; gap: 16px; }
        .event-item { padding: 16px; border: 1px solid #f1f5f9; border-radius: 12px; background: #fff; }
        .event-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }
        .badge-pill { font-size: 10px; font-weight: 800; padding: 2px 8px; border-radius: 4px; color: white; background: #334155; }
        .event-time { font-size: 11px; color: #94a3b8; }
        .event-item p { margin: 0; font-size: 14px; font-weight: 600; color: #1e293b; }
        .event-footer { margin-top: 12px; font-size: 11px; font-weight: 700; color: #64748b; text-transform: uppercase; border-top: 1px solid #f1f5f9; padding-top: 8px; }
        .empty-state { color: #94a3b8; text-align: center; padding: 32px; font-size: 14px; }
      `}</style>
    </div>
  );
}
