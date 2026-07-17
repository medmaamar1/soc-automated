// Statistics and Trends types and service

export interface TimeRange {
  start: string;
  end: string;
  label: string;
}

export interface TrendDataPoint {
  timestamp: string;
  value: number;
  label?: string;
}

export interface AlertTrend {
  time_range: string;
  data: TrendDataPoint[];
  total: number;
  change_percent: number;
  trend: 'up' | 'down' | 'stable';
}

export interface SeverityTrend {
  severity: string;
  color: string;
  data: TrendDataPoint[];
}

export interface AgentHealthTrend {
  agent_id: string;
  agent_name: string;
  data: TrendDataPoint[];
  uptime_percent: number;
}

export interface TopAlert {
  rule_id: number;
  description: string;
  count: number;
  last_occurrence: string;
  severity: number;
  change: number;
}

export interface DashboardTrend {
  alerts: AlertTrend;
  severities: SeverityTrend[];
  top_rules: TopAlert[];
  agent_health: AgentHealthTrend[];
  time_range: TimeRange;
}

export interface ComparisonPeriod {
  current: TrendDataPoint[];
  previous: TrendDataPoint[];
  change_percent: number;
}
