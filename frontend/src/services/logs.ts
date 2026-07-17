// Log Explorer types and service

export interface LogEntry {
  id: string;
  timestamp: string;
  agent_id: string;
  agent_name: string;
  rule_id: number;
  rule_description: string;
  level: number;
  severity: 'critical' | 'high' | 'medium' | 'low' | 'info';
  source: string;
  location: string;
  message: string;
  full_log: string;
  tags?: string[];
}

export interface LogFilters {
  search?: string;
  agent_id?: string;
  rule_id?: number;
  level?: number;
  severity?: string;
  source?: string;
  start_time?: string;
  end_time?: string;
  tags?: string[];
  limit?: number;
  offset?: number;
}

export interface LogStats {
  total_count: number;
  by_severity: Record<string, number>;
  by_source: Record<string, number>;
  by_agent: Record<string, number>;
  time_distribution: { time: string; count: number }[];
}

export interface LogExportOptions {
  format: 'csv' | 'json' | 'txt';
  filters?: LogFilters;
  columns?: string[];
}
