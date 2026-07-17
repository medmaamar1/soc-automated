'use client';

import React from 'react';

export default function SeverityDistribution() {
  return (
    <div className="severity-dist">
      <div className="bar-container">
        <div className="bar critical" style={{ width: '15%' }}></div>
        <div className="bar high" style={{ width: '25%' }}></div>
        <div className="bar medium" style={{ width: '40%' }}></div>
        <div className="bar low" style={{ width: '20%' }}></div>
      </div>
      
      <div className="legend">
        <div className="legend-item">
          <span className="dot critical"></span>
          <span className="label">Critical</span>
          <span className="val">15%</span>
        </div>
        <div className="legend-item">
          <span className="dot high"></span>
          <span className="label">High</span>
          <span className="val">25%</span>
        </div>
        <div className="legend-item">
          <span className="dot medium"></span>
          <span className="label">Medium</span>
          <span className="val">40%</span>
        </div>
        <div className="legend-item">
          <span className="dot low"></span>
          <span className="label">Low</span>
          <span className="val">20%</span>
        </div>
      </div>

      <style jsx>{`
        .severity-dist {
          display: flex;
          flex-direction: column;
          gap: 20px;
        }
        .bar-container {
          height: 12px;
          display: flex;
          background: rgba(255,255,255,0.05);
          border-radius: 6px;
          overflow: hidden;
        }
        .bar.critical { background: #ef4444; }
        .bar.high { background: #f59e0b; }
        .bar.medium { background: #3b82f6; }
        .bar.low { background: #10b981; }

        .legend {
          display: flex;
          flex-direction: column;
          gap: 12px;
        }
        .legend-item {
          display: flex;
          align-items: center;
          font-size: 13px;
        }
        .dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          margin-right: 12px;
        }
        .dot.critical { background: #ef4444; }
        .dot.high { background: #f59e0b; }
        .dot.medium { background: #3b82f6; }
        .dot.low { background: #10b981; }
        
        .label {
          color: var(--muted);
          flex: 1;
        }
        .val {
          font-weight: 600;
          color: var(--text);
        }
      `}</style>
    </div>
  );
}
