'use client';

interface DataErrorProps {
  message?: string;
  onRetry?: () => void;
}

export function DataError({ message = 'Failed to load data. The API is unavailable.', onRetry }: DataErrorProps) {
  return (
    <div className="data-error">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#ef4444" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/>
      </svg>
      <div>
        <div className="data-error-title">Connection Error</div>
        <div className="data-error-msg">{message}</div>
      </div>
      {onRetry && <button className="data-error-btn" onClick={onRetry}>Retry</button>}
      <style jsx>{`
        .data-error {
          display: flex;
          align-items: center;
          gap: 12px;
          padding: 14px 18px;
          background: #fef2f2;
          border: 1px solid #fecaca;
          border-radius: 10px;
          color: #dc2626;
          font-size: 13px;
        }
        .data-error-title {
          font-weight: 700;
          font-size: 13px;
        }
        .data-error-msg {
          color: #b91c1c;
          font-size: 12px;
          margin-top: 1px;
        }
        .data-error-btn {
          margin-left: auto;
          padding: 6px 14px;
          background: #dc2626;
          color: white;
          border: none;
          border-radius: 6px;
          font-size: 12px;
          font-weight: 600;
          cursor: pointer;
          transition: background 0.15s;
          flex-shrink: 0;
        }
        .data-error-btn:hover {
          background: #b91c1c;
        }
      `}</style>
    </div>
  );
}
