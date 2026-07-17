'use client';

import React, { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { api } from '../../services/api';

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: number;
}

interface Conversation {
  id: string;
  name: string;
  messages: Message[];
  createdAt: number;
}

interface Persona {
  id: string;
  name: string;
  prompt: string;
  description: string;
  icon: string;
}

const PERSONAS: Persona[] = [
  { id: 'soc-analyst', name: 'SOC Analyst', prompt: 'You are a senior SOC analyst specializing in threat detection and incident response.', description: 'Monitor alerts, analyze threats', icon: '🛡️' },
  { id: 'threat-hunter', name: 'Threat Hunter', prompt: 'You are a threat hunter focused on proactively identifying hidden threats.', description: 'Proactively search for threats', icon: '🎯' },
  { id: 'incident-responder', name: 'Incident Responder', prompt: 'You are an incident responder expert in handling security breaches.', description: 'Contain breaches, eradicate threats', icon: '🚨' },
  { id: 'malware-analyst', name: 'Malware Analyst', prompt: 'You are a malware analyst specializing in reverse engineering.', description: 'Analyze malicious behavior', icon: '🦠' },
  { id: 'compliance-auditor', name: 'Compliance Auditor', prompt: 'You are a compliance auditor focused on regulatory requirements.', description: 'Audit security controls', icon: '📋' },
];

