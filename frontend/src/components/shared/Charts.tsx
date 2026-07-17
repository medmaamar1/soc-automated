'use client';

import React, { useRef, useEffect } from 'react';

interface DataPoint {
  label: string;
  value: number;
  color?: string;
}

interface BarChartProps {
  data: DataPoint[];
  height?: number;
  showValues?: boolean;
  horizontal?: boolean;
}

export function BarChart({ data, height = 200, showValues = true, horizontal = false }: BarChartProps) {
  const maxValue = Math.max(...data.map(d => d.value), 1);
  const defaultColors = ['#2563eb', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];

  if (horizontal) {
    return (
      <div style={{ height, overflow: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse' }}>
          <tbody>
            {data.map((item, i) => {
              const percent = (item.value / maxValue) * 100;
              return (
                <tr key={i}>
                  <td style={{ padding: '8px 12px 8px 0', fontSize: '12px', color: '#64748b', whiteSpace: 'nowrap', width: '100px' }}>
                    {item.label}
                  </td>
                  <td style={{ padding: '8px 0' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <div style={{ flex: 1, height: '20px', background: '#f1f5f9', borderRadius: '4px', overflow: 'hidden' }}>
                        <div style={{ width: `${percent}%`, height: '100%', background: item.color || defaultColors[i % defaultColors.length], borderRadius: '4px', transition: 'width 0.3s' }} />
                      </div>
                      {showValues && <span style={{ fontSize: '12px', fontWeight: 600, color: '#0f172a', minWidth: '40px', textAlign: 'right' }}>{item.value}</span>}
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    );
  }

  return (
    <div style={{ height, display: 'flex', alignItems: 'flex-end', gap: '8px', padding: '16px 0' }}>
      {data.map((item, i) => {
        const percent = (item.value / maxValue) * 100;
        return (
          <div key={i} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px' }}>
            {showValues && <span style={{ fontSize: '11px', fontWeight: 600, color: '#64748b' }}>{item.value}</span>}
            <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'flex-end' }}>
              <div
                style={{
                  width: '100%',
                  height: `${percent}%`,
                  background: item.color || defaultColors[i % defaultColors.length],
                  borderRadius: '4px 4px 0 0',
                  transition: 'height 0.3s',
                  minHeight: '4px',
                }}
                title={`${item.label}: ${item.value}`}
              />
            </div>
            <span style={{ fontSize: '10px', color: '#64748b', textAlign: 'center', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', maxWidth: '100%' }}>
              {item.label}
            </span>
          </div>
        );
      })}
    </div>
  );
}

interface DonutChartProps {
  data: DataPoint[];
  size?: number;
  thickness?: number;
  showLegend?: boolean;
  centerLabel?: string;
  centerValue?: string | number;
}

export function DonutChart({ data, size = 160, thickness = 24, showLegend = true, centerLabel, centerValue }: DonutChartProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const total = data.reduce((sum, d) => sum + d.value, 0);
  const colors = ['#2563eb', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6', '#f97316'];

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const dpr = window.devicePixelRatio || 1;
    canvas.width = size * dpr;
    canvas.height = size * dpr;
    ctx.scale(dpr, dpr);

    const centerX = size / 2;
    const centerY = size / 2;
    const radius = (size - thickness) / 2;

    ctx.clearRect(0, 0, size, size);

    let startAngle = -Math.PI / 2;

    data.forEach((item, i) => {
      const sliceAngle = (item.value / total) * 2 * Math.PI;
      const color = item.color || colors[i % colors.length];

      ctx.beginPath();
      ctx.moveTo(centerX, centerY);
      ctx.arc(centerX, centerY, radius, startAngle, startAngle + sliceAngle);
      ctx.closePath();
      ctx.fillStyle = color;
      ctx.fill();

      startAngle += sliceAngle;
    });

    ctx.beginPath();
    ctx.arc(centerX, centerY, radius - thickness / 2, 0, 2 * Math.PI);
    ctx.fillStyle = 'white';
    ctx.fill();
  }, [data, size, thickness, total]);

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '24px' }}>
      <div style={{ position: 'relative' }}>
        <canvas ref={canvasRef} style={{ width: size, height: size }} />
        {(centerLabel || centerValue) && (
          <div style={{ position: 'absolute', top: '50%', left: '50%', transform: 'translate(-50%, -50%)', textAlign: 'center' }}>
            {centerValue && <div style={{ fontSize: '24px', fontWeight: 700, color: '#0f172a' }}>{centerValue}</div>}
            {centerLabel && <div style={{ fontSize: '11px', color: '#64748b' }}>{centerLabel}</div>}
          </div>
        )}
      </div>

      {showLegend && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
          {data.map((item, i) => (
            <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <div style={{ width: '12px', height: '12px', borderRadius: '3px', background: item.color || colors[i % colors.length] }} />
              <span style={{ fontSize: '12px', color: '#334155' }}>{item.label}</span>
              <span style={{ fontSize: '12px', fontWeight: 600, color: '#64748b', marginLeft: 'auto' }}>
                {total > 0 ? Math.round((item.value / total) * 100) : 0}%
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

interface LineChartProps {
  data: { label?: string; value: number }[];
  height?: number;
  color?: string;
  fill?: boolean;
  showDots?: boolean;
  showGrid?: boolean;
}

export function LineChart({ data, height = 200, color = '#2563eb', fill = true, showDots = true, showGrid = true }: LineChartProps) {
  if (!data || data.length === 0) {
    return <div style={{ height, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#94a3b8' }}>No data</div>;
  }

  const maxValue = Math.max(...data.map(d => d.value), 1);
  const minValue = Math.min(...data.map(d => d.value), 0);
  const range = maxValue - minValue || 1;
  const padding = { top: 20, right: 20, bottom: 30, left: 40 };
  const width = 600;
  const chartWidth = width - padding.left - padding.right;
  const chartHeight = height - padding.top - padding.bottom;

  const points = data.map((d, i) => ({
    x: padding.left + (i / (data.length - 1 || 1)) * chartWidth,
    y: padding.top + chartHeight - ((d.value - minValue) / range) * chartHeight,
  }));

  const pathD = points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ');
  const lastPoint = points[points.length - 1];
  const areaD = lastPoint ? `${pathD} L ${lastPoint.x} ${padding.top + chartHeight} L ${padding.left} ${padding.top + chartHeight} Z` : pathD;

  return (
    <div style={{ height, overflow: 'auto' }}>
      <svg width="100%" height={height} viewBox={`0 0 ${width} ${height}`} preserveAspectRatio="none">
        {showGrid && (
          <g>
            {[0, 0.25, 0.5, 0.75, 1].map((ratio, i) => (
              <line
                key={i}
                x1={padding.left}
                y1={padding.top + chartHeight * (1 - ratio)}
                x2={width - padding.right}
                y2={padding.top + chartHeight * (1 - ratio)}
                stroke="#f1f5f9"
                strokeWidth="1"
              />
            ))}
          </g>
        )}

        {fill && (
          <path d={areaD} fill={color} fillOpacity="0.1" />
        )}

        <path d={pathD} fill="none" stroke={color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />

        {showDots && points.map((p, i) => (
          <circle key={i} cx={p.x} cy={p.y} r="4" fill={color} stroke="white" strokeWidth="2" />
        ))}

        {data.map((d, i) => (
          <text
            key={i}
            x={points[i].x}
            y={height - 8}
            textAnchor="middle"
            fontSize="10"
            fill="#94a3b8"
          >
            {d.label}
          </text>
        ))}

        {[maxValue, (maxValue + minValue) / 2, minValue].map((val, i) => (
          <text key={i} x={padding.left - 8} y={padding.top + chartHeight * (1 - (val - minValue) / range) + 4} textAnchor="end" fontSize="10" fill="#94a3b8">
            {Math.round(val)}
          </text>
        ))}
      </svg>
    </div>
  );
}

interface StatCardProps {
  title: string;
  value: string | number;
  change?: number;
  icon?: React.ReactNode;
  color?: string;
}

export function StatCard({ title, value, change, icon, color = '#2563eb' }: StatCardProps) {
  const isPositive = change && change > 0;
  const isNegative = change && change < 0;

  return (
    <div style={{ background: 'white', borderRadius: '12px', border: '1px solid #e5e7eb', padding: '20px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px' }}>
        <span style={{ fontSize: '12px', fontWeight: 600, color: '#64748b', textTransform: 'uppercase' }}>{title}</span>
        {icon && <div style={{ color }}>{icon}</div>}
      </div>
      <div style={{ fontSize: '28px', fontWeight: 700, color: '#0f172a', marginBottom: '8px' }}>{value}</div>
      {change !== undefined && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '4px',
          fontSize: '12px',
          fontWeight: 600,
          color: isPositive ? '#10b981' : isNegative ? '#ef4444' : '#64748b',
        }}>
          {isPositive && <span>↑</span>}
          {isNegative && <span>↓</span>}
          <span>{Math.abs(change).toFixed(1)}%</span>
          <span style={{ color: '#94a3b8', fontWeight: 400 }}>vs last period</span>
        </div>
      )}
    </div>
  );
}
