# SOC Automated

A production-grade Security Operations Center (SOC) platform integrating Wazuh SIEM, a Groq-powered AI agent with 24 tools, ML anomaly detection (99.93% accuracy), and a real-time Next.js dashboard.

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Frontend                         │
│          Next.js 14 — localhost:3000                │
├─────────────────────────────────────────────────────┤
│                     Backend                         │
│         FastAPI — 60+ routes — localhost:8000       │
│   ┌──────────┬──────────┬──────────┬────────────┐   │
│   │ Wazuh    │  AI      │  ML      │  Incident  │   │
│   │ Client   │  Groq    │  Random  │  Mgmt      │   │
│   │ (26 rts) │  Agent   │  Forest  │  (6 rts)   │   │
│   │          │  24 tools│  99.93%  │            │   │
│   ├──────────┼──────────┼──────────┼────────────┤   │
│   │ MITRE    │  Log     │  Rule    │  User      │   │
│   │ (4 rts)  │  Explorer│  Tester  │  Mgmt      │   │
│   │          │  (2 rts) │  (5 rts) │  (10 rts)  │   │
│   └──────────┴──────────┴──────────┴────────────┘   │
├─────────────────────────────────────────────────────┤
│            Infrastructure (Docker Compose)           │
│  Wazuh  │  Indexer  │  Milvus  │  Neo4j  │  MinIO  │
│  Manager│ (OpenSrch)│ (vectors)│ (graph) │ (S3)    │
└─────────────────────────────────────────────────────┘
```

---

## Quick Start

### 1. Prerequisites at a glance

See **[docs/PREREQUISITES.md](docs/PREREQUISITES.md)** for full details.

| Requirement | Minimum |
|-------------|---------|
| **RAM** | 16 GB |
| **Disk** | 20 GB free |
| **Docker** | Docker Desktop 4.x (Windows) or Docker Engine 24+ + Compose v2 (Linux) |
| **WSL 2** | Required on Windows (Ubuntu distro) |
| **Wazuh Manager** | 4.7.x — must be running and reachable |
| **Wazuh Indexer** | 4.7.x — must be running with the Manager |
| **Groq API Key** | Free at https://console.groq.com |
| **HuggingFace Token** | Free at https://huggingface.co/settings/tokens |

### 2. Configure environment

```powershell
copy .env.example .env
notepad .env
```

Minimum required variables:

| Variable | Description |
|----------|-------------|
| `WAZUH_HOST` | Your Wazuh manager URL (e.g. `https://192.168.1.121`) |
| `WAZUH_USER` | Wazuh API username (e.g. `wazuh-wui`) |
| `WAZUH_PASS` | Wazuh API password |
| `GROQ_API_KEY` | Groq API key for the AI agent |
| `HF_TOKEN` | HuggingFace token for model downloads |

All 20+ environment variables are documented in `.env.example`.

### 3. (Optional) Train anomaly detection model

The ML model is gitignored. To train it:

```powershell
cd anomaly_detection_model
pip install scikit-learn imbalanced-learn pandas numpy
python scripts/training/train_random_forest.py
```