export default function AssistantSidebar({ open, onClose }: { open: boolean; onClose?: () => void }) {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [config, setConfig] = useState({
    persona: 'soc-analyst',
    model: 'gpt-4',
    temperature: 0.7,
  });
  const messagesEnd = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const saved = localStorage.getItem('soc_conversations');
    if (saved) {
      const convs = JSON.parse(saved);
      setConversations(convs);
      if (convs.length > 0) {
        setCurrentConversationId(convs[0].id);
        setMessages(convs[0].messages);
      }
    }
  }, []);

  useEffect(() => {
    localStorage.setItem('soc_conversations', JSON.stringify(conversations));
  }, [conversations]);

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const createNewChat = () => {
    const id = `conv-${Date.now()}`;
    const newConv: Conversation = { id, name: `Chat ${conversations.length + 1}`, messages: [], createdAt: Date.now() };
    setConversations([newConv, ...conversations]);
    setCurrentConversationId(id);
    setMessages([]);
  };

  const sendMessage = async () => {
    if (!input.trim() || loading) return;
    const textToSend = input;
    setInput('');
    await handleSendMessage(textToSend);
  };

  const handleSendMessage = async (text: string) => {
    if (loading) return;
    const userMsg: Message = { role: 'user', content: text, timestamp: Date.now() };
    const newMessages = [...messages, userMsg];
    setMessages(newMessages);
    setLoading(true);

    try {
      const persona = PERSONAS.find(p => p.id === config.persona);
      let threadId = currentConversationId;
      if (!threadId) {
        threadId = `conv-${Date.now()}`;
      }

      const res = await fetch('/api/brain/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: userMsg.content,
          systemPrompt: persona?.prompt || '',
          model: config.model,
          temperature: config.temperature,
          threadId: threadId
        }),
      });
      const data = await res.json();
      const assistantMsg: Message = { role: 'assistant', content: data.reply || data.response || 'No response', timestamp: Date.now() };
      const updatedMessages = [...newMessages, assistantMsg];
      setMessages(updatedMessages);
      
      if (currentConversationId) {
        setConversations(prev => prev.map(c => c.id === currentConversationId ? { ...c, messages: updatedMessages } : c));
      } else {
        setConversations([{ id: threadId, name: userMsg.content.substring(0, 20) + '...', messages: updatedMessages, createdAt: Date.now() }, ...conversations]);
        setCurrentConversationId(threadId);
      }
    } catch (err) {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Connection error', timestamp: Date.now() }]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const handleAnalyzeEvent = (e: Event) => {
      const customEvent = e as CustomEvent<{ message: string }>;
      if (customEvent.detail && customEvent.detail.message) {
        if (!currentConversationId) {
          createNewChat();
        }
        handleSendMessage(customEvent.detail.message);
      }
    };
    window.addEventListener('analyze-with-ai', handleAnalyzeEvent);
    return () => window.removeEventListener('analyze-with-ai', handleAnalyzeEvent);
  }, [currentConversationId, messages, loading, config]);

  return (
    <div className={`assistant-sidebar ${open ? 'open' : ''}`}>
      <div className="sidebar-header">
        <div className="header-top">
          <div className="title">
            <span className="sparkle">✨</span>
            <h2>SOC Intelligence</h2>
          </div>
          <button onClick={onClose} className="close-btn">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <line x1="18" y1="6" x2="6" y2="18" />
              <line x1="6" y1="6" x2="18" y2="18" />
            </svg>
          </button>
        </div>
      </div>

      <div className="chat-container">
        {messages.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">🤖</div>
            <h3>How can I assist your investigation?</h3>
            <p>Select a persona and start chatting for threat analysis or compliance help.</p>
            <div className="quick-actions">
              <button onClick={() => setInput("Analyze the last 24h trend spikes")} className="quick-btn">Analyze trends</button>
              <button onClick={() => setInput("Check for SSH brute force patterns")} className="quick-btn">Search SSH brute force</button>
            </div>
          </div>
        ) : (
          <div className="messages-list">
            {messages.map((m, i) => (
              <div key={i} className={`message-wrapper ${m.role}`}>
                <div className={`message-bubble ${m.role}`}>
                  {m.role === 'assistant' ? (
                    <ReactMarkdown remarkPlugins={[remarkGfm]} components={{
                      h3: ({ children }) => <h3 className="md-h3">{children}</h3>,
                      h4: ({ children }) => <h4 className="md-h4">{children}</h4>,
                      strong: ({ children }) => <strong className="md-strong">{children}</strong>,
                      ul: ({ children }) => <ul className="md-ul">{children}</ul>,
                      ol: ({ children }) => <ol className="md-ol">{children}</ol>,
                      li: ({ children }) => <li className="md-li">{children}</li>,
                      p: ({ children }) => <p className="md-p">{children}</p>,
                      code: ({ children }) => <code className="md-code">{children}</code>,
                      pre: ({ children }) => <pre className="md-pre">{children}</pre>,
                    }}>{m.content}</ReactMarkdown>
                  ) : (
                    m.content
                  )}
                </div>
              </div>
            ))}
            {loading && (
              <div className="message-wrapper assistant">
                <div className="message-bubble assistant loading">
                  <span className="dot"></span><span className="dot"></span><span className="dot"></span>
                </div>
              </div>
            )}
            <div ref={messagesEnd} />
          </div>
        )}
      </div>

      <div className="input-container">
        <div className="input-persona-row">
          <div className="persona-select-wrapper">
            <span className="persona-icon">{PERSONAS.find(p => p.id === config.persona)?.icon || '✨'}</span>
            <select 
              value={config.persona}
              onChange={(e) => setConfig({...config, persona: e.target.value})}
              className="modern-persona-select"
            >
              {PERSONAS.map(p => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
            <svg className="dropdown-icon" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="6 9 12 15 18 9"></polyline></svg>
          </div>
        </div>
        <div className="input-wrapper">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && sendMessage()}
            placeholder="Ask anything about the SOC environment..."
            rows={1}
          />
          <button onClick={sendMessage} disabled={!input.trim() || loading} className="send-btn">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="22" y1="2" x2="11" y2="13" />
              <polygon points="22 2 15 22 11 13 2 9 22 2" />
            </svg>
          </button>
        </div>
        <div className="input-footer">
          <button onClick={createNewChat} className="new-chat-link">New Chat</button>
        </div>
      </div>

      <style jsx>{`
        .assistant-sidebar {
          position: fixed;
          top: 0;
          right: 0;
          width: 450px;
          height: 100vh;
          display: flex;
          flex-direction: column;
          background: #ffffff;
          border-left: 1px solid #e2e8f0;
          box-shadow: -4px 0 25px rgba(0,0,0,0.06);
          z-index: 1000;
          transform: translateX(100%);
          transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }
        
        .assistant-sidebar.open {
          transform: translateX(0);
        }

        .sidebar-header {
          padding: 24px;
          border-bottom: 1px solid #f1f5f9;
          background: #f8fafc;
        }

        .header-top {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }

        .title {
          display: flex;
          align-items: center;
          gap: 10px;
        }

        .sparkle { font-size: 20px; }
        .title h2 { 
          font-size: 18px; 
          font-weight: 800; 
          color: #0f172a; 
          margin: 0; 
          letter-spacing: -0.02em;
        }

        .close-btn {
        }

        .persona-btn .icon { font-size: 14px; }
        .persona-btn .label { font-size: 11px; font-weight: 600; white-space: nowrap; }

        .chat-container {
          flex: 1;
          overflow-y: auto;
          background: #fdfdfd;
          padding: 20px;
        }

        .empty-state {
          height: 100%;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          text-align: center;
          color: #64748b;
        }

        .empty-icon { font-size: 40px; margin-bottom: 16px; }
        .empty-state h3 { font-size: 18px; color: #0f172a; margin-bottom: 8px; }
        .empty-state p { font-size: 13px; line-height: 1.5; max-width: 240px; }

        .quick-actions {
          display: flex;
          flex-direction: column;
          gap: 10px;
          margin-top: 24px;
          width: 100%;
        }

        .quick-btn {
          background: white;
          border: 1px solid #e2e8f0;
          padding: 10px;
          border-radius: 10px;
          font-size: 12px;
          color: #3b82f6;
          cursor: pointer;
          transition: all 0.2s;
        }

        .quick-btn:hover { background: #f0f9ff; border-color: #3b82f6; }

        .messages-list { display: flex; flex-direction: column; gap: 16px; }

        .message-wrapper { display: flex; width: 100%; }
        .message-wrapper.user { justify-content: flex-end; }
        .message-wrapper.assistant { justify-content: flex-start; }

        .message-bubble {
          max-width: 85%;
          padding: 12px 16px;
          font-size: 13px;
          line-height: 1.6;
          border-radius: 18px;
          overflow-wrap: break-word;
          word-break: break-word;
          overflow: hidden;
        }
        .message-bubble.assistant :global(.md-h3) {
          font-size: 16px;
          font-weight: 800;
          color: #0f172a;
          margin: 18px 0 10px 0;
          padding-bottom: 6px;
          border-bottom: 2px solid #e2e8f0;
          letter-spacing: -0.02em;
        }
        .message-bubble.assistant :global(.md-h3:first-child) {
          margin-top: 0;
        }
        .message-bubble.assistant :global(.md-h4) {
          font-size: 14px;
          font-weight: 700;
          color: #1e293b;
          margin: 14px 0 6px 0;
        }
        .message-bubble.assistant :global(.md-strong) {
          color: #2563eb;
          font-weight: 700;
        }
        .message-bubble.assistant :global(.md-p) {
          margin: 6px 0;
          color: #334155;
          font-size: 13px;
          line-height: 1.65;
        }
        .message-bubble.assistant :global(.md-ul),
        .message-bubble.assistant :global(.md-ol) {
          margin: 6px 0;
          padding-left: 20px;
        }
        .message-bubble.assistant :global(.md-li) {
          margin: 4px 0;
          color: #334155;
          font-size: 13px;
          line-height: 1.6;
        }
        .message-bubble.assistant :global(.md-li > .md-p) {
          margin: 0;
          display: inline;
        }
        .message-bubble.assistant :global(.md-code) {
          background: #e8edf4;
          padding: 1px 6px;
          border-radius: 4px;
          font-size: 12px;
          font-family: 'SF Mono', 'Fira Code', monospace;
          color: #1e293b;
        }
        .message-bubble.assistant :global(.md-pre) {
          background: #0f172a;
          color: #e2e8f0;
          padding: 14px 16px;
          border-radius: 10px;
          font-size: 12px;
          font-family: 'SF Mono', 'Fira Code', monospace;
          overflow-x: auto;
          line-height: 1.5;
          margin: 10px 0;
        }
        .message-bubble.assistant :global(.md-pre .md-code) {
          background: transparent;
          padding: 0;
          color: inherit;
          font-size: inherit;
        }
        .message-bubble.assistant :global(img),
        .message-bubble.assistant :global(table),
        .message-bubble.assistant :global(blockquote) {
          max-width: 100%;
          overflow: hidden;
        }
        .message-bubble.assistant :global(table) {
          display: block;
          overflow-x: auto;
          white-space: nowrap;
        }

        .message-bubble.user {
          background: #3b82f6;
          color: white;
          border-bottom-right-radius: 4px;
        }

        .message-bubble.assistant {
          background: #f1f5f9;
          color: #1e293b;
          border-bottom-left-radius: 4px;
        }

        .loading .dot {
          display: inline-block;
          width: 4px;
          height: 4px;
          background: #94a3b8;
          border-radius: 50%;
          margin-right: 3px;
          animation: dot-pulse 1.4s infinite linear;
        }
        .loading .dot:nth-child(2) { animation-delay: 0.2s; }
        .loading .dot:nth-child(3) { animation-delay: 0.4s; }

        @keyframes dot-pulse {
          0%, 60%, 100% { opacity: 0.2; }
          30% { opacity: 1; }
        }

        .input-container {
          padding: 20px;
          background: white;
          border-top: 1px solid #f1f5f9;
        }

        .input-persona-row {
          display: flex;
          margin-bottom: 12px;
        }

        .persona-select-wrapper {
          position: relative;
          display: flex;
          align-items: center;
          background: #f8fafc;
          border: 1px solid #e2e8f0;
          border-radius: 20px;
          padding: 4px 12px 4px 8px;
          gap: 6px;
          transition: all 0.2s;
        }
        
        .persona-select-wrapper:hover {
          border-color: #cbd5e1;
          background: #f1f5f9;
        }

        .persona-icon {
          font-size: 14px;
        }

        .modern-persona-select {
          appearance: none;
          background: transparent;
          border: none;
          padding: 0 16px 0 0;
          font-size: 12px;
          font-weight: 600;
          color: #475569;
          cursor: pointer;
          outline: none;
        }
        
        .modern-persona-select:hover {
          color: #2563eb;
        }

        .dropdown-icon {
          position: absolute;
          right: 12px;
          top: 50%;
          transform: translateY(-50%);
          pointer-events: none;
          color: #94a3b8;
        }

        .input-wrapper {
          position: relative;
          background: #f8fafc;
          border: 1px solid #e2e8f0;
          border-radius: 12px;
          padding: 8px 45px 8px 12px;
        }

        textarea {
          width: 100%;
          background: transparent;
          border: none;
          resize: none;
          outline: none;
          font-family: inherit;
          font-size: 13px;
          color: #0f172a;
          max-height: 120px;
          padding: 4px 0;
        }

        .send-btn {
          position: absolute;
          right: 8px;
          bottom: 8px;
          background: #3b82f6;
          border: none;
          padding: 8px;
          border-radius: 8px;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: opacity 0.2s;
        }

        .send-btn:disabled { opacity: 0.5; cursor: not-allowed; }

        .input-footer {
          display: flex;
          justify-content: space-between;
          margin-top: 12px;
          font-size: 10px;
          color: #94a3b8;
          text-transform: uppercase;
          letter-spacing: 0.05em;
        }

        .new-chat-link {
          background: none;
          border: none;
          color: #3b82f6;
          font: inherit;
          font-weight: 700;
          cursor: pointer;
          padding: 0;
        }
      `}</style>
    </div>
  );
}
