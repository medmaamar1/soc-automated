'use client';

import React, { useState } from 'react';

export interface FilterOption {
  value: string;
  label: string;
}

export interface FilterConfig {
  key: string;
  type: 'text' | 'select' | 'date' | 'daterange' | 'multiselect' | 'number';
  label: string;
  placeholder?: string;
  options?: FilterOption[];
  defaultValue?: string | string[] | number;
}

interface FilterBarProps {
  filters: FilterConfig[];
  onFilter: (values: Record<string, unknown>) => void;
  onReset?: () => void;
  showSearch?: boolean;
  searchPlaceholder?: string;
  actions?: React.ReactNode;
}

export function FilterBar({
  filters,
  onFilter,
  onReset,
  showSearch = true,
  searchPlaceholder = 'Search...',
  actions,
}: FilterBarProps) {
  const [values, setValues] = useState<Record<string, unknown>>(() => {
    const initial: Record<string, unknown> = {};
    filters.forEach(f => {
      initial[f.key] = f.defaultValue || (f.type === 'multiselect' ? [] : '');
    });
    return initial;
  });
  const [searchValue, setSearchValue] = useState('');

  const handleChange = (key: string, value: unknown) => {
    setValues(prev => ({ ...prev, [key]: value }));
  };

  const handleApply = () => {
    const filteredValues = { ...values };
    if (showSearch && searchValue) {
      filteredValues.search = searchValue;
    }
    onFilter(filteredValues);
  };

  const handleReset = () => {
    const initial: Record<string, unknown> = {};
    filters.forEach(f => {
      initial[f.key] = f.defaultValue || (f.type === 'multiselect' ? [] : '');
    });
    setValues(initial);
    setSearchValue('');
    onReset?.();
  };

  const renderFilter = (filter: FilterConfig) => {
    const value = values[filter.key];

    switch (filter.type) {
      case 'select':
        return (
          <select
            key={filter.key}
            style={styles.select}
            value={String(value || '')}
            onChange={e => handleChange(filter.key, e.target.value)}
          >
            <option value="">{filter.placeholder || `Select ${filter.label}`}</option>
            {filter.options?.map(opt => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        );

      case 'multiselect':
        return (
          <select
            key={filter.key}
            style={styles.select}
            multiple
            value={(value as string[]) || []}
            onChange={e => {
              const selected = Array.from(e.target.selectedOptions).map(o => o.value);
              handleChange(filter.key, selected);
            }}
          >
            {filter.options?.map(opt => (
              <option key={opt.value} value={opt.value}>
                {opt.label}
              </option>
            ))}
          </select>
        );

      case 'date':
        return (
          <input
            key={filter.key}
            type="date"
            style={styles.input}
            value={String(value || '')}
            onChange={e => handleChange(filter.key, e.target.value)}
          />
        );

      case 'daterange':
        return (
          <div key={filter.key} style={styles.dateRange}>
            <input
              type="date"
              style={styles.input}
              value={String((value as string[])?.[0] || '')}
              onChange={e => handleChange(filter.key, [e.target.value, (value as string[])?.[1] || ''])}
            />
            <span style={styles.dateSeparator}>to</span>
            <input
              type="date"
              style={styles.input}
              value={String((value as string[])?.[1] || '')}
              onChange={e => handleChange(filter.key, [(value as string[])?.[0] || '', e.target.value])}
            />
          </div>
        );

      case 'number':
        return (
          <input
            key={filter.key}
            type="number"
            style={styles.input}
            placeholder={filter.placeholder}
            value={String(value || '')}
            onChange={e => handleChange(filter.key, e.target.value ? parseInt(e.target.value) : '')}
          />
        );

      default:
        return (
          <input
            key={filter.key}
            type="text"
            style={styles.input}
            placeholder={filter.placeholder || filter.label}
            value={String(value || '')}
            onChange={e => handleChange(filter.key, e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleApply()}
          />
        );
    }
  };

  return (
    <div style={styles.container}>
      <div style={styles.filters}>
        {showSearch && (
          <div style={styles.searchWrapper}>
            <svg style={styles.searchIcon} width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <circle cx="11" cy="11" r="8"></circle>
              <path d="M21 21l-4.35-4.35"></path>
            </svg>
            <input
              type="text"
              style={styles.searchInput}
              placeholder={searchPlaceholder}
              value={searchValue}
              onChange={e => setSearchValue(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && handleApply()}
            />
          </div>
        )}

        {filters.map(filter => (
          <div key={filter.key} style={styles.filterGroup}>
            <label style={styles.label}>{filter.label}</label>
            {renderFilter(filter)}
          </div>
        ))}

        <div style={styles.actions}>
          <button style={styles.applyBtn} onClick={handleApply}>
            Apply
          </button>
          <button style={styles.resetBtn} onClick={handleReset}>
            Reset
          </button>
        </div>
      </div>

      {actions && <div style={styles.extraActions}>{actions}</div>}
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    display: 'flex',
    flexDirection: 'column',
    gap: '16px',
    padding: '20px 24px',
    background: '#ffffff',
    borderRadius: '16px',
    border: '1px solid rgba(0,0,0,0.03)',
    boxShadow: '0 4px 20px rgba(0,0,0,0.02)',
    marginBottom: '24px',
  },
  filters: {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '16px',
    alignItems: 'flex-end',
  },
  searchWrapper: {
    position: 'relative',
    minWidth: '280px',
    flexGrow: 1,
  },
  searchIcon: {
    position: 'absolute',
    left: '14px',
    top: '50%',
    transform: 'translateY(-50%)',
    color: '#94a3b8',
  },
  searchInput: {
    width: '100%',
    padding: '12px 16px 12px 40px',
    border: '1px solid #e2e8f0',
    borderRadius: '10px',
    fontSize: '14px',
    fontWeight: 500,
    background: '#f8fafc',
    color: '#0f172a',
    outline: 'none',
    boxSizing: 'border-box',
    transition: 'all 0.2s',
  },
  filterGroup: {
    display: 'flex',
    flexDirection: 'column',
    gap: '6px',
    minWidth: '150px',
  },
  label: {
    fontSize: '12px',
    fontWeight: 700,
    color: '#64748b',
    textTransform: 'uppercase',
    letterSpacing: '0.05em',
  },
  input: {
    padding: '10px 14px',
    border: '1px solid #e2e8f0',
    borderRadius: '10px',
    fontSize: '13px',
    fontWeight: 500,
    background: '#f8fafc',
    color: '#0f172a',
    outline: 'none',
    minWidth: '140px',
    transition: 'all 0.2s',
  },
  select: {
    padding: '10px 14px',
    border: '1px solid #e2e8f0',
    borderRadius: '10px',
    fontSize: '13px',
    fontWeight: 500,
    background: '#f8fafc',
    color: '#0f172a',
    outline: 'none',
    minWidth: '160px',
    cursor: 'pointer',
    transition: 'all 0.2s',
  },
  dateRange: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  },
  dateSeparator: {
    fontSize: '13px',
    fontWeight: 500,
    color: '#94a3b8',
  },
  actions: {
    display: 'flex',
    gap: '10px',
    marginLeft: 'auto',
  },
  applyBtn: {
    padding: '10px 20px',
    background: '#2563eb',
    color: 'white',
    border: 'none',
    borderRadius: '10px',
    fontSize: '13px',
    fontWeight: 600,
    cursor: 'pointer',
    boxShadow: '0 2px 4px rgba(37, 99, 235, 0.2)',
    transition: 'all 0.2s',
  },
  resetBtn: {
    padding: '10px 20px',
    background: '#ffffff',
    color: '#64748b',
    border: '1px solid #e2e8f0',
    borderRadius: '10px',
    fontSize: '13px',
    fontWeight: 600,
    cursor: 'pointer',
    transition: 'all 0.2s',
  },
  extraActions: {
    display: 'flex',
    gap: '10px',
    justifyContent: 'flex-end',
    paddingTop: '16px',
    borderTop: '1px solid #f1f5f9',
  },
};
