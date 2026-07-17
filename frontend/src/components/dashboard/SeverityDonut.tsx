'use client';

import React from 'react';
import { DataError } from '../shared/DataError';

interface SeverityDonutProps {
  data?: Array<{ name: string; value: number }>;
}

export default function SeverityDonut({ data: incomingData }: SeverityDonutProps) {
  const colors: Record<string, string> = {
    'Critical': '#ef4444',
    'High': '#f59e0b',
    'Medium': '#facc15',
    'Low': '#4ade80',
    'Info': '#94a3b8'
  };

  const data = incomingData ? incomingData.map(d => ({
    label: d.name,
    value: d.value,
    color: colors[d.name] || '#94a3b8'
  })) : [];

  if (!incomingData || data.length === 0) {
    return <DataError message="No severity data available." />;
  }

  

  const total = data.reduce((acc, item) => acc + item.value, 0);
  
  const handleSparkClick = (item: typeof data[0]) => {
    const prompt = `Explain the significance of ${item.label} severity alerts (${item.value} alerts). What actions should a SOC analyst take?`;
    window.dispatchEvent(new CustomEvent('analyze-with-ai', { detail: { message: prompt } }));
  };

  return (
    <div className="severity-donut">
      <div className="chart-container">
        <svg viewBox="0 0 100 100" className="donut-svg">
          <circle cx="50" cy="50" r="40" fill="transparent" stroke="#e2e8f0" strokeWidth="12" />
          {(() => {
            const circumference = 2 * Math.PI * 40;
            let offset = 0;
            return data.filter(item => item.value > 0).map((item, i) => {
              const fraction = item.value / total;
              const dashLen = fraction * circumference;
              const seg = (
                <circle key={i} cx="50" cy="50" r="40" fill="transparent"
                  stroke={item.color} strokeWidth="12"
                  strokeDasharray={`${dashLen} ${circumference - dashLen}`}
                  strokeDashoffset={-offset}
                />
              );
              offset += dashLen;
              return seg;
            });
          })()}
        </svg>
        <div className="chart-center">
          <div className="total-num">{total}</div>
          <div className="total-label">Alerts</div>
        </div>
      </div>

      <div className="legend">
        {data.map(item => (
          <div key={item.label} className="legend-item">
            <span className="dot" style={{ backgroundColor: item.color }}></span>
            <span className="label">{item.label}</span>
            <span className="val">{item.value}</span>
            <button
              className="spark-btn"
              title="Ask AI about this severity"
              onClick={() => handleSparkClick(item)}
              style={{ marginLeft: 8, background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}
            >
              <svg width="16" height="16" viewBox="0 0 20 20" fill="none">
                <path d="M10 2l1.5 5H17l-4 3 1.5 5-4-3-4 3L7 10 3 7h5.5L10 2z" stroke="#3b82f6" strokeWidth="1.5" fill="#e0f2fe" />
              </svg>
            </button>
          </div>
        ))}
      </div>

      <style jsx>{`
        .severity-donut {
          display: flex;
          align-items: center;
          gap: 24px;
        }
        .chart-container {
          position: relative;
          width: 140px;
          height: 140px;
        }
        .donut-svg {
          transform: rotate(-90deg);
        }
        .chart-center {
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          text-align: center;
        }
        .total-num {
          font-size: 20px;
          font-weight: 800;
          color: #1e293b;
        }
        .total-label {
          font-size: 10px;
          color: #64748b;
          text-transform: uppercase;
        }
        .legend {
          display: flex;
          flex-direction: column;
          gap: 8px;
          flex: 1;
        }
        .legend-item {
          display: flex;
          align-items: center;
          font-size: 12px;
          color: #1e293b;
        }
        .dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          margin-right: 8px;
        }
        .label {
          flex: 1;
          color: #64748b;
        }
        .val {
          font-weight: 600;
        }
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
      `}</style>
    </div>
  );
}
