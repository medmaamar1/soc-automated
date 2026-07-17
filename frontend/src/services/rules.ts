// Rules and Decoder types and service

export interface Rule {
  id: number;
  level: number;
  description: string;
  groups: string[];
  frequency: number;
  ignore: number;
  if_group: string;
  if_level: number;
  if_matched_group: string;
  if_matched_sid: number;
  ruleset: string;
  status: 'enabled' | 'disabled';
}

export interface RuleTestResult {
  rule_id: number;
  matched: boolean;
  rule_description: string;
  level: number;
  groups: string[];
  processing_time_ms: number;
}

export interface RuleTesterPayload {
  log_sample: string;
  ruleset?: 'ossec' | 'auditd' | 'firewalld' | 'syslog';
  custom_rules?: string;
}

export interface Decoder {
  id: number;
  name: string;
  parent: number;
  order: number;
  prematch?: string;
  program_name?: string;
}

export interface RulesetInfo {
  total_rules: number;
  enabled_rules: number;
  disabled_rules: number;
  total_decoders: number;
  custom_rules: number;
}
