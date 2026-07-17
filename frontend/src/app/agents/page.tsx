'use client';

import React from 'react';
import AgentStatus from '../../components/agents/AgentStatus';
import AgentListPremium from '../../components/agents/AgentListPremium';

export default function AgentsPage() {
  return (
    <div className="agents-page">
      <div className="header-actions">
        <h1>Endpoint Monitoring</h1>
        <div className="top-btns">
          <button className="btn-primary" id="deploy-agent-btn">Deploy Agent</button>
        </div>
      </div>
      
      <div className="agents-layout">
        <div className="main-content">
          <AgentListPremium />
        </div>

        <div className="side-bar">
          <div className="premium-card">
            <h3>Distribution</h3>
            <div className="mt-4">
               <AgentStatus />
            </div>
          </div>
        </div>
      </div>

      <style jsx>{`
        .agents-page { 
          animation: fadeIn 0.4s ease-out; 
          padding: 40px;
          background: #fdfdfd;
          min-height: 100vh;
        }
        @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
        
        .header-actions { 
          display: flex; 
          justify-content: space-between; 
          align-items: center; 
          margin-bottom: 40px; 
          max-width: 1600px;
          margin-left: auto;
          margin-right: auto; 
        }
        h1 { font-size: 28px; font-weight: 800; color: #0f172a; margin: 0; letter-spacing: -0.02em; }

        .top-btns { display: flex; gap: 16px; }
        .btn-primary { 
          background: #2563eb; 
          color: white; 
          border: none; 
          padding: 12px 24px; 
          border-radius: 12px; 
          font-weight: 700; 
          font-size: 15px; 
          cursor: pointer; 
          transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1); 
          box-shadow: 0 4px 12px rgba(37, 99, 235, 0.15); 
        }
        .btn-primary:hover { 
          background: #1d4ed8; 
          transform: translateY(-2px); 
          box-shadow: 0 8px 20px rgba(37, 99, 235, 0.25); 
        }

        .agents-layout { 
          display: grid; 
          grid-template-columns: 1fr 340px; 
          gap: 32px; 
          max-width: 1600px;
          margin: 0 auto;
        }

        .main-content {
          width: 100%;
        }

        .premium-card { 
          background: white; 
          border: 1px solid #f1f5f9; 
          border-radius: 20px; 
          padding: 28px; 
          box-shadow: 0 4px 20px rgba(0, 0, 0, 0.03);
        }
        .premium-card h3 { 
          font-size: 13px; 
          font-weight: 800; 
          text-transform: uppercase; 
          letter-spacing: 0.1em; 
          color: #94a3b8; 
          margin: 0 0 20px 0; 
        }
        .mt-4 { margin-top: 16px; }
      `}</style>
    </div>
  );
}
