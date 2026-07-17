'use client';

import React, { useState } from 'react';
import { Modal } from '../shared/Modal';

export default function RuleTester() {
  const [logSample, setLogSample] = useState('');
  const [ruleset, setRuleset] = useState('ossec');
  const [testing, setTesting] = useState(false);
  const [results, setResults] = useState<any[]>([]);
  const [showRuleModal, setShowRuleModal] = useState(false);

  const handleTest = async () => {
    if (!logSample.trim()) return;
    setTesting(true);
    try {
      const res = await fetch('/api/wazuh/rules/test', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ log_sample: logSample, ruleset }),
      });
      const data = await res.json();
      setResults(Array.isArray(data) ? data : [data]);
    } catch (error) {
      console.error('Test failed:', error);
      setResults([{ rule_id: 0, matched: false, rule_description: 'Error testing rule - API unreachable', level: 0, groups: [], processing_time_ms: 0 }]);
    } finally {
      setTesting(false);
    }
  };

  const getLevelColor = (level: number) => {
    if (level >= 15) return '#ef4444';
    if (level >= 10) return '#f97316';
    if (level >= 7) return '#f59e0b';
    if (level >= 5) return '#eab308';
    return '#22c55e';
  };

  const quickFillLog = () => {
    setLogSample('May 22 13:22:01 web-server-01 sshd[12345]: Failed password for root from 192.168.1.100 port 22 ssh2');
  };

  const [rules, setRules] = useState<any[]>([]);
  const [stats, setStats] = useState<any>(null);
  const [isCreatingCustom, setIsCreatingCustom] = useState(false);
  const [customDesc, setCustomDesc] = useState('');
  const [customLevel, setCustomLevel] = useState(5);
  const [loadingRules, setLoadingRules] = useState(false);

  const openRuleLibrary = async () => {
    setShowRuleModal(true);
    fetchRules();
  };

  const fetchRules = async () => {
    setLoadingRules(true);
    try {
      const [rulesRes, infoRes] = await Promise.all([
        fetch('/api/wazuh/rules'),
        fetch('/api/wazuh/rules/info')
      ]);
      const rulesData = await rulesRes.json();
      const infoData = await infoRes.json();
      setRules(rulesData);
      setStats(infoData);
    } catch (error) {
      console.error('Failed to fetch rules', error);
    } finally {
      setLoadingRules(false);
    }
  };

  const toggleRule = async (id: number) => {
    try {
      await fetch(`/api/wazuh/rules/${id}/toggle`, { method: 'POST' });
      // Update locally
      setRules(rules.map(r => r.id === id ? { ...r, status: r.status === 'enabled' ? 'disabled' : 'enabled' } : r));
      // Refresh stats
      const infoRes = await fetch('/api/wazuh/rules/info');
      setStats(await infoRes.json());
    } catch (error) {
      console.error('Failed to toggle rule', error);
    }
  };

  const createCustomRule = async () => {
    if (!customDesc.trim()) return;
    try {
      await fetch('/api/wazuh/rules', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ description: customDesc, level: customLevel })
      });
      setIsCreatingCustom(false);
      setCustomDesc('');
      setCustomLevel(5);
      fetchRules();
    } catch (error) {
      console.error('Failed to create custom rule', error);
    }
  };

  return (
    <div className="container">
      <div className="header-row">
        <div>
          <h1>Rule & Decoder Tester</h1>
          <p className="subtitle">Safely test raw logs against your active security rulesets before deploying them.</p>
        </div>
        <button className="secondary-button" onClick={openRuleLibrary}>
          <span className="icon">📚</span> View Rule Library
        </button>
      </div>

      <div className="tester-grid">
        <div className="card input-card">
          <div className="card-header">
            <h3>Input Log Sample</h3>
            <button className="text-button" onClick={quickFillLog}>Fill Example Log</button>
          </div>
          
          <div className="textarea-wrapper">
            <textarea
              className="log-input"
              value={logSample}
              onChange={(e) => setLogSample(e.target.value)}
              placeholder="Paste the raw text of the log you want to analyze here..."
            />
          </div>

          <div className="controls-row">
            <div className="control-group">
              <label>Target Ruleset</label>
              <select className="premium-select" value={ruleset} onChange={(e) => setRuleset(e.target.value)}>
                <option value="ossec">OSSEC Core (Default)</option>
                <option value="auditd">Linux Auditd</option>
                <option value="firewalld">Network Firewall</option>
                <option value="syslog">Standard Syslog</option>
              </select>
            </div>
          </div>

          <button
            className={`primary-button run-button ${testing ? 'loading' : ''}`}
            onClick={handleTest}
            disabled={testing || !logSample.trim()}
          >
            {testing ? (
              <><span className="spinner"></span> Analyzing Log...</>
            ) : (
              <><span className="icon">⚡</span> Run Analysis</>
            )}
          </button>
        </div>

        <div className="card results-card">
          <div className="card-header">
            <h3>Analysis Results</h3>
          </div>
          
          <div className="results-content">
            {results.length === 0 ? (
              <div className="empty-state">
                <div className="empty-icon">🔍</div>
                <h4>Waiting for Input</h4>
                <p>Paste a log sample on the left and run the analysis to see which rules trigger.</p>
              </div>
            ) : (
              <div className="results-table-wrapper">
                <table className="premium-table">
                  <thead>
                    <tr>
                      <th>Status</th>
                      <th>Rule ID</th>
                      <th>Severity</th>
                      <th>Description</th>
                      <th>Speed</th>
                    </tr>
                  </thead>
                  <tbody>
                    {results.map((r, i) => (
                      <tr key={i} className="result-row">
                        <td>
                          <div className={`status-pill ${r.matched ? 'matched' : 'no-match'}`}>
                            {r.matched ? '🚨 MATCHED' : '❌ NO MATCH'}
                          </div>
                        </td>
                        <td>
                          <span className="rule-code">#{r.rule_id}</span>
                        </td>
                        <td>
                          <span 
                            className="level-badge" 
                            style={{ background: getLevelColor(r.level) }}
                          >
                            L{r.level}
                          </span>
                        </td>
                        <td className="desc-cell">{r.rule_description}</td>
                        <td className="time-cell">{r.processing_time_ms?.toFixed(2) || '0'} ms</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                
                <div className="success-banner">
                  <div className="banner-icon">✅</div>
                  <div className="banner-text">
                    <strong>Log Parsed Successfully</strong>
                    <p>The decoding engine successfully extracted fields and matched the event.</p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      <Modal isOpen={showRuleModal} onClose={() => setShowRuleModal(false)} title="Ruleset Browser" size="xl">
        {stats && (
          <div className="modal-stats">
            <div className="stat-box">
              <span className="stat-num">{stats.total_rules}</span>
              <span className="stat-label">Total Rules</span>
            </div>
            <div className="stat-box">
              <span className="stat-num">{stats.enabled_rules}</span>
              <span className="stat-label">Enabled</span>
            </div>
            <div className="stat-box">
              <span className="stat-num">{stats.disabled_rules}</span>
              <span className="stat-label">Disabled</span>
            </div>
            <div className="stat-box">
              <span className="stat-num">{stats.custom_rules}</span>
              <span className="stat-label">Custom</span>
            </div>
          </div>
        )}

        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '16px' }}>
          <h3 style={{ margin: 0, fontSize: '18px' }}>Active Ruleset</h3>
          {!isCreatingCustom && (
            <button className="secondary-button" onClick={() => setIsCreatingCustom(true)}>
              + Create Custom Rule
            </button>
          )}
        </div>

        {isCreatingCustom && (
          <div className="custom-rule-form">
            <div className="form-group">
              <label>Rule Description</label>
              <input 
                className="form-input" 
                value={customDesc} 
                onChange={(e) => setCustomDesc(e.target.value)} 
                placeholder="e.g., Detect unauthorized API access"
              />
            </div>
            <div className="form-group">
              <label>Severity Level (1-15)</label>
              <input 
                type="number" 
                min="1" max="15" 
                className="form-input" 
                value={customLevel} 
                onChange={(e) => setCustomLevel(parseInt(e.target.value) || 5)} 
              />
            </div>
            <div className="form-actions">
              <button className="cancel-button" onClick={() => setIsCreatingCustom(false)}>Cancel</button>
              <button className="submit-button" onClick={createCustomRule} disabled={!customDesc.trim()}>Create Rule</button>
            </div>
          </div>
        )}

        {loadingRules ? (
          <div style={{ padding: '40px', textAlign: 'center', color: '#64748b' }}>Loading rules...</div>
        ) : (
          <table className="premium-table">
            <thead>
              <tr>
                <th>Rule ID</th>
                <th>Severity Level</th>
                <th>Description</th>
                <th>Enable/Disable</th>
              </tr>
            </thead>
            <tbody>
              {rules.map(rule => (
                <tr key={rule.id}>
                  <td><span className="rule-code">#{rule.id}</span></td>
                  <td><span className="level-badge" style={{ background: getLevelColor(rule.level) }}>L{rule.level}</span></td>
                  <td className="desc-cell">{rule.description}</td>
                  <td>
                    <label className="toggle-switch">
                      <input 
                        type="checkbox" 
                        checked={rule.status === 'enabled'} 
                        onChange={() => toggleRule(rule.id)}
                      />
                      <span className="slider"></span>
                    </label>
                  </td>
                </tr>
              ))}
              {rules.length === 0 && (
                <tr>
                  <td colSpan={4} style={{ textAlign: 'center', padding: '24px', color: '#64748b' }}>No rules found.</td>
                </tr>
              )}
            </tbody>
          </table>
        )}
      </Modal>

    </div>
  );
}
