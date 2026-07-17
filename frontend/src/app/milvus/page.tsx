'use client';

import React from 'react';
import MilvusDataManager from '../../components/milvus/MilvusDataManager';

export default function MilvusPage() {
  return (
    <div className="milvus-page">
      <div className="page-header">
        <h1>Milvus Data</h1>
        <p className="subtitle">Search, add, and manage data pushed to Milvus</p>
      </div>
      <MilvusDataManager />
      <style jsx>{`
        .milvus-page {
          display: flex;
          flex-direction: column;
          gap: 24px;
        }
        .page-header {
          display: flex;
          flex-direction: column;
          gap: 4px;
        }
        h1 {
          font-size: 24px;
          font-weight: 700;
          color: #1e293b;
          margin: 0;
        }
        .subtitle {
          color: #64748b;
          font-size: 14px;
          margin: 0;
        }
      `}</style>
    </div>
  );
}
