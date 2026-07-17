'use client';

import React, { useState, useEffect } from 'react';

export interface Incident {
  alert_id: string;
  timestamp: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  detection_type: string;
  technique_ids: string[];
  indicators: Record<string, string>;
  confidence_score: number;
  raw_log: string;
  explanation: {
    executive_summary: string;
    technical_breakdown: string;
    related_indicators: string[];
    severity_assessment: string;
    confidence: string;
  };
  recommended_actions: Array<{
    action: string;
    risk_level: string;
    requires_approval: boolean;
    reversible: boolean;
    description: string;
  }>;
  assigned_to?: string;
  escalation_level?: 'none' | 'tier1' | 'tier2' | 'tier3';
  timeline?: Array<{
    time: string;
    event: string;
    user?: string;
  }>;
}

interface Props {
  incident: Incident;
}

export default function IncidentCard({ incident }: Props) {
  const [feedback, setFeedback] = useState<'up' | 'down' | null>(null);
  const [comment, setComment] = useState('');
  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [users, setUsers] = useState<string[]>([]);
  const [usersLoading, setUsersLoading] = useState(true);
  const [assignedTo, setAssignedTo] = useState(incident.assigned_to || '');
  const [escalation, setEscalation] = useState<Incident['escalation_level']>(incident.escalation_level || 'none');

  const handleFeedback = (type: 'up' | 'down') => {
    setFeedback(type);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!feedback) return;
    setLoading(true);
    setError(null);
    try {
      const resp = await fetch(`/api/wazuh/incidents/${incident.alert_id}/feedback`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user: users[0] || 'unknown',
          type: feedback,
          comment,
        }),
      });
      if (!resp.ok) throw new Error(await resp.text());
      setSubmitted(true);
      setTimeout(() => setSubmitted(false), 2000);
      setFeedback(null);
      setComment('');
    } catch (err: any) {
      setError(err.message || 'Failed to submit feedback');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetch('/api/users')
      .then(res => res.json())
      .then((data: any) => {
        const userList = Array.isArray(data) ? data.map((u: any) => u.username || u) : [];
        setUsers(userList);
      })
      .catch(() => {
        console.warn('Failed to fetch users for assignment dropdown');
        setUsers([]);
      })
      .finally(() => setUsersLoading(false));
  }, []);

  return (
    <div className={`incident-card severity-${incident.severity}`}>
      <div className="incident-header">
        <div className="incident-id">Alert ID: {incident.alert_id}</div>
        <div className="incident-severity">Severity: {incident.severity}</div>
        <div className="incident-time">{new Date(incident.timestamp).toLocaleString()}</div>
      </div>
      <div className="incident-section" style={{ display: 'flex', gap: 24 }}>
        <div>
          <label>Assigned To:</label>
          <select value={assignedTo} onChange={e => setAssignedTo(e.target.value)} disabled={usersLoading}>
            <option value="">{usersLoading ? 'Loading...' : 'Unassigned'}</option>
            {users.map(u => <option key={u} value={u}>{u}</option>)}
          </select>
        </div>
        <div>
          <label>Escalation:</label>
          <select value={escalation} onChange={e => setEscalation(e.target.value as Incident['escalation_level'])}>
            <option value="none">None</option>
            <option value="tier1">Tier 1</option>
            <option value="tier2">Tier 2</option>
            <option value="tier3">Tier 3</option>
          </select>
        </div>
      </div>
      <div className="incident-section">
        <strong>Detection Type:</strong> {incident.detection_type}<br />
        <strong>Techniques:</strong> {incident.technique_ids.join(', ')}<br />
        <strong>Indicators:</strong>
              {/* Timeline/history section */}
              {incident.timeline && incident.timeline.length > 0 && (
                <div className="incident-section">
                  <strong>Timeline:</strong>
                  <ul className="incident-timeline">
                    {incident.timeline.map((t, i) => (
                      <li key={i}><span className="timeline-time">{new Date(t.time).toLocaleString()}</span> — {t.event} {t.user && <span className="timeline-user">({t.user})</span>}</li>
                    ))}
                  </ul>
                </div>
              )}
        <ul>
          {Object.entries(incident.indicators).map(([k, v]) => (
            <li key={k}><strong>{k}:</strong> {v}</li>
          ))}
        </ul>
        <strong>Confidence:</strong> {incident.confidence_score}
      </div>
      <div className="incident-section">
        <strong>Executive Summary:</strong>
        <div className="incident-summary">{incident.explanation.executive_summary}</div>
        <strong>Technical Breakdown:</strong>
        <div className="incident-technical">{incident.explanation.technical_breakdown}</div>
        <strong>Severity Assessment:</strong> {incident.explanation.severity_assessment}<br />
        <strong>Related Indicators:</strong> {incident.explanation.related_indicators.join(', ')}<br />
        <strong>Confidence & Caveats:</strong> {incident.explanation.confidence}
      </div>
      <div className="incident-section">
        <strong>Recommended Actions:</strong>
        <ul>
          {incident.recommended_actions.map((a, i) => (
            <li key={i}>
              <strong>{a.action}</strong> ({a.risk_level})
              {a.requires_approval && <span> — <em>Requires approval</em></span>}
              {a.reversible && <span> — <em>Reversible</em></span>}
              <div>{a.description}</div>
              <button className="action-btn" onClick={() => fetch(`/api/wazuh/active-response?agent_id=${incident.alert_id}&command=${encodeURIComponent(a.action)}`)}>Execute</button>
            </li>
          ))}
        </ul>
      </div>
      {/* Feedback Section */}
      <div className="incident-section feedback-section">
        <strong>Was this explanation helpful?</strong>
        <div className="feedback-controls">
          <button
            className={`feedback-btn${feedback === 'up' ? ' selected' : ''}`}
            onClick={() => setFeedback('up')}
            aria-label="Thumbs up"
            disabled={submitted || loading}
          >👍</button>
          <button
            className={`feedback-btn${feedback === 'down' ? ' selected' : ''}`}
            onClick={() => setFeedback('down')}
            aria-label="Thumbs down"
            disabled={submitted || loading}
          >👎</button>
        </div>
        <form onSubmit={handleSubmit} className="feedback-form">
          <textarea
            placeholder="Optional comment for improvement..."
            value={comment}
            onChange={e => setComment(e.target.value)}
            rows={2}
            disabled={submitted || loading}
          />
          <button type="submit" className="submit-feedback-btn" disabled={!feedback || submitted || loading}>
            {loading ? 'Submitting...' : submitted ? 'Submitted!' : 'Submit Feedback'}
          </button>
        </form>
        {error && <div style={{ color: 'red', marginTop: 4 }}>{error}</div>}
      </div>
      <style jsx>{`
        .incident-card {
          background: #fff;
          border-radius: 10px;
          box-shadow: 0 2px 8px rgba(0,0,0,0.07);
          margin-bottom: 32px;
          padding: 24px;
          border-left: 6px solid #2563eb;
        }
        .severity-critical { border-left-color: #ef4444; }
        .severity-high { border-left-color: #f59e0b; }
        .severity-medium { border-left-color: #3b82f6; }
        .severity-low { border-left-color: #10b981; }
        .incident-header { display: flex; gap: 24px; font-size: 13px; margin-bottom: 12px; }
        .incident-section { margin-bottom: 18px; }
        .incident-summary { background: #f1f5f9; padding: 8px; border-radius: 6px; margin-bottom: 6px; }
        .incident-technical { background: #f9fafb; padding: 8px; border-radius: 6px; margin-bottom: 6px; font-size: 13px; }
        .action-btn { margin-top: 6px; background: #2563eb; color: #fff; border: none; border-radius: 4px; padding: 6px 14px; cursor: not-allowed; opacity: 0.7; }
        .feedback-section { border-top: 1px solid #e5e7eb; padding-top: 12px; margin-top: 18px; }
        .feedback-controls { margin: 8px 0; }
        .feedback-btn { font-size: 22px; margin-right: 10px; background: none; border: none; cursor: pointer; opacity: 0.7; transition: opacity 0.2s; }
        .feedback-btn.selected, .feedback-btn:active { opacity: 1; }
        .feedback-btn:disabled { cursor: not-allowed; opacity: 0.4; }
        .feedback-form { display: flex; flex-direction: column; gap: 6px; }
        .feedback-form textarea { resize: vertical; border-radius: 4px; border: 1px solid #d1d5db; padding: 6px; font-size: 14px; }
        .submit-feedback-btn { align-self: flex-end; background: #10b981; color: #fff; border: none; border-radius: 4px; padding: 5px 16px; cursor: pointer; opacity: 0.9; transition: opacity 0.2s; }
        .submit-feedback-btn:disabled { opacity: 0.5; cursor: not-allowed; }
      `}</style>
    </div>
  );
}
