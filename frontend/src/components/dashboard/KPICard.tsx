'use client';

import React from 'react';

type Variant = 'default' | 'critical' | 'warning' | 'success' | 'info';

interface KPIProps {
  title: string;
  value: string | number;
  subValue?: string;
  change?: number;
  trend?: string;
  variant?: Variant;
  icon?: string | React.ReactNode;
  onClick?: () => void;
}

export default function KPICard({ title, value, subValue, trend, variant = 'default', icon, onClick }: KPIProps) {
  const getColor = () => {
    switch (variant) {
      case 'critical': return '#ef4444';
      case 'warning': return '#f59e0b';
      case 'success': return '#10b981';
      case 'info': return '#3b82f6';
      default: return 'var(--muted)';
    }
  };

  const color = getColor();

  return (
    <div className={`kpi-card ${variant}`} onClick={onClick} role={onClick ? 'button' : undefined} tabIndex={onClick ? 0 : undefined} onKeyDown={onClick ? (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onClick(); } } : undefined}>
      <div className="card-header">
        <span className="card-title">{title}</span>
        <div style={{display:'flex',alignItems:'center',gap:8}}>
          {icon && <span className="card-icon" style={{ color }}>{icon}</span>}
        </div>
      </div>
      <div className="card-body">
        <div className="card-value">{value}</div>
        {subValue && <div className="card-subvalue">{subValue}</div>}
      </div>
      {trend && (
        <div className="card-footer">
          <span className="card-trend" style={{ color }}>{trend}</span>
        </div>
      )}

      <style jsx>{`
        .kpi-card {
          background: #ffffff;
          border: 1px solid #e0e0e0;
          border-radius: 12px;
          padding: 20px;
          display: flex;
          flex-direction: column;
          gap: 12px;
          transition: transform 0.2s, box-shadow 0.2s;
          position: relative;
          overflow: hidden;
          box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }
        .kpi-card[role="button"] {
          cursor: pointer;
        }
        .kpi-card[role="button"]:hover {
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        }
        .kpi-card[role="button"]:active {
          transform: translateY(0);
          box-shadow: 0 2px 6px rgba(0,0,0,0.06);
        }
        .kpi-card.critical {
          background: linear-gradient(135deg, #ffffff 0%, rgba(239, 68, 68, 0.02) 100%);
          border-color: rgba(239, 68, 68, 0.2);
        }
        .card-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }
        .card-title {
          font-size: 11px;
          font-weight: 700;
          color: #64748b;
          text-transform: uppercase;
          letter-spacing: 0.5px;
        }
        .card-value {
          font-size: 28px;
          font-weight: 800;
          color: #1e293b;
          letter-spacing: -0.5px;
        }
        .card-subvalue {
          font-size: 12px;
          color: #64748b;
          margin-top: 2px;
        }
        .card-trend {
          font-size: 11px;
          font-weight: 600;
        }
        .spark-btn {
          background: none;
          border: none;
          padding: 0;
          margin-left: 4px;
          cursor: pointer;
          border-radius: 50%;
          transition: background 0.18s;
          display: flex;
          align-items: center;
        }
        .spark-btn:hover {
          background: #fff7e6;
        }
      `}</style>
    </div>
  );
}
