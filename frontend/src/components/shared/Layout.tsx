'use client';

import React from 'react';
import Topbar from './Topbar';
import Sidebar from './Sidebar';
import AlertNotificationDropdown, { AlertNotification } from './AlertNotificationDropdown';
import AlertSSEListener from './AlertSSEListener';
import AssistantSidebar from './AssistantSidebar';

type Props = {
  children: React.ReactNode;
};


export default function Layout({ children }: Props) {
  const [sidebarOpen, setSidebarOpen] = React.useState(true);
  const [assistantOpen, setAssistantOpen] = React.useState(false);
  const [alerts, setAlerts] = React.useState<AlertNotification[]>([]);

  // Add new alert to the top, keep max 20
  const handleNewAlert = (alert: AlertNotification) => {
    setAlerts((prev) => [alert, ...prev].slice(0, 20));
  };
  const handleAcknowledge = () => {
    // No-op, handled locally in dropdown for now
  };
  const handleClear = (id: string) => {
    setAlerts((prev) => prev.filter(a => a.id !== id));
  };

  React.useEffect(() => {
    const handleAnalyze = () => setAssistantOpen(true);
    window.addEventListener('analyze-with-ai', handleAnalyze);
    return () => window.removeEventListener('analyze-with-ai', handleAnalyze);
  }, []);

  return (
    <div className={`app-root ${sidebarOpen ? 'sidebar-open' : ''} ${assistantOpen ? 'assistant-open' : ''}`}>
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <AlertSSEListener onAlert={handleNewAlert} />
      <div className="app-frame">
        <Topbar 
          onMenu={() => setSidebarOpen((s) => !s)} 
          onAssistant={() => setAssistantOpen((s) => !s)}
          notificationDropdown={<AlertNotificationDropdown alerts={alerts} onAcknowledge={handleAcknowledge} onClear={handleClear} />} 
        />
        <main className="app-main">{children}</main>
        <footer className="app-footer">© {new Date().getFullYear()} SOC Automated Platform</footer>
      </div>
      <AssistantSidebar open={assistantOpen} onClose={() => setAssistantOpen(false)} />
      <style jsx>{`
        .app-root {
          display: flex;
          min-height: 100vh;
          background: var(--bg);
          color: var(--text);
          overflow-x: hidden;
        }
        .app-frame {
          flex: 1;
          display: flex;
          flex-direction: column;
          min-height: 100vh;
          transition: margin-right 0.3s cubic-bezier(0.4, 0, 0.2, 1), margin-left 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        .app-root.sidebar-open .app-frame {
          margin-left: 282px; /* 250px width + 16px left margin + 16px right gap */
        }
        .app-root.assistant-open .app-frame {
          margin-right: 450px;
        }
        .app-main {
          padding: 24px;
          flex: 1;
        }
        .app-footer {
          padding: 12px 24px;
          border-top: 1px solid var(--panel-border);
          font-size: 12px;
          color: var(--muted);
          text-align: center;
        }
        @media (max-width: 900px) {
          .app-root.assistant-open {
            padding-right: 0;
          }
          .app-root.sidebar-open .app-frame {
            transform: translateX(250px);
          }
        }
      `}</style>
    </div>
  );
}
