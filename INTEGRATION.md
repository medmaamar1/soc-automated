# SOC Automated — Advanced SOC Platform

Integrates Wazuh SIEM, Groq-powered AI agent, ML anomaly detection, and a full Next.js dashboard into a production-grade SOC platform.

## Modules

### 1. Wazuh SIEM Integration
- Full Wazuh Manager API client with 26 endpoints in `routers/wazuh.py`
- Agent CRUD, syscheck, rootcheck, vulnerability, SCA, syscollector, active response
- Manager health, cluster health, logs
- Real-time alert SSE streaming (`/api/alerts/stream`)

### 2. AI SOC Agent (Groq + LangGraph)
- 24 tools: 17 read tools (free) + 7 write tools (require `execute=True` confirmation)
- Read (17): alerts, stats, manager status/info/logs, agent details/inventory/config, FIM, rootkits, vulns, SCA, MITRE, cluster health, full investigation
- Write (7, ask-first): active response, restart manager, create/delete agent, assign group, FIM baseline, rootcheck scan
- Chat: `POST /api/brain/chat` with `{message, systemPrompt?, threadId?}`
- Model: `openai/gpt-oss-120b` via Groq API

### 3. ML Anomaly Detection
- Random Forest classifier for alert severity prediction
- `POST /api/predict` with feature array

### 4. MITRE ATT&CK
- `/api/wazuh/mitre/stats`, `/api/wazuh/mitre/tactics`, `/api/wazuh/mitre/alerts`
- Frontend visualization on `/mitre` page

### 5. Incident Management
- CRUD + feedback (upvote/downvote/comment) via `/api/incidents`
- Analyst queue on `/incidents` page

### 6. Configuration Assessment (SCA) & FIM
- Syscheck/FIM file change monitoring
- SCA CIS benchmark compliance checks
- Rootkit detection, vulnerability (CVE) scanning

### 7. Log Explorer
- `/api/wazuh/logs` with search, filters, pagination
- `/api/wazuh/logs/stats` by source, severity, agent, time

### 8. User Management (RBAC)
- `/api/users` CRUD with roles: admin, analyst, readonly, guest
- Wazuh user sync via `/api/wazuh/users`

## Tech Stack
- **Frontend:** Next.js 14 (App Router), React, Styled JSX
- **Backend:** FastAPI, LangGraph, Groq API, scikit-learn
- **Storage:** Milvus (vector DB), Neo4j (graph DB), MinIO (S3-compatible)
- **SIEM:** Wazuh Manager 4.7.3 + Wazuh Indexer (OpenSearch)
- **Orchestration:** Docker Compose (11 services)

## Testing

```powershell
# Full backend test suite
cd backend
python -m pytest tests/ -v

# Specific modules
python -m pytest tests/test_mitre_endpoints.py -v
python -m pytest tests/test_logs_endpoints.py -v
python -m pytest tests/test_rules_endpoints.py -v
python -m pytest tests/test_users_endpoints.py -v
python -m pytest tests/test_stats_endpoints.py -v
```
