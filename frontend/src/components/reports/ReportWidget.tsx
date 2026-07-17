import React, { useEffect, useState } from "react";

interface ReportFile {
  name: string;
  path: string;
  modified: string;
}

export default function ReportWidget() {
  const [reports, setReports] = useState<ReportFile[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchReports() {
      setLoading(true);
      const res = await fetch("/api/reports");
      const data = await res.json();
      setReports(data);
      setLoading(false);
    }
    fetchReports();
  }, []);

  return (
    <div className="report-widget">
      <h2>Available Reports</h2>
      {loading ? (
        <div className="loading">Loading reports...</div>
      ) : reports.length === 0 ? (
        <div className="empty">No reports found.</div>
      ) : (
        <ul className="report-list">
          {reports.map((r) => (
            <li key={r.path}>
              <a href={"/reports/" + encodeURIComponent(r.name)} target="_blank" rel="noopener noreferrer">
                <span className="report-name">{r.name}</span>
                <span className="report-date">{r.modified}</span>
              </a>
            </li>
          ))}
        </ul>
      )}
      <style jsx>{`
        .report-widget { background: #fff; border-radius: 12px; box-shadow: 0 2px 12px #0001; padding: 28px; }
        h2 { font-size: 1.2rem; color: #334155; margin-bottom: 18px; }
        .loading, .empty { color: #64748b; font-size: 15px; padding: 18px 0; }
        .report-list { list-style: none; padding: 0; margin: 0; }
        .report-list li { margin-bottom: 14px; }
        .report-list a { display: flex; justify-content: space-between; align-items: center; text-decoration: none; color: #2563eb; background: #f1f5f9; border-radius: 8px; padding: 12px 18px; transition: background 0.2s; }
        .report-list a:hover { background: #dbeafe; }
        .report-name { font-weight: 600; }
        .report-date { font-size: 13px; color: #64748b; }
      `}</style>
    </div>
  );
}
