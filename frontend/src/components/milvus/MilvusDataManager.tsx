'use client';

import React, { useEffect, useState } from 'react';

interface MilvusItem {
  id: string;
  content: string;
  tags?: string[];
  createdAt?: string;
}

export default function MilvusDataManager() {
  const [data, setData] = useState<MilvusItem[]>([]);
  const [search, setSearch] = useState('');
  const [newContent, setNewContent] = useState('');
  const [newTags, setNewTags] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function fetchData() {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch('/api/milvus');
      const result = await res.json();
      if (!res.ok) {
        throw new Error(result.error || `HTTP error! status: ${res.status}`);
      }
      if (result && Array.isArray(result.items)) {
        setData(result.items);
      } else if (Array.isArray(result)) {
        setData(result);
      } else {
        setData([]);
      }
    } catch (err: any) {
      setError(err.message || 'An error occurred while fetching data.');
      setData([]);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { fetchData(); }, []);

  async function addItem() {
    if (!newContent.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const res = await fetch('/api/milvus', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          content: newContent,
          tags: newTags.split(',').map(t => t.trim()).filter(Boolean),
        }),
      });
      if (!res.ok) {
        const result = await res.json().catch(() => ({}));
        throw new Error(result.error || `HTTP error! status: ${res.status}`);
      }
      setNewContent('');
      setNewTags('');
      await fetchData();
    } catch (err: any) {
      setError(err.message || 'An error occurred while adding entry.');
      setLoading(false);
    }
  }

  async function deleteItem(id: string) {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch('/api/milvus', {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id }),
      });
      if (!res.ok) {
        const result = await res.json().catch(() => ({}));
        throw new Error(result.error || `HTTP error! status: ${res.status}`);
      }
      await fetchData();
    } catch (err: any) {
      setError(err.message || 'An error occurred while deleting entry.');
      setLoading(false);
    }
  }

  const filtered = Array.isArray(data) ? data.filter(item =>
    item.content.toLowerCase().includes(search.toLowerCase()) ||
    (item.tags && item.tags.some(tag => tag.toLowerCase().includes(search.toLowerCase())))
  ) : [];

  return (
    <div className="milvus-manager">
      <div className="search-row">
        <div className="search-wrap">
          <svg className="search-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#94a3b8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
          <input type="text" placeholder="Search content or tags..." value={search} onChange={e => setSearch(e.target.value)} />
        </div>
        <button className="refresh-btn" onClick={fetchData} disabled={loading}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>
        </button>
      </div>

      {error && (
        <div className="error-banner">
          <svg className="error-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#ef4444" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10" /><line x1="12" y1="8" x2="12" y2="12" /><line x1="12" y1="16" x2="12.01" y2="16" /></svg>
          <span>{error}</span>
        </div>
      )}

      <div className="add-card">
        <h4>Add New Entry</h4>
        <div className="add-fields">
          <input type="text" placeholder="Content..." value={newContent} onChange={e => setNewContent(e.target.value)} onKeyDown={e => e.key === 'Enter' && addItem()} />
          <input type="text" placeholder="Tags (comma separated)" value={newTags} onChange={e => setNewTags(e.target.value)} />
          <button onClick={addItem} disabled={loading || !newContent.trim()} className="add-btn">
            {loading ? '...' : '+ Add'}
          </button>
        </div>
      </div>

      <div className="items-grid">
        {loading && data.length === 0 ? (
          <div className="empty-state"><p>Loading data...</p></div>
        ) : filtered.length === 0 ? (
          <div className="empty-state"><p>No entries yet. Add your first entry above.</p></div>
        ) : (
          filtered.map(item => (
            <div key={item.id} className="item-card">
              <button className="del-btn" onClick={() => deleteItem(item.id)} title="Delete">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#ef4444" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2"/></svg>
              </button>
              <p className="item-content">{item.content}</p>
              {item.tags && item.tags.length > 0 && (
                <div className="item-tags">
                  {item.tags.map(tag => <span key={tag} className="tag">{tag}</span>)}
                </div>
              )}
              <span className="item-date">{item.createdAt}</span>
            </div>
          ))
        )}
      </div>

      <style jsx>{`
        .milvus-manager { display: flex; flex-direction: column; gap: 24px; }
        .error-banner { display: flex; align-items: center; gap: 10px; background: #fef2f2; border: 1.5px solid #fee2e2; color: #b91c1c; padding: 12px 16px; border-radius: 10px; font-size: 14px; font-weight: 500; }
        .error-icon { flex-shrink: 0; }
        .search-row { display: flex; gap: 12px; align-items: center; }
        .search-wrap { position: relative; flex: 1; }
        .search-icon { position: absolute; left: 14px; top: 50%; transform: translateY(-50%); pointer-events: none; }
        .search-wrap input { width: 100%; padding: 12px 16px 12px 42px; border-radius: 10px; border: 1.5px solid #e5e7eb; font-size: 15px; background: #fff; outline: none; transition: border 0.2s; box-sizing: border-box; }
        .search-wrap input:focus { border-color: #3b82f6; }
        .refresh-btn { padding: 12px 14px; border-radius: 10px; border: 1.5px solid #e5e7eb; background: #fff; cursor: pointer; display: flex; align-items: center; color: #64748b; transition: all 0.2s; }
        .refresh-btn:hover { background: #f1f5f9; color: #3b82f6; border-color: #3b82f6; }
        .add-card { background: #f8fafc; border: 1.5px solid #e5e7eb; border-radius: 12px; padding: 24px; }
        .add-card h4 { margin: 0 0 16px; font-size: 13px; color: #475569; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; }
        .add-fields { display: flex; gap: 12px; }
        .add-fields input { flex: 1; padding: 12px 16px; border-radius: 8px; border: 1.5px solid #e5e7eb; font-size: 15px; background: #fff; outline: none; transition: border 0.2s; }
        .add-fields input:focus { border-color: #3b82f6; }
        .add-btn { padding: 12px 28px; border-radius: 8px; background: #3b82f6; color: #fff; border: none; cursor: pointer; font-weight: 700; font-size: 15px; transition: background 0.2s; white-space: nowrap; }
        .add-btn:hover:not(:disabled) { background: #2563eb; }
        .add-btn:disabled { opacity: 0.5; cursor: not-allowed; }
        .items-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; }
        .item-card { background: #fff; border: 1.5px solid #e5e7eb; border-radius: 14px; padding: 22px; position: relative; display: flex; flex-direction: column; gap: 12px; transition: box-shadow 0.2s, transform 0.2s; }
        .item-card:hover { box-shadow: 0 8px 24px rgba(59,130,246,0.09); transform: translateY(-2px); }
        .del-btn { position: absolute; top: 14px; right: 14px; background: none; border: none; cursor: pointer; width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; border-radius: 8px; transition: background 0.2s; }
        .del-btn:hover { background: #fee2e2; }
        .item-content { margin: 0; color: #1e293b; font-size: 15px; font-weight: 500; line-height: 1.6; padding-right: 24px; }
        .item-tags { display: flex; flex-wrap: wrap; gap: 7px; }
        .tag { background: #eff6ff; color: #2563eb; border-radius: 6px; padding: 4px 11px; font-size: 12px; font-weight: 600; }
        .item-date { font-size: 11px; color: #94a3b8; margin-top: auto; }
        .empty-state { grid-column: 1 / -1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px; padding: 64px; color: #94a3b8; font-size: 16px; }
      `}</style>
    </div>
  );
}
