'use client';

import React, { useState, useEffect } from 'react';

type TabKey = 'general' | 'ai' | 'integrations' | 'alerts';

export default function SettingsPage() {
  const [activeTab, setActiveTab] = useState<TabKey>('general');
  const [isSaving, setIsSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);
  const [isLoaded, setIsLoaded] = useState(false);

  // Settings State
  const [backendUrl, setBackendUrl] = useState('http://localhost:8000');
  const [orgName, setOrgName] = useState('SOC Automated Platform');
  
  // AI Settings
  const [groqKey, setGroqKey] = useState('');
  const [hfToken, setHfToken] = useState('');
  const [aiModel, setAiModel] = useState('Qwen/Qwen2.5-7B-Instruct');

  // Integration Settings
  const [wazuhUrl, setWazuhUrl] = useState('https://192.168.1.121:55000');
  const [milvusUrl, setMilvusUrl] = useState('http://milvus:19530');
  const [slackWebhook, setSlackWebhook] = useState('');

  // Alert Settings
  const [alertThreshold, setAlertThreshold] = useState(3);
  const [escalationMins, setEscalationMins] = useState(15);
  const [notifyCritical, setNotifyCritical] = useState(true);

  // Load from local storage
  useEffect(() => {
    const loadStr = (key: string, setter: (val: string) => void, def: string) => {
      const val = localStorage.getItem(key);
      if (val !== null) setter(val);
      else setter(def);
    }
    const loadNum = (key: string, setter: (val: number) => void, def: number) => {
      const val = localStorage.getItem(key);
      if (val !== null) setter(Number(val));
      else setter(def);
    }
    const loadBool = (key: string, setter: (val: boolean) => void, def: boolean) => {
      const val = localStorage.getItem(key);
      if (val !== null) setter(val === 'true');
      else setter(def);
    }

    loadStr('soc_backendUrl', setBackendUrl, 'http://localhost:8000');
    loadStr('soc_orgName', setOrgName, 'SOC Automated Platform');
    loadStr('soc_groqKey', setGroqKey, '');
    loadStr('soc_hfToken', setHfToken, '');
    loadStr('soc_aiModel', setAiModel, 'Qwen/Qwen2.5-7B-Instruct');
    loadStr('soc_wazuhUrl', setWazuhUrl, 'https://192.168.1.121:55000');
    loadStr('soc_milvusUrl', setMilvusUrl, 'http://milvus:19530');
    loadStr('soc_slackWebhook', setSlackWebhook, '');
    loadNum('soc_alertThreshold', setAlertThreshold, 3);
    loadNum('soc_escalationMins', setEscalationMins, 15);
    loadBool('soc_notifyCritical', setNotifyCritical, true);
    setIsLoaded(true);
  }, []);

  const handleSave = () => {
    setIsSaving(true);
    // Simulate API delay
    setTimeout(() => {
      localStorage.setItem('soc_backendUrl', backendUrl);
      localStorage.setItem('soc_orgName', orgName);
      localStorage.setItem('soc_groqKey', groqKey);
      localStorage.setItem('soc_hfToken', hfToken);
      localStorage.setItem('soc_aiModel', aiModel);
      localStorage.setItem('soc_wazuhUrl', wazuhUrl);
      localStorage.setItem('soc_milvusUrl', milvusUrl);
      localStorage.setItem('soc_slackWebhook', slackWebhook);
      localStorage.setItem('soc_alertThreshold', alertThreshold.toString());
      localStorage.setItem('soc_escalationMins', escalationMins.toString());
      localStorage.setItem('soc_notifyCritical', notifyCritical.toString());
      
      setIsSaving(false);
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    }, 800);
  };

  const testConnection = (url: string, type: string) => {
    alert(`Simulating connection test to ${type} at ${url}...\nResult: Connection Successful (Mock)`);
  };

  if (!isLoaded) return <div className="loading-screen">INITIALIZING SYSTEM...</div>;

  return (
    <div className="soc-settings-container">
      <div className="bg-glow"></div>
      
      <div className="settings-header">
        <h1>SYSTEM_CONFIGURATION</h1>
        <p>Manage core platform modules, AI integration, and active connections.</p>
      </div>

      <div className="settings-layout">
        {/* Sidebar Navigation */}
        <nav className="settings-sidebar">
          <ul>
            <li className={activeTab === 'general' ? 'active' : ''} onClick={() => setActiveTab('general')}>
              <span className="icon">❖</span> Core Settings
            </li>
            <li className={activeTab === 'ai' ? 'active' : ''} onClick={() => setActiveTab('ai')}>
              <span className="icon">✦</span> AI & Models
            </li>
            <li className={activeTab === 'integrations' ? 'active' : ''} onClick={() => setActiveTab('integrations')}>
              <span className="icon">⚡</span> Integrations
            </li>
            <li className={activeTab === 'alerts' ? 'active' : ''} onClick={() => setActiveTab('alerts')}>
              <span className="icon">⚠</span> Alert Rules
            </li>
          </ul>
        </nav>

        {/* Content Area */}
        <div className="settings-content">
          {activeTab === 'general' && (
            <div className="panel slide-in">
              <h2>CORE_SETTINGS</h2>
              <div className="form-group">
                <label>Organization Name</label>
                <input type="text" value={orgName} onChange={e => setOrgName(e.target.value)} placeholder="Enter Organization ID" />
              </div>
              <div className="form-group">
                <label>Backend API URL</label>
                <div className="input-with-btn">
                  <input type="text" value={backendUrl} onChange={e => setBackendUrl(e.target.value)} />
                  <button className="btn-test" onClick={() => testConnection(backendUrl, 'Backend API')}>Test</button>
                </div>
                <small className="hint">Primary endpoint for backend services.</small>
              </div>
            </div>
          )}

          {activeTab === 'ai' && (
            <div className="panel slide-in">
              <h2>AI_AGENT_CONFIG</h2>
              <div className="form-group">
                <label>Groq API Key (Fast Inference)</label>
                <input type="password" value={groqKey} onChange={e => setGroqKey(e.target.value)} placeholder="gsk_..." />
                <small className="hint">Required for automated threat hunting agent.</small>
              </div>
              <div className="form-group">
                <label>Hugging Face Access Token</label>
                <input type="password" value={hfToken} onChange={e => setHfToken(e.target.value)} placeholder="hf_..." />
              </div>
              <div className="form-group">
                <label>Active LLM Model</label>
                <select value={aiModel} onChange={e => setAiModel(e.target.value)}>
                  <option value="Qwen/Qwen2.5-7B-Instruct">Qwen2.5-7B-Instruct</option>
                  <option value="meta-llama/Llama-3-8b-instruct">Llama-3-8B-Instruct</option>
                  <option value="mistralai/Mistral-7B-Instruct-v0.2">Mistral-7B-Instruct</option>
                </select>
              </div>
            </div>
          )}

          {activeTab === 'integrations' && (
            <div className="panel slide-in">
              <h2>MODULE_INTEGRATIONS</h2>
              <div className="form-group">
                <label>Wazuh Manager URL</label>
                <div className="input-with-btn">
                  <input type="text" value={wazuhUrl} onChange={e => setWazuhUrl(e.target.value)} />
                  <button className="btn-test" onClick={() => testConnection(wazuhUrl, 'Wazuh Manager')}>Test</button>
                </div>
              </div>
              <div className="form-group">
                <label>Milvus Vector DB URL</label>
                <div className="input-with-btn">
                  <input type="text" value={milvusUrl} onChange={e => setMilvusUrl(e.target.value)} />
                  <button className="btn-test" onClick={() => testConnection(milvusUrl, 'Milvus DB')}>Test</button>
                </div>
              </div>
              <div className="form-group">
                <label>Slack Webhook URL</label>
                <div className="input-with-btn">
                  <input type="password" value={slackWebhook} onChange={e => setSlackWebhook(e.target.value)} placeholder="https://hooks.slack.com/..." />
                  <button className="btn-test" onClick={() => testConnection(slackWebhook, 'Slack Webhook')}>Ping</button>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'alerts' && (
            <div className="panel slide-in">
              <h2>ALERT_THRESHOLDS</h2>
              <div className="form-group">
                <label>Severity Threshold (1-10)</label>
                <input type="number" min="1" max="10" value={alertThreshold} onChange={e => setAlertThreshold(Number(e.target.value))} />
                <small className="hint">Incidents below this level will be auto-archived.</small>
              </div>
              <div className="form-group">
                <label>Escalation Timeout (minutes)</label>
                <input type="number" min="1" max="120" value={escalationMins} onChange={e => setEscalationMins(Number(e.target.value))} />
              </div>
              <div className="form-group checkbox-group">
                <label className="cyber-checkbox">
                  <input type="checkbox" checked={notifyCritical} onChange={e => setNotifyCritical(e.target.checked)} />
                  <span className="checkmark"></span>
                  Push notifications for Critical Alerts
                </label>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Floating Action Bar */}
      <div className="action-bar">
        {saveSuccess && <span className="success-msg">✓ CONFIGURATION SAVED TO STORAGE</span>}
        <button className={`btn-save ${isSaving ? 'saving' : ''}`} onClick={handleSave} disabled={isSaving}>
          {isSaving ? 'SYNCING...' : 'APPLY_CHANGES'}
        </button>
      </div>

      <style jsx>{`
        .soc-settings-container {
          min-height: 100vh;
          background: #f8fafc;
          color: #334155;
          font-family: 'Inter', sans-serif;
          padding: 40px;
        }

        .settings-header {
          margin-bottom: 32px;
          border-left: 4px solid #2563eb;
          padding-left: 16px;
        }

        .settings-header h1 {
          color: #0f172a;
          font-size: 28px;
          margin: 0 0 8px 0;
          font-weight: 600;
        }

        .settings-header p {
          color: #64748b;
          font-size: 15px;
        }

        .settings-layout {
          display: flex;
          gap: 32px;
          max-width: 1000px;
        }

        .settings-sidebar {
          flex: 0 0 220px;
        }

        .settings-sidebar ul {
          list-style: none;
          padding: 0;
          margin: 0;
          display: flex;
          flex-direction: column;
          gap: 4px;
        }

        .settings-sidebar li {
          padding: 12px 16px;
          background: transparent;
          border-radius: 6px;
          cursor: pointer;
          transition: all 0.2s ease;
          display: flex;
          align-items: center;
          gap: 12px;
          color: #475569;
          font-weight: 500;
          font-size: 14px;
        }

        .settings-sidebar li:hover {
          background: #f1f5f9;
          color: #0f172a;
        }

        .settings-sidebar li.active {
          background: #eff6ff;
          color: #2563eb;
          font-weight: 600;
        }

        .settings-content {
          flex: 1;
        }

        .panel {
          background: #ffffff;
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          padding: 32px;
          box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }

        .panel h2 {
          color: #0f172a;
          font-size: 18px;
          margin-top: 0;
          margin-bottom: 24px;
          padding-bottom: 12px;
          border-bottom: 1px solid #e2e8f0;
          font-weight: 600;
        }

        .form-group {
          margin-bottom: 24px;
        }

        .form-group label {
          display: block;
          color: #334155;
          font-size: 14px;
          font-weight: 500;
          margin-bottom: 8px;
        }

        input[type="text"],
        input[type="password"],
        input[type="number"],
        select {
          width: 100%;
          background: #ffffff;
          border: 1px solid #cbd5e1;
          color: #0f172a;
          padding: 10px 14px;
          border-radius: 6px;
          font-size: 14px;
          transition: all 0.2s;
        }

        input:focus, select:focus {
          outline: none;
          border-color: #2563eb;
          box-shadow: 0 0 0 3px rgba(37,99,235,0.1);
        }

        .input-with-btn {
          display: flex;
          gap: 12px;
        }

        .btn-test {
          background: #f1f5f9;
          border: 1px solid #cbd5e1;
          color: #475569;
          padding: 0 16px;
          border-radius: 6px;
          cursor: pointer;
          font-size: 14px;
          font-weight: 500;
          transition: all 0.2s;
        }

        .btn-test:hover {
          background: #e2e8f0;
          color: #0f172a;
        }

        .hint {
          display: block;
          color: #64748b;
          font-size: 13px;
          margin-top: 6px;
        }

        .cyber-checkbox {
          display: flex;
          align-items: center;
          gap: 12px;
          cursor: pointer;
          color: #334155;
          font-size: 14px;
        }
        
        .action-bar {
          margin-top: 32px;
          display: flex;
          align-items: center;
          justify-content: flex-end;
          gap: 16px;
          max-width: 1000px;
        }

        .success-msg {
          color: #16a34a;
          font-size: 14px;
          font-weight: 500;
        }

        .btn-save {
          background: #2563eb;
          color: #ffffff;
          border: none;
          padding: 10px 24px;
          border-radius: 6px;
          font-size: 14px;
          font-weight: 600;
          cursor: pointer;
          transition: all 0.2s;
        }

        .btn-save:hover {
          background: #1d4ed8;
        }

        .btn-save.saving {
          background: #94a3b8;
          cursor: not-allowed;
        }
      `}</style>
    </div>
  );
}
