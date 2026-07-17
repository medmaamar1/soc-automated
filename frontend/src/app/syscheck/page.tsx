'use client';

import React, { useEffect, useState } from 'react';
import { DataError } from '../../components/shared/DataError';
import './syscheck.css';

interface FileChange {
  agent_id: string;
  file: string;
  event: 'modified' | 'added' | 'deleted';
  user: string;
  mtime: string;
  rawPayload: any;
}

export default function SyscheckPage() {
  const [agentsList, setAgentsList] = useState<any[]>([]);
  const [selectedAgentId, setSelectedAgentId] = useState<string>('');
  
  const [changes, setChanges] = useState<FileChange[]>([]);
  const [policyModal, setPolicyModal] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [policyLoading, setPolicyLoading] = useState(false);
  const [policyError, setPolicyError] = useState<string|null>(null);
  const [policies, setPolicies] = useState<Record<string, unknown> | null>(null);
  
  const [baselineModal, setBaselineModal] = useState(false);
  const [baselineLoading, setBaselineLoading] = useState(false);
  const [baselineError, setBaselineError] = useState<string|null>(null);
  const [baselineResult, setBaselineResult] = useState<Record<string, unknown> | null>(null);

  const [selectedEvent, setSelectedEvent] = useState<FileChange | null>(null);
  const [selectedPolicies, setSelectedPolicies] = useState<Set<number>>(new Set());
  const [filterText, setFilterText] = useState('');
  const [filterType, setFilterType] = useState('All');
  const [filterActor, setFilterActor] = useState('All');

  const uniqueTypes = Array.from(new Set(changes.map(c => c.event))).filter(Boolean);
  const uniqueActors = Array.from(new Set(changes.map(c => c.user))).filter(Boolean);

  const filteredChanges = changes.filter(c => {
    const matchesText = c.file.toLowerCase().includes(filterText.toLowerCase());
    const matchesType = filterType === 'All' || c.event === filterType;
    const matchesActor = filterActor === 'All' || c.user === filterActor;
    return matchesText && matchesType && matchesActor;
  });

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
      .catch(console.error);
  }, []);

  useEffect(() => {
    if (!selectedAgentId) return;
    
    fetch(`/api/wazuh/syscheck/${selectedAgentId}`)
      .then(res => res.json())
      .then((data: any) => {
        if (!data?.items?.length) {
          setError('Failed to load syscheck data.');
          setChanges([]);
          return;
        }
        const mappedChanges: FileChange[] = (data.items as any[]).slice(0, 50).map((item: any) => {
          let detectedUser = '-';
          if (item.uname) detectedUser = item.uname;
          else if (item.audit && item.audit.user && item.audit.user.name) detectedUser = item.audit.user.name;
          else if (item.win_attributes && item.win_attributes.owner) detectedUser = item.win_attributes.owner;
          else if (item.owner) detectedUser = item.owner;
          else if (item.user) detectedUser = item.user;

          return {
            agent_id: item.agent_id || selectedAgentId || '',
            file: item.file || item.path || '',
            event: item.type || 'file',
            user: detectedUser,
            mtime: item.mtime || item.date || '',
            rawPayload: item
          };
        });
        setChanges(mappedChanges);
      })
      .catch(() => {
        setError('Failed to load syscheck data.');
        setChanges([]);
      });
  }, [selectedAgentId]);

  const handleViewPolicies = async () => {
    setPolicyModal(true);
    setPolicyLoading(true);
    setPolicyError(null);
    setPolicies(null);
    setSelectedPolicies(new Set());
    try {
      const res = await fetch(`/api/wazuh/fim/policies`);
      if (!res.ok) throw new Error('Failed to fetch policies');
      const data = await res.json();
      setPolicies(data);
    } catch (err: unknown) {
      setPolicyError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setPolicyLoading(false);
    }
  };

  const handleRequestBaseline = async () => {
    setBaselineModal(true);
    setBaselineLoading(true);
    setBaselineError(null);
    setBaselineResult(null);
    try {
      const res = await fetch(`/api/wazuh/fim/baseline?agent_id=${selectedAgentId}`, {
        method: 'POST'
      });
      if (!res.ok) throw new Error('Failed to request baseline');
      const data = await res.json();
      setBaselineResult(data);
    } catch (err: unknown) {
      setBaselineError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setBaselineLoading(false);
    }
  };

  const triggerAiAnalysis = (contextMsg: string, rawPayload: any, isPolicyArray: boolean = false) => {
    let finalPayload = rawPayload;
    if (isPolicyArray && rawPayload?.affected_items) {
      if (selectedPolicies.size === 0) {
        alert("Please select at least one policy to analyze.");
        return;
      }
      finalPayload = {
        ...rawPayload,
        affected_items: rawPayload.affected_items.filter((_: any, idx: number) => selectedPolicies.has(idx))
      };
    }

    let payloadStr = JSON.stringify(finalPayload, null, 2);
    // Truncate to ~10,000 characters to comfortably fit inside the model's context window
    if (payloadStr && payloadStr.length > 10000) {
      payloadStr = payloadStr.substring(0, 10000) + '\n\n... [PAYLOAD TRUNCATED DUE TO SIZE] ...';
    }
    const analysisPrompt = `Please analyze the following FIM event/policy configuration:\n\n${contextMsg}\n\nPayload:\n\`\`\`json\n${payloadStr}\n\`\`\``;
    const event = new CustomEvent('analyze-with-ai', { detail: { message: analysisPrompt } });
    window.dispatchEvent(event);
  };

  return (
    <div className="container">
      <div className="header-row">
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <h1>File Integrity Monitoring (FIM)</h1>
          <select 
            value={selectedAgentId} 
            onChange={(e) => setSelectedAgentId(e.target.value)}
            style={{ padding: '8px 12px', borderRadius: '8px', border: '1px solid #e2e8f0', background: 'white', fontWeight: '600', color: '#0f172a' }}
          >
            {agentsList.map(a => (
              <option key={a.id} value={a.id}>{a.name || a.id} ({a.id})</option>
            ))}
            {agentsList.length === 0 && <option value="001">Agent (001)</option>}
          </select>
        </div>
        <div className="button-group">
          <button className="secondary-button" onClick={handleViewPolicies}>View Policies</button>
          <button className="primary-button" onClick={handleRequestBaseline}>Request Baseline</button>
        </div>
      </div>
      
      {baselineModal && (
        <div className="modal-overlay" onClick={() => setBaselineModal(false)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setBaselineModal(false)}>×</button>
            <h2>Request FIM Baseline</h2>
            {baselineLoading && <div className="text-muted">Requesting baseline scan for Agent {selectedAgentId}...</div>}
            {baselineError && <div style={{ color: '#dc2626', margin: '12px 0' }}>{baselineError}</div>}
            {baselineResult && (
              <div style={{ marginTop: 16 }}>
                <div className={`status-pill status-${(baselineResult as any).status === 'skipped' ? 'modified' : 'added'}`}>
                  {(baselineResult as any).status === 'skipped' ? 'SKIPPED' : 'SUCCESS'}
                </div>
                <p className="text-standard" style={{ marginTop: 12 }}>{(baselineResult as any).message || 'Baseline scan completed.'}</p>
              </div>
            )}
          </div>
        </div>
      )}
      
      {policyModal && (
        <div className="modal-overlay" onClick={() => setPolicyModal(false)}>
          <div className="modal-content wide" onClick={e => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setPolicyModal(false)}>×</button>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
              <h2 style={{ margin: 0 }}>Active FIM Policies</h2>
              <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                <span className="text-muted" style={{ fontSize: '13px', fontWeight: '500' }}>
                  Selected: <strong style={{ color: selectedPolicies.size > 20 ? '#ef4444' : 'inherit' }}>{selectedPolicies.size}</strong> / 20 max
                </span>
                <button 
                  className="primary-button" 
                  style={{ display: 'flex', alignItems: 'center', gap: '8px', background: selectedPolicies.size === 0 ? '#94a3b8' : '#6366f1', cursor: selectedPolicies.size === 0 ? 'not-allowed' : 'pointer' }}
                  onClick={() => triggerAiAnalysis(`Agent ${selectedAgentId} Policies`, policies, true)}
                  disabled={selectedPolicies.size === 0}
                >
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>
                  Analyze with AI
                </button>
              </div>
            </div>
            {policyLoading && <div className="text-muted">Loading policies...</div>}
            {policyError && <div style={{ color: '#dc2626', margin: '12px 0' }}>{policyError}</div>}
            {policies && (policies as any).affected_items ? (
              <table className="premium-table">
                <thead>
                  <tr>
                    <th style={{ width: '40px', textAlign: 'center' }}>
                      <input 
                        type="checkbox" 
                        onChange={(e) => {
                          const items = (policies as any).affected_items as any[];
                          if (e.target.checked) {
                            setSelectedPolicies(new Set(items.slice(0, 50).map((_, i) => i)));
                          } else {
                            setSelectedPolicies(new Set());
                          }
                        }}
                        checked={selectedPolicies.size > 0 && selectedPolicies.size === Math.min(50, ((policies as any).affected_items as any[]).length)}
                      />
                    </th>
                    <th>Target File / Registry</th>
                    <th>Type</th>
                    <th>Last Monitored</th>
                  </tr>
                </thead>
                <tbody>
                  {((policies as any).affected_items as any[]).slice(0, 50).map((item, idx) => (
                    <tr key={idx} onClick={() => {
                      const newSet = new Set(selectedPolicies);
                      if (newSet.has(idx)) newSet.delete(idx);
                      else newSet.add(idx);
                      setSelectedPolicies(newSet);
                    }} style={{ cursor: 'pointer', background: selectedPolicies.has(idx) ? '#f8fafc' : 'transparent' }}>
                      <td style={{ textAlign: 'center' }}>
                        <input type="checkbox" checked={selectedPolicies.has(idx)} readOnly />
                      </td>
                      <td className="text-code" style={{ maxWidth: '350px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }} title={item.file || item.path}>{item.file || item.path}</td>
                      <td>
                        <span className="status-pill status-added">{item.type || 'file'}</span>
                      </td>
                      <td className="text-muted text-code">{item.date || 'Unknown'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : policies && !policyLoading ? (
              <pre className="json-pre">{JSON.stringify(policies, null, 2)}</pre>
            ) : null}
          </div>
        </div>
      )}

      {selectedEvent && (
        <div className="modal-overlay" onClick={() => setSelectedEvent(null)}>
          <div className="modal-content wide" onClick={e => e.stopPropagation()}>
            <button className="modal-close" onClick={() => setSelectedEvent(null)}>×</button>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px' }}>
              <h2 style={{ margin: 0 }}>FIM Event Details</h2>
              <button 
                className="primary-button" 
                style={{ display: 'flex', alignItems: 'center', gap: '8px', background: '#6366f1' }}
                onClick={() => {
                  triggerAiAnalysis(`FIM event on ${selectedEvent.file} by ${selectedEvent.user}`, selectedEvent.rawPayload);
                  setSelectedEvent(null);
                }}
              >
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>
                Analyze with AI
              </button>
            </div>
            
            <div className="detail-grid">
              <div>
                <div className="detail-group">
                  <span className="detail-label">Target File / Registry</span>
                  <div className="detail-value text-code">{selectedEvent.file}</div>
                </div>
                <div className="detail-group">
                  <span className="detail-label">Action</span>
                  <div className={`status-pill status-${selectedEvent.event}`}>{selectedEvent.event}</div>
                </div>
              </div>
              <div>
                <div className="detail-group">
                  <span className="detail-label">Actor / Owner</span>
                  <div className="detail-value">{selectedEvent.user}</div>
                </div>
                <div className="detail-group">
                  <span className="detail-label">Timestamp</span>
                  <div className="detail-value text-code">{selectedEvent.mtime}</div>
                </div>
              </div>
            </div>

            <div className="detail-group">
              <span className="detail-label">MD5 Checksum</span>
              <div className="detail-value text-code">{selectedEvent.rawPayload?.md5_after || selectedEvent.rawPayload?.md5 || 'N/A'}</div>
            </div>

            <div className="detail-group">
              <span className="detail-label">SHA256 Checksum</span>
              <div className="detail-value text-code">{selectedEvent.rawPayload?.sha256_after || selectedEvent.rawPayload?.sha256 || 'N/A'}</div>
            </div>

            <div className="detail-group">
              <span className="detail-label">Raw Forensic Payload</span>
              <pre className="json-pre">{JSON.stringify(selectedEvent.rawPayload, null, 2)}</pre>
            </div>
          </div>
        </div>
      )}

      {error ? (
        <DataError message={error} />
      ) : (
        <div className="card">
          <div className="card-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            <h3 className="card-title" style={{ margin: 0 }}>FIM Monitored Inventory</h3>
            <span className="live-badge" style={{ background: '#f1f5f9', color: '#64748b', border: '1px solid #e2e8f0', margin: 0 }}>
              BASELINE
            </span>
          </div>
          <div style={{ display: 'flex', gap: '8px' }}>
            <select 
              value={filterType} 
              onChange={(e) => setFilterType(e.target.value)}
              style={{ padding: '8px 12px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '13px', background: 'white' }}
            >
              <option value="All">All Types</option>
              {uniqueTypes.map(t => <option key={t} value={t}>{t}</option>)}
            </select>
            <select 
              value={filterActor} 
              onChange={(e) => setFilterActor(e.target.value)}
              style={{ padding: '8px 12px', borderRadius: '8px', border: '1px solid #cbd5e1', fontSize: '13px', background: 'white' }}
            >
              <option value="All">All Actors</option>
              {uniqueActors.map(a => <option key={a} value={a}>{a}</option>)}
            </select>
            <input 
              type="text" 
              placeholder="Search files or registry paths..." 
              value={filterText}
              onChange={(e) => setFilterText(e.target.value)}
              style={{ padding: '8px 12px', borderRadius: '8px', border: '1px solid #cbd5e1', width: '220px', fontSize: '13px' }}
            />
          </div>
        </div>
        
        <table className="premium-table">
          <thead>
            <tr>
              <th>Agent ID</th>
              <th>Asset Type</th>
              <th>File / Registry Path</th>
              <th>Actor (if captured)</th>
              <th>Last Scanned</th>
            </tr>
          </thead>
          <tbody>
            {filteredChanges.map((change, i) => (
              <tr key={i} className="row-clickable" onClick={() => setSelectedEvent(change)}>
                <td className="text-standard">{change.agent_id}</td>
                <td>
                  <span className={`status-pill status-added`} style={{ background: '#f8fafc', color: '#475569', border: '1px solid #cbd5e1', whiteSpace: 'nowrap' }}>
                    {change.event}
                  </span>
                </td>
                <td className="text-code" style={{ maxWidth: '400px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }} title={change.file}>{change.file}</td>
                <td className="user-cell" style={{ color: change.user === '-' ? '#94a3b8' : 'inherit' }}>
                  {change.user !== '-' && <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#64748b" strokeWidth="2.5" style={{ marginRight: '6px' }}><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>}
                  {change.user}
                </td>
                <td className="text-muted text-code">{change.mtime}</td>
              </tr>
            ))}
          </tbody>
        </table>
        </div>
      )}
    </div>
  );
}