Without it, the backend runs in heuristic-only mode. See **[docs/PREREQUISITES.md#8-anomaly-detection-model](docs/PREREQUISITES.md#8-anomaly-detection-model)**.

### 4. Start the full stack

```powershell
docker compose up -d
```

This launches 11 services (first pull ~8 GB):

| Service | Image | Purpose |
|---------|-------|---------|
| `wazuh` | wazuh/wazuh-manager:4.7.3 | SIEM manager |
| `wazuh-indexer` | wazuh/wazuh-indexer:4.7.3 | Alert storage (OpenSearch) |
| `milvus` | milvusdb/milvus:v2.3.9 | Vector database |
| `backend` | socautomated-backend | FastAPI, AI agent, ML inference |
| `frontend` | socautomated-frontend | Next.js dashboard |
| `webui` | ghcr.io/huggingface/text-generation-inference | LLM server (Qwen 7B) |
| `etcd` | quay.io/coreos/etcd:v3.5.12 | Milvus coordination |
| `minio` | minio/minio:latest | S3 storage for Milvus |
| `brain` | socautomated-brain | RAG brain (Streamlit) |
| `neo4j` | neo4j:5-community | Knowledge graph |
| `nvd-ingest` | — | NVD data ingestion (one-shot) |

### 5. Verify

```powershell
# Backend health
curl http://localhost:8000/api/health

# Frontend
curl -o /dev/null -w "%{http_code}" http://localhost:3000
```

---

## Usage

### Dashboard

Open **http://localhost:3000** — the Security Overview page shows KPIs, alert charts, agent health, and top rules.

### Pages

| Page | URL | Description |
|------|-----|-------------|
| Security Overview | `/` | Live KPIs, alert charts, MTTR, agent health |
| Alerts | `/alerts` | Real-time SSE alerts, filter, paginate |
| Incidents | `/incidents` | Analyst queue with upvote/downvote feedback |
| Agents | `/agents` | Inventory, FIM syscheck, rootcheck, vulnerabilities, SCA |
| MITRE ATT&CK | `/mitre` | Tactic/technique visualization, mapped alerts |
| Log Explorer | `/logs` | Full-text search, filter by agent/rule/severity, export |
| Rule Tester | `/rules` | Browse rules, test log samples against rules |
| Users | `/users` | CRUD with RBAC roles |
| Trends | `/trends` | Historical charts (1h/24h/7d/30d/90d) |
| SCA | `/sca` | CIS benchmark compliance, per-policy pass/fail drill-down |
| Settings | `/settings` | Theme, notifications, integrations, branding |

### AI Agent Chat

Click the **AI Assistant** sidebar button (robot icon). The agent has 24 tools:

- **17 read tools** (free use, no confirmation): alerts, SOC stats, manager status/info/logs, agent list/details/inventory/config, syscheck, rootcheck, vulnerabilities, SCA, MITRE, cluster health, full investigation
- **7 write tools** (require user confirmation via `execute=False` gate): active response, restart manager, create/delete agent, assign group, FIM baseline, rootcheck scan

Example conversation:

```
You: Check the SOC status
     → Agent calls get_soc_stats() → shows alerts, active agents, critical count

You: Run rootcheck on agent 001
     → Agent calls run_rootcheck_scan("001", execute=False)
     → "I need your approval to run a rootcheck scan on agent 001. Proceed?"
You: Yes
     → Agent calls with execute=True → scan triggered
```

---

## API Overview

All 60+ routes are documented at **http://localhost:8000/docs** (Swagger UI).

### Core Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/api/health` | Service + ML model health |
| POST | `/api/predict` | ML anomaly prediction (20 feature values) |
| POST | `/api/brain/chat` | AI agent chat (`{message, systemPrompt?, threadId?}`) |
| GET | `/api/wazuh/alerts` | Security alerts with optional `rule` filter |
| GET | `/api/wazuh/stats` | Dashboard KPIs with `time_range` |
| GET | `/api/wazuh/agents` | Agent list with status |
| GET | `/api/wazuh/manager/status` | Wazuh daemon health |
| GET | `/api/wazuh/mitre/stats` | MITRE ATT&CK summary |
| GET | `/api/wazuh/logs` | Log search with filters |
| POST | `/api/wazuh/active-response` | Trigger active response on an agent |
| GET | `/api/wazuh/sca/summary` | SCA policy compliance summary |
| GET | `/api/wazuh/sca/{agent_id}/checks` | Individual SCA check results |

---

## Configuration Files

| File | Purpose |
|------|---------|
| `.env` | All secrets and environment variables |
| `.env.example` | Template with all variables documented |
| `docker-compose.yml` | Service definitions (11 services) |
| `backend/ai_agent.py` | Groq AI agent (24 tools, LangGraph) |
| `backend/routers/` | 9 route modules (60+ routes) |
| `backend/integrations/wazuh_client.py` | Wazuh API + Indexer client |
| `backend/services/log_processor.py` | ML inference engine (keyword-to-feature bridge) |
| `frontend/next.config.js` | Frontend proxy (`BACKEND_URL` env var) |

---

## Running Tests

```powershell
cd backend
python -m pytest tests/ -v
```

Module-specific: `test_mitre_endpoints`, `test_logs_endpoints`, `test_rules_endpoints`, `test_users_endpoints`, `test_stats_endpoints`.

---

## Troubleshooting

| Problem | Check |
|---------|-------|
| Backend won't start | `docker compose logs backend` |
| AI agent errors | `GROQ_API_KEY` is valid in `.env` |
| Frontend blank page | `docker compose logs frontend` |
| Wazuh connection fails | `WAZUH_HOST`/`WAZUH_USER`/`WAZUH_PASS` correct? Host reachable? |
| Port conflict | Ports 3000, 8000, 55000, 9200 may be in use — edit docker-compose.yml |
| Model not loaded | Train `rf_model.pkl` or accept heuristic-only mode |
| Docker build slow | Pip backtracking on langchain deps — run `docker compose build --no-cache backend` with `COMPOSE_HTTP_TIMEOUT=300` |

---

## Related Documentation

| Document | Location |
|----------|----------|
| Full prerequisites & setup guide | [docs/PREREQUISITES.md](docs/PREREQUISITES.md) |
| Feature documentation | [docs/FEATURES.md](docs/FEATURES.md) |
| Integration details | [INTEGRATION.md](INTEGRATION.md) |
| Test plan | [docs/TEST_PLAN.md](docs/TEST_PLAN.md) |
| Backend README | [backend/README.md](backend/README.md) |
| Frontend README | [frontend/README.md](frontend/README.md) |
| Backend tests | [backend/tests/README.md](backend/tests/README.md) |
| Feature roadmap | [FEATURES_ROADMAP.md](FEATURES_ROADMAP.md) |
| Technical deep dive (ML pipeline) | [TECHNICAL_DEEP_DIVE.md](TECHNICAL_DEEP_DIVE.md) |
