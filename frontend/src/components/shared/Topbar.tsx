'use client';

import React from 'react';

type Props = {
  onMenu: () => void;
  onAssistant?: () => void;
  notificationDropdown?: React.ReactNode;
};

export default function Topbar({ onMenu, onAssistant, notificationDropdown }: Props) {
  return (
    <>
    <header className="topbar">
      <button className="menu-btn" onClick={onMenu} aria-label="Toggle sidebar">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
      </button>
      <div className="topbar-title">SOC Dashboard</div>
      <div className="topbar-actions">
        {onAssistant && (
          <button className="assistant-trigger" onClick={onAssistant}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>
            AI Assistant
          </button>
        )}
        {notificationDropdown}
        <div className="profile-disc">JD</div>
      </div>
    </header>
    <style jsx>{`
      .topbar {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 24px;
        background: var(--card);
        border-bottom: 1px solid var(--panel-border);
        height: 64px;
      }
      .menu-btn {
        background: transparent;
        border: 0;
        color: #64748b;
        cursor: pointer;
        display: flex;
        align-items: center;
        padding: 8px;
        border-radius: 6px;
        transition: all 0.2s ease;
      }
      .menu-btn:hover {
        background: #f1f5f9;
        color: #0f172a;
      }
      .topbar-title {
        font-weight: 600;
        font-size: 16px;
        color: var(--text);
      }
      .topbar-actions {
        margin-left: auto;
        display: flex;
        align-items: center;
        gap: 16px;
      }
      .icon-btn {
        background: transparent;
        border: none;
        color: var(--muted);
        cursor: pointer;
        padding: 4px;
      }
      .icon-btn:hover { color: var(--text); }
      .assistant-trigger {
        background: #2563eb;
        border: none;
        color: white;
        padding: 8px 14px;
        border-radius: 8px;
        cursor: pointer;
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 13px;
        font-weight: 500;
        transition: all 0.2s ease;
        box-shadow: 0 2px 6px rgba(37, 99, 235, 0.15);
      }
      .assistant-trigger:hover {
        background: #1d4ed8;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
      }
      .profile-disc {
        width: 32px;
        height: 32px;
        background: #f1f5f9;
        color: #475569;
        border: 1px solid #e2e8f0;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 11px;
        font-weight: 600;
      }
    `}</style>
    </>
  );
}
