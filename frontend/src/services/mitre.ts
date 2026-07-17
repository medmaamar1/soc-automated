// MITRE ATT&CK types and service

export interface MitreTactic {
  id: string;
  name: string;
  description: string;
  techniques: MitreTechnique[];
}

export interface MitreTechnique {
  id: string;
  tactic: string;
  name: string;
  description: string;
  severity: 'critical' | 'high' | 'medium' | 'low';
  count: number;
  tactics: string[];
}

export interface MitreStats {
  total_techniques: number;
  active_tactics: number;
  alerts_by_tactic: Record<string, number>;
  top_techniques: MitreTechnique[];
}

export interface MitreAlert {
  id: string;
  rule_id: number;
  description: string;
  technique_id: string;
  tactic: string;
  agent_id: string;
  timestamp: string;
  severity: number;
}
