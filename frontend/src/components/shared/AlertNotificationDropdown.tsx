import React, { useEffect, useRef, useState } from 'react';

export interface AlertNotification {
  id: string;
  message: string;
  severity: 'info' | 'warning' | 'critical';
  timestamp: string;
}


interface Props {
  alerts: AlertNotification[];
  onAcknowledge: (id: string) => void;
  onClear: (id: string) => void;
}

export default function AlertNotificationDropdown({ alerts, onAcknowledge, onClear }: Props) {
  const [open, setOpen] = useState(false);
  const [severity, setSeverity] = useState<'all' | 'info' | 'warning' | 'critical'>('all');
  const ref = useRef<HTMLDivElement>(null);
  const [readIds, setReadIds] = useState<Set<string>>(new Set());

  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (ref.current && !ref.current.contains(event.target as Node)) {
        setOpen(false);
      }
    }
    if (open) {
      document.addEventListener('mousedown', handleClickOutside);
    } else {
      document.removeEventListener('mousedown', handleClickOutside);
    }
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [open]);

  const filteredAlerts = severity === 'all' ? alerts : alerts.filter(a => a.severity === severity);
  const handleAcknowledge = (id: string) => {
    setReadIds(prev => new Set(prev).add(id));
    onAcknowledge(id);
  };

  return (
    <div className="alert-dropdown-wrapper" ref={ref}>
      <button className="icon-btn" title="Notifications" aria-label="Notifications" onClick={() => setOpen((v) => !v)}>
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path><path d="M13.73 21a2 2 0 0 1-3.46 0"></path></svg>
        {alerts.filter(a => !readIds.has(a.id)).length > 0 && <span className="alert-badge">{alerts.filter(a => !readIds.has(a.id)).length}</span>}
      </button>
      {open && (
        <div className="alert-dropdown">
          <div className="alert-dropdown-header">Alerts</div>
          <div className="alert-filter-row">
            <label htmlFor="alert-severity-select">Severity:</label>
            <select
              id="alert-severity-select"
              value={severity}
              onChange={e => setSeverity(e.target.value as 'all' | 'info' | 'warning' | 'critical')}
            >
              <option value="all">All</option>
              <option value="info">Info</option>
              <option value="warning">Warning</option>
              <option value="critical">Critical</option>
            </select>
          </div>
          {filteredAlerts.length === 0 ? (
            <div className="alert-empty">No alerts for this filter</div>
          ) : (
            <ul className="alert-list">
              {filteredAlerts.map((alert) => (
                <li key={alert.id} className={`alert-item ${alert.severity} ${readIds.has(alert.id) ? 'read' : ''}`}>
                  <div className="alert-msg">{alert.message}</div>
                  <div className="alert-meta">
                    <span className="alert-severity">{alert.severity}</span>
                    <span className="alert-time">{new Date(alert.timestamp).toLocaleTimeString()}</span>
                    {!readIds.has(alert.id) && (
                      <button className="ack-btn" onClick={() => handleAcknowledge(alert.id)} title="Mark as read">✓</button>
                    )}
                    <button className="clear-btn" onClick={() => onClear(alert.id)} title="Remove alert">✕</button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
      <style jsx>{`
        .alert-filter-row {
          display: flex;
          align-items: center;
          gap: 8px;
          padding: 8px 16px 0 16px;
        }
        .alert-filter-row label {
          font-size: 12px;
          color: #64748b;
        }
        .alert-filter-row select {
          font-size: 12px;
          padding: 2px 8px;
          border-radius: 4px;
          border: 1px solid #e5e7eb;
        }
        .alert-dropdown-wrapper { position: relative; display: inline-block; }
        .icon-btn { position: relative; }
        .alert-badge {
          position: absolute;
          top: -4px;
          right: -4px;
          background: #ef4444;
          color: #fff;
          font-size: 10px;
          font-weight: bold;
          border-radius: 50%;
          padding: 2px 6px;
        }
        .alert-dropdown {
          position: absolute;
          right: 0;
          top: 36px;
          min-width: 260px;
          background: #fff;
          border: 1px solid #e5e7eb;
          border-radius: 8px;
          box-shadow: 0 4px 16px rgba(0,0,0,0.08);
          z-index: 100;
        }
        .alert-dropdown-header {
          font-weight: 600;
          padding: 10px 16px;
          border-bottom: 1px solid #e5e7eb;
        }
        .alert-empty {
          padding: 16px;
          color: #64748b;
          text-align: center;
        }
        .alert-list { list-style: none; margin: 0; padding: 0; }
        .alert-item { padding: 10px 16px; border-bottom: 1px solid #f1f5f9; }
        .alert-item:last-child { border-bottom: none; }
        .alert-item.info { background: #f0f9ff; }
        .alert-item.warning { background: #fff7ed; }
        .alert-item.critical { background: #fef2f2; }
        .alert-msg { font-size: 14px; font-weight: 500; }
        .alert-meta { font-size: 11px; color: #64748b; display: flex; gap: 8px; margin-top: 2px; }
        .alert-severity { text-transform: capitalize; }
        .alert-time { margin-left: auto; }
        .alert-item.read { opacity: 0.5; }
        .ack-btn {
          margin-left: 8px;
          background: #e0e7ff;
          border: none;
          border-radius: 4px;
          color: #2563eb;
          font-size: 12px;
          cursor: pointer;
          padding: 2px 6px;
          transition: background 0.2s;
        }
        .ack-btn:hover { background: #c7d2fe; }
        .clear-btn {
          margin-left: 8px;
          background: #fee2e2;
          border: none;
          border-radius: 4px;
          color: #ef4444;
          font-size: 12px;
          cursor: pointer;
          padding: 2px 6px;
          transition: background 0.2s;
        }
        .clear-btn:hover { background: #fecaca; }
              .alert-item.read { opacity: 0.5; }
              .ack-btn {
                margin-left: 8px;
                background: #e0e7ff;
                border: none;
                border-radius: 4px;
                color: #2563eb;
                font-size: 12px;
                cursor: pointer;
                padding: 2px 6px;
                transition: background 0.2s;
              }
              .ack-btn:hover { background: #c7d2fe; }
      `}</style>
    </div>
  );
}
