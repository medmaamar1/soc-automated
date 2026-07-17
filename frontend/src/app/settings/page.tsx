'use client';

import React, { useState } from 'react';

export default function SettingsPage() {
  // Basic settings
  const [backendUrl, setBackendUrl] = useState<string>(process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000');
  const [alertThreshold, setAlertThreshold] = useState<number>(3);
  const [theme, setTheme] = useState<'light' | 'dark'>(typeof window !== 'undefined' && window.localStorage.getItem('theme') === 'dark' ? 'dark' : 'light');

  // Notification preferences
  const [notifyCritical, setNotifyCritical] = useState(true);
  const [notifyIncident, setNotifyIncident] = useState(true);
  const [notifyHealth, setNotifyHealth] = useState(false);
  const [escalationMinutes, setEscalationMinutes] = useState(15);

  // RBAC
  const [role, setRole] = useState<'admin' | 'analyst' | 'viewer'>('analyst');

  // Integrations
  const [slackWebhook, setSlackWebhook] = useState('');
  const [threatIntel, setThreatIntel] = useState(false);

  // Data retention
  const [retentionDays, setRetentionDays] = useState(90);
  const [anonymize, setAnonymize] = useState(false);

  // Branding
  const [orgName, setOrgName] = useState('');
  // const [logo, setLogo] = useState<File | null>(null); // Removed unused variable

  // Theme handler
  const handleThemeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setTheme(e.target.value as 'light' | 'dark');
    if (typeof window !== 'undefined') {
      window.localStorage.setItem('theme', e.target.value);
      document.documentElement.setAttribute('data-theme', e.target.value);
    }
  };

  return (
    <div className="settings-page">
      <h1>Settings</h1>

      {/* Basic Settings */}
      <div className="settings-section">
        <label htmlFor="backend-url">Backend API URL</label>
        <input id="backend-url" type="text" value={backendUrl} onChange={e => setBackendUrl(e.target.value)} />
        <small>Current: {process.env.NEXT_PUBLIC_BACKEND_URL}</small>
      </div>
      <div className="settings-section">
        <label htmlFor="alert-threshold">Alert Severity Threshold</label>
        <input id="alert-threshold" type="number" min={1} max={10} value={alertThreshold} onChange={e => setAlertThreshold(Number(e.target.value))} />
        <small>Only show alerts with severity at or above this value.</small>
      </div>
      <div className="settings-section">
        <label htmlFor="theme-select">Theme</label>
        <select id="theme-select" value={theme} onChange={handleThemeChange}>
          <option value="light">Light</option>
          <option value="dark">Dark</option>
        </select>
      </div>

      {/* Notification Preferences */}
      <div className="settings-section">
        <label>Notification Preferences</label>
        <div className="checkbox-row">
          <label><input type="checkbox" checked={notifyCritical} onChange={e => setNotifyCritical(e.target.checked)} /> Critical Alerts</label>
          <label><input type="checkbox" checked={notifyIncident} onChange={e => setNotifyIncident(e.target.checked)} /> New Incidents</label>
          <label><input type="checkbox" checked={notifyHealth} onChange={e => setNotifyHealth(e.target.checked)} /> System Health Issues</label>
        </div>
        <label htmlFor="escalation-minutes">Escalate if not acknowledged in</label>
        <input id="escalation-minutes" type="number" min={1} max={120} value={escalationMinutes} onChange={e => setEscalationMinutes(Number(e.target.value))} /> minutes
      </div>

      {/* RBAC */}
      <div className="settings-section">
        <label htmlFor="role-select">Role</label>
        <select id="role-select" value={role} onChange={e => setRole(e.target.value as 'admin' | 'analyst' | 'viewer')}>
          <option value="admin">Admin</option>
          <option value="analyst">Analyst</option>
          <option value="viewer">Viewer</option>
        </select>
        <small>Controls access to dashboard modules and actions.</small>
      </div>

      {/* Integrations */}
      <div className="settings-section">
        <label>Integrations</label>
        <label htmlFor="slack-webhook">Slack Webhook URL</label>
        <input id="slack-webhook" type="text" value={slackWebhook} onChange={e => setSlackWebhook(e.target.value)} />
        <label><input type="checkbox" checked={threatIntel} onChange={e => setThreatIntel(e.target.checked)} /> Enable Threat Intelligence Feeds</label>
      </div>

      {/* Data Retention & Privacy */}
      <div className="settings-section">
        <label htmlFor="retention-days">Data Retention (days)</label>
        <input id="retention-days" type="number" min={1} max={3650} value={retentionDays} onChange={e => setRetentionDays(Number(e.target.value))} />
        <label><input type="checkbox" checked={anonymize} onChange={e => setAnonymize(e.target.checked)} /> Anonymize sensitive data</label>
      </div>

      {/* Audit & Compliance */}
      <div className="settings-section">
        <label>Audit & Compliance</label>
        <button className="btn-secondary" disabled>Download Audit Logs</button>
        <button className="btn-secondary" disabled>Schedule Compliance Report</button>
      </div>

      {/* Branding */}
      <div className="settings-section">
        <label htmlFor="org-name">Organization Name</label>
        <input id="org-name" type="text" value={orgName} onChange={e => setOrgName(e.target.value)} />
        {/* Logo upload removed for now (unused variable) */}
      </div>

      {/* About */}
      <div className="settings-section">
        <label>About</label>
        <div>
          <b>SOC Automated Platform</b> <br />
          Version: 1.0.0 <br />
          Build: {process.env.NEXT_PUBLIC_BUILD_HASH || 'dev'} <br />
          Backend: {process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'}
        </div>
      </div>

      <style jsx>{`
        .settings-page {
          max-width: 700px;
          margin: 0 auto;
          padding: 32px 16px;
        }
        .settings-section {
          margin-bottom: 28px;
        }
        label {
          display: block;
          font-weight: 500;
          margin-bottom: 6px;
        }
        input[type="text"], input[type="number"], select {
          width: 100%;
          padding: 8px;
          border-radius: 4px;
          border: 1px solid #cbd5e1;
          margin-bottom: 4px;
        }
        input[type="checkbox"] {
          margin-right: 8px;
        }
        .checkbox-row {
          display: flex;
          gap: 24px;
          margin-bottom: 8px;
        }
        small {
          color: #64748b;
        }
        button.btn-secondary {
          margin-right: 12px;
          margin-bottom: 4px;
        }
      `}</style>
    </div>
  );
}
