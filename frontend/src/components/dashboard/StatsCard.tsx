'use client';

import React from 'react';

type Props = {
  title: string;
  value: React.ReactNode;
  delta?: string;
};

export default function StatsCard({ title, value, delta }: Props) {
  return (
    <div className="stats-card">
      <div className="card-title">{title}</div>
      <div className="card-value">{value}</div>
      {delta && <div className="card-delta">{delta}</div>}
      
      <style jsx>{`
        .stats-card {
           background: var(--card);
           padding: 24px;
           border-radius: 12px;
           border: 1px solid var(--panel-border);
           transition: transform 0.2s, background 0.2s;
           cursor: default;
        }
        .stats-card:hover {
           background: rgba(255,255,255,0.02);
           transform: translateY(-2px);
        }
        .card-title {
           font-size: 11px;
           color: var(--muted);
           font-weight: 600;
           text-transform: uppercase;
           letter-spacing: 0.5px;
           margin-bottom: 8px;
        }
        .card-value {
           font-size: 24px;
           font-weight: 700;
           color: var(--text);
           letter-spacing: -0.5px;
        }
        .card-delta {
           font-size: 11px;
           margin-top: 8px;
           color: var(--accent);
           background: rgba(37, 99, 235, 0.1);
           padding: 2px 8px;
           border-radius: 4px;
           display: inline-block;
        }
      `}</style>
    </div>
  );
}
