import React from 'react';
import { DataError } from '../shared/DataError';

interface PatchDetailsModalProps {
  open: boolean;
  onClose: () => void;
  cve: {
    id: string;
    severity: string;
    score: number;
    asset: string;
    status: string;
  } | null;
}

export default function PatchDetailsModal({ open, onClose, cve }: PatchDetailsModalProps) {
  if (!open || !cve) return null;
  return (
    <div className="patch-modal-overlay" onClick={onClose}>
      <div className="patch-modal" role="dialog" aria-modal="true" onClick={e => e.stopPropagation()}>
        <h2>Patch Details: {cve.id}</h2>
        <div><strong>Asset:</strong> {cve.asset}</div>
        <div><strong>Severity:</strong> {cve.severity} (CVSS {cve.score})</div>
        <div><strong>Status:</strong> {cve.status}</div>
        <DataError message="No patch details available for this CVE." />
        <button className="close-btn" onClick={onClose}>Close</button>
        <style jsx>{`
          .patch-modal-overlay {
            position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
            background: rgba(0,0,0,0.25); z-index: 1000; display: flex; align-items: center; justify-content: center;
          }
          .patch-modal {
            background: #fff; border-radius: 12px; padding: 32px 28px; min-width: 340px; max-width: 90vw; box-shadow: 0 4px 32px rgba(0,0,0,0.13);
            display: flex; flex-direction: column; gap: 12px;
          }
          .patch-desc { margin: 12px 0; font-size: 15px; color: #374151; }
          .patch-link { color: #2563eb; text-decoration: underline; font-size: 14px; }
          .close-btn { margin-top: 10px; align-self: flex-end; background: #2563eb; color: #fff; border: none; border-radius: 6px; padding: 7px 18px; font-weight: 600; cursor: pointer; }
        `}</style>
      </div>
    </div>
  );
}
