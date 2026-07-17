"use client";

import React from "react";
import ReportWidget from "../../components/reports/ReportWidget";

export default function ReportsPage() {
  return (
    <div className="reports-page">
      <h1>Reports</h1>
      <ReportWidget />
      <style jsx>{`
        .reports-page {
          display: flex;
          flex-direction: column;
          gap: 32px;
          padding: 32px 0;
        }
        h1 {
          font-size: 2rem;
          font-weight: 700;
          color: #1e293b;
        }
      `}</style>
    </div>
  );
}
