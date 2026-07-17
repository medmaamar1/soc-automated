# SOC Automated — Feature Documentation

## Backend Features

### 1. Wazuh Integration (26 routes in `routers/wazuh.py`)
- Alert retrieval, agent CRUD, manager status/info/logs, cluster health
- File Integrity Monitoring (FIM): GET `/api/wazuh/fim/policies`, POST `/api/wazuh/fim/baseline`
- Syscheck: `GET /api/wazuh/syscheck/{agent_id}`
- Rootcheck: `GET /api/wazuh/rootcheck/{agent_id}`, run scan via agent tool
- Vulnerability: `GET /api/wazuh/vulnerability/{agent_id}`
- SCA: `GET /api/wazuh/sca/{agent_id}`, `GET /api/wazuh/sca/summary`
- Syscollector: hardware, OS, packages, processes, config
- Active response: `POST /api/wazuh/active-response`
- Real-time SSE stream: `GET /api/alerts/stream`

### 2. AI SOC Agent (Groq + LangGraph)
- Chat endpoint: `POST /api/brain/chat`
- 24 tools in `ai_agent.py`:
  - **Read (17):** `get_recent_alerts`, `get_soc_stats`, `get_manager_status`, `get_manager_info`, `get_manager_logs`, `get_agent_list`, `get_agent_details`, `get_agent_inventory`, `get_agent_config`, `get_syscheck_results`, `get_rootcheck_results`, `get_vulnerability_data`, `get_sca_results`, `get_sca_summary`, `get_mitre_info`, `get_cluster_health`, `investigate_agent`
  - **Write (7, require user confirmation):** `trigger_active_response`, `restart_wazuh_manager`, `create_wazuh_agent`, `delete_wazuh_agent`, `assign_agent_to_group`, `request_fim_baseline`, `run_rootcheck_scan`
- `execute=False` gate: tools return a confirmation dict; agent asks user, only proceeds on `execute=True`

### 3. Dashboard & Stats (3 routes in `routers/dashboard.py`)
- `GET /api/wazuh/stats` — KPI aggregation with `time_range` param
- `GET /api/wazuh/stats/trends` — Historical trends (1h, 24h, 7d, 30d, 90d)
- `GET /api/wazuh/stats/mttr` — Mean time to respond

### 4. MITRE ATT&CK (4 routes in `routers/mitre.py`)
- `GET /api/wazuh/mitre/stats` — total alerts, techniques, tactics
- `GET /api/wazuh/mitre/tactics` — list all tactics
- `GET /api/wazuh/mitre/alerts` — alerts by tactic filter
- `GET /api/wazuh/security/mitre` — Wazuh security MITRE info

### 5. Incident Management (6 routes in `routers/incidents.py`)
- `GET /api/incidents`, `POST /api/incidents`, `GET /api/incidents/{id}`, `PATCH /api/incidents/{id}`, `DELETE /api/incidents/{id}`
- `POST /api/incidents/{id}/feedback` — analyst feedback (thumbs up/down, comment)

### 6. Log Explorer (2 routes in `routers/logs.py`)
- `GET /api/wazuh/logs` — search, filter, paginate
- `GET /api/wazuh/logs/stats` — stats by source, severity, agent, time distribution

### 7. Rule Tester (5 routes in `routers/rules.py`)
- `GET /api/wazuh/rules` — list rules with group filter
- `POST /api/wazuh/rules/test` — test log sample against rules
- `POST /api/wazuh/rules/{id}/toggle` — enable/disable rule
- `POST /api/wazuh/rules` — create custom rule
- `GET /api/wazuh/rules/info` — rule statistics

### 8. User Management (10 routes in `routers/users.py`)
- `GET/POST /api/users`, `PUT/DELETE /api/users/{id}`
- `GET /api/users/stats` — by role and status
- Wazuh user mirror: `GET/POST /api/wazuh/users`, `PUT/DELETE /api/wazuh/users/{id}`, `GET /api/wazuh/users/stats`

### 9. System (5 routes in `routers/system.py`)
- `GET /api/health` — service + ML model health
- `GET/POST /api/audit/logs` — audit trail
- `POST /api/predict` — ML prediction (Random Forest)
- `POST /api/brain/chat` — AI agent chat

## Frontend Features

- `/` — Dashboard with KPIs, alert charts, severity, MTTR, agent health
- `/alerts` — Real-time alerts with SSE streaming, filters, pagination
- `/incidents` — Analyst queue with feedback controls
- `/agents` — Agent list, inventory drawer, FIM/rootcheck/vuln/SCA tabs
- `/mitre` — MITRE ATT&CK dashboard with tactic/technique viz
- `/logs` — Log Explorer with search, filter, export
- `/rules` — Rule Tester
- `/users` — User Management CRUD with role assignment
- `/trends` — Historical trends charts with time range selector
- AI Assistant sidebar — 6 personas, model settings, Groq agent conversation

## Testing

See `docs/TEST_PLAN.md` and `backend/tests/README.md` for full test coverage.
