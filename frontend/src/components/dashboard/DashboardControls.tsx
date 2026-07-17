'use client';

import React from 'react';

interface DashboardControlsProps {
  timeRange?: string;
  onTimeRangeChange?: (range: string) => void;
  onRefresh?: () => void;
  autoRefresh?: boolean;
  onAutoRefreshChange?: (v: boolean) => void;
}

export default function DashboardControls({ 
  timeRange = '24h', 
  onTimeRangeChange = () => {}, 
  onRefresh = () => {},
  autoRefresh = true,
  onAutoRefreshChange = () => {},
}: DashboardControlsProps) {
  const [spinning, setSpinning] = React.useState(false);

  const handleRefresh = () => {
    setSpinning(true);
    onRefresh();
    setTimeout(() => setSpinning(false), 1000);
  };

  const ranges = [
    { label: 'Last 1h', value: '1h' },
    { label: '24h', value: '24h' },
    { label: '7d', value: '7d' },
    { label: '30d', value: '30d' },
  ];

  return (
    <div className="controls">
      <div className="time-picker">
        {ranges.map((r) => (
          <button
            key={r.value}
            className={`picker-btn ${timeRange === r.value ? 'active' : ''}`}
            onClick={() => onTimeRangeChange(r.value)}
          >
            {r.label}
          </button>
        ))}
      </div>
      
      <div className="actions">
        <div className="auto-refresh">
          <span className="label">Auto-refresh</span>
          <button
            type="button"
            className={`toggle ${autoRefresh ? 'active' : ''}`}
            onClick={() => onAutoRefreshChange(!autoRefresh)}
            aria-label={autoRefresh ? 'Disable auto-refresh' : 'Enable auto-refresh'}
          ></button>
        </div>
        <button className={`refresh-btn ${spinning ? 'spinning' : ''}`} onClick={handleRefresh}>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M23 4v6h-6M1 20v-6h6M3.51 9a9 9 0 0114.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0020.49 15" /></svg>
        </button>
      </div>

      <style jsx>{`
        .controls {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 24px;
          flex-wrap: wrap;
          gap: 16px;
        }
        .time-picker {
          display: flex;
          background: var(--card);
          border: 1px solid var(--panel-border);
          padding: 4px;
          border-radius: 8px;
        }
        .picker-btn {
          background: none;
          border: none;
          color: var(--muted);
          padding: 6px 16px;
          font-size: 12px;
          font-weight: 600;
          cursor: pointer;
          border-radius: 6px;
          transition: all 0.2s;
        }
        .picker-btn:hover { color: var(--text); }
        .picker-btn.active {
          background: var(--accent);
          color: white;
        }
        .actions {
          display: flex;
          align-items: center;
          gap: 20px;
        }
        .auto-refresh {
          display: flex;
          align-items: center;
          gap: 10px;
        }
        .label { font-size: 12px; color: var(--muted); }
        .toggle {
          width: 32px;
          height: 16px;
          background: #334155;
          border-radius: 8px;
          position: relative;
          cursor: pointer;
          border: none;
          padding: 0;
          outline: none;
        }
        .toggle::after {
          content: '';
          position: absolute;
          width: 12px;
          height: 12px;
          background: white;
          border-radius: 50%;
          top: 2px;
          left: 2px;
          transition: transform 0.2s;
          pointer-events: none;
        }
        .toggle.active { background: #10b981; }
        .toggle.active::after { transform: translateX(16px); }
        .refresh-btn {
          background: var(--card);
          border: 1px solid var(--panel-border);
          color: var(--text);
          padding: 8px;
          border-radius: 8px;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
        }
        .refresh-btn:hover { background: rgba(255,255,255,0.05); }
        .refresh-btn.spinning svg {
          animation: spin 1s linear infinite;
        }
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}
