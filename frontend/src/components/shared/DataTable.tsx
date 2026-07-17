'use client';

import React, { useState } from 'react';

export interface Column<T> {
  key: keyof T | string;
  header: string;
  width?: string;
  sortable?: boolean;
  render?: (item: T, index: number) => React.ReactNode;
  style?: React.CSSProperties;
}

interface DataTableProps<T> {
  data: T[];
  columns: Column<T>[];
  keyField: keyof T;
  loading?: boolean;
  emptyMessage?: string;
  onRowClick?: (item: T) => void;
  pageSize?: number;
  selectable?: boolean;
  selectedIds?: string[];
  onSelectionChange?: (ids: string[]) => void;
}

export function DataTable<T extends object>({
  data,
  columns,
  keyField,
  loading = false,
  emptyMessage = 'No data available',
  onRowClick,
  pageSize = 20,
  selectable = false,
  selectedIds = [],
  onSelectionChange,
}: DataTableProps<T>) {
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [sortDir, setSortDir] = useState<'asc' | 'desc'>('desc');
  const [currentPage, setCurrentPage] = useState(1);

  const handleSort = (key: string) => {
    if (sortKey === key) {
      setSortDir(sortDir === 'asc' ? 'desc' : 'asc');
    } else {
      setSortKey(key);
      setSortDir('desc');
    }
  };

  const sortedData = [...data].sort((a, b) => {
    if (!sortKey) return 0;
    const aVal = (a as Record<string, unknown>)[sortKey];
    const bVal = (b as Record<string, unknown>)[sortKey];
    if (aVal === bVal) return 0;
    if (aVal === null || aVal === undefined) return 1;
    if (bVal === null || bVal === undefined) return -1;
    const comparison = aVal < bVal ? -1 : 1;
    return sortDir === 'asc' ? comparison : -comparison;
  });

  const totalPages = Math.ceil(sortedData.length / pageSize);
  const paginatedData = sortedData.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize
  );

  const toggleSelectAll = () => {
    if (!onSelectionChange) return;
    if (selectedIds.length === data.length) {
      onSelectionChange([]);
    } else {
      onSelectionChange(data.map(item => String(item[keyField])));
    }
  };

  const toggleSelect = (id: string) => {
    if (!onSelectionChange) return;
    if (selectedIds.includes(id)) {
      onSelectionChange(selectedIds.filter(i => i !== id));
    } else {
      onSelectionChange([...selectedIds, id]);
    }
  };

  if (loading) {
    return (
      <div style={styles.container}>
        <table style={styles.table}>
          <thead>
            <tr>
              {columns.map(col => (
                <th key={String(col.key)} style={{ ...styles.th, width: col.width }}>
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
        </table>
        <div style={styles.loading}>
          <div style={styles.spinner}></div>
          <span>Loading...</span>
        </div>
      </div>
    );
  }

  if (data.length === 0) {
    return (
      <div style={styles.container}>
        <table style={styles.table}>
          <thead>
            <tr>
              {columns.map(col => (
                <th key={String(col.key)} style={{ ...styles.th, width: col.width }}>
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
        </table>
        <div style={styles.empty}>{emptyMessage}</div>
      </div>
    );
  }

  return (
    <div style={styles.wrapper}>
      <div style={styles.tableWrapper}>
        <table style={styles.table}>
          <thead>
            <tr>
              {selectable && (
                <th style={{ ...styles.th, width: '40px' }}>
                  <input
                    type="checkbox"
                    checked={selectedIds.length === data.length}
                    onChange={toggleSelectAll}
                    style={styles.checkbox}
                  />
                </th>
              )}
              {columns.map(col => (
                <th
                  key={String(col.key)}
                  style={{ ...styles.th, width: col.width, ...col.style }}
                  onClick={() => col.sortable && handleSort(String(col.key))}
                >
                  <div style={styles.thContent}>
                    {col.header}
                    {col.sortable && (
                      <span style={styles.sortIcon}>
                        {sortKey === col.key ? (sortDir === 'asc' ? '↑' : '↓') : '↕'}
                      </span>
                    )}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {paginatedData.map((item, index) => {
              const key = String(item[keyField]);
              const isSelected = selectedIds.includes(key);
              return (
                <tr
                  key={key}
                  style={{
                    ...styles.tr,
                    ...(isSelected ? styles.trSelected : {}),
                    ...(onRowClick ? styles.trClickable : {}),
                  }}
                  onClick={() => onRowClick?.(item)}
                >
                  {selectable && (
                    <td style={styles.td} onClick={e => e.stopPropagation()}>
                      <input
                        type="checkbox"
                        checked={isSelected}
                        onChange={() => toggleSelect(key)}
                        style={styles.checkbox}
                      />
                    </td>
                  )}
                  {columns.map(col => (
                    <td key={String(col.key)} style={{ ...styles.td, ...col.style }}>
                      {col.render
                        ? col.render(item, index)
                        : String(item[col.key as keyof T] ?? '-')}
                    </td>
                  ))}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {totalPages > 1 && (
        <div style={styles.pagination}>
          <span style={styles.pageInfo}>
            Showing {(currentPage - 1) * pageSize + 1} - {Math.min(currentPage * pageSize, data.length)} of {data.length}
          </span>
          <div style={styles.pageButtons}>
            <button
              style={styles.pageBtn}
              onClick={() => setCurrentPage(1)}
              disabled={currentPage === 1}
            >
              ««
            </button>
            <button
              style={styles.pageBtn}
              onClick={() => setCurrentPage(p => p - 1)}
              disabled={currentPage === 1}
            >
              «
            </button>
            <span style={styles.pageCurrent}>{currentPage} / {totalPages}</span>
            <button
              style={styles.pageBtn}
              onClick={() => setCurrentPage(p => p + 1)}
              disabled={currentPage === totalPages}
            >
              »
            </button>
            <button
              style={styles.pageBtn}
              onClick={() => setCurrentPage(totalPages)}
              disabled={currentPage === totalPages}
            >
              »»
            </button>
          </div>
        </div>
      )}

      <style>{`
        @keyframes spin { to { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  wrapper: {
    display: 'flex',
    flexDirection: 'column',
    height: '100%',
  },
  container: {
    background: 'white',
    borderRadius: '12px',
    border: '1px solid #e5e7eb',
    overflow: 'hidden',
  },
  tableWrapper: {
    overflowX: 'auto',
    maxHeight: 'calc(100vh - 300px)',
    overflowY: 'auto',
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse',
  },
  th: {
    padding: '12px 16px',
    textAlign: 'left',
    fontSize: '11px',
    fontWeight: 600,
    textTransform: 'uppercase',
    color: '#64748b',
    background: '#f8fafc',
    borderBottom: '1px solid #e5e7eb',
    position: 'sticky',
    top: 0,
    zIndex: 1,
    cursor: 'default',
    whiteSpace: 'nowrap',
  },
  thContent: {
    display: 'flex',
    alignItems: 'center',
    gap: '4px',
  },
  sortIcon: {
    fontSize: '10px',
    opacity: 0.5,
  },
  tr: {
    borderBottom: '1px solid #f1f5f9',
    transition: 'background 0.15s',
  },
  trSelected: {
    background: 'rgba(37, 99, 235, 0.05)',
  },
  trClickable: {
    cursor: 'pointer',
  },
  td: {
    padding: '12px 16px',
    fontSize: '13px',
    color: '#334155',
    verticalAlign: 'middle',
  },
  checkbox: {
    cursor: 'pointer',
    width: '16px',
    height: '16px',
  },
  loading: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    padding: '48px',
    color: '#64748b',
    gap: '12px',
  },
  spinner: {
    width: '32px',
    height: '32px',
    border: '3px solid #e5e7eb',
    borderTopColor: '#2563eb',
    borderRadius: '50%',
    animation: 'spin 1s linear infinite',
  },
  empty: {
    textAlign: 'center',
    padding: '48px',
    color: '#64748b',
    fontSize: '14px',
  },
  pagination: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '12px 16px',
    borderTop: '1px solid #e5e7eb',
    background: '#f8fafc',
  },
  pageInfo: {
    fontSize: '12px',
    color: '#64748b',
  },
  pageButtons: {
    display: 'flex',
    alignItems: 'center',
    gap: '4px',
  },
  pageBtn: {
    padding: '6px 10px',
    border: '1px solid #e5e7eb',
    background: 'white',
    borderRadius: '6px',
    fontSize: '12px',
    cursor: 'pointer',
    transition: 'all 0.15s',
  },
  pageCurrent: {
    padding: '6px 12px',
    fontSize: '12px',
    fontWeight: 600,
    color: '#0f172a',
  },
};
