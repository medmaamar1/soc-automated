# SOC Automated Backend

FastAPI backend with 60+ API routes across 9 routers, a Groq-powered AI SOC agent (24 tools), ML anomaly detection (Random Forest, 99.93% accuracy), and integrations with Wazuh, Milvus, Neo4j, and MinIO.

## Services

| Router | Routes | Endpoints |
|--------|--------|-----------|
| `routers/system.py` | 5 | `/api/health`, `/api/audit/logs`, `/api/predict`, `/api/brain/chat` |
| `routers/alerts.py` | 2 | `/api/wazuh/alerts`, `/api/alerts/stream` |
| `routers/dashboard.py` | 3 | `/api/wazuh/stats`, `/api/wazuh/stats/trends`, `/api/wazuh/stats/mttr` |
| `routers/incidents.py` | 6 | CRUD + feedback on `/api/incidents` |
| `routers/logs.py` | 2 | `/api/wazuh/logs`, `/api/wazuh/logs/stats` |
| `routers/mitre.py` | 4 | `/api/wazuh/mitre/stats`, `/api/wazuh/mitre/tactics`, `/api/wazuh/mitre/alerts` |
| `routers/rules.py` | 5 | List, test, toggle, create, info on `/api/wazuh/rules` |
| `routers/users.py` | 10 | CRUD + stats on `/api/users` and `/api/wazuh/users` |
| `routers/wazuh.py` | 26 | Agents, FIM, syscheck, rootcheck, vulns, SCA, active response, manager, cluster, inventory |

## AI Agent — `ai_agent.py`

- **Model:** `openai/gpt-oss-120b` via Groq API (LangGraph `create_react_agent`)
- **24 tools:** 17 read (free) + 7 write (require `execute=True` confirmation)
- **Read:** alerts, stats, manager status/info/logs, agent details/inventory/config, FIM, rootkits, vulns, SCA, MITRE, cluster health, investigation
- **Write (ask-first):** active response, restart manager, create/delete agent, assign group, FIM baseline, rootcheck scan
- **Endpoint:** `POST /api/brain/chat` with `{message, systemPrompt?, threadId?}`

## ML Anomaly Detection — `services/log_processor.py`

- **Model:** Random Forest (scikit-learn), trained on ISCX 2012 dataset
- **Accuracy:** 99.93% (0 false positives, 29 false negatives out of 25,606 DDoS samples)
- **Architecture:** 3-tier prediction: heuristic override → RF model → severity fallback
- **Feature bridge:** 20 features extracted from Wazuh alerts via keyword-to-heuristic mapping
- **RAG integration:** Malicious alerts (level >= 12) forwarded to brain for explanation
- **Fallback:** Runs in heuristic-only mode if `rf_model.pkl` is missing

## Quick Start

```bash
# Docker
docker compose up backend -d

# Local dev
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Environment

Copy `.env.example` from the project root and fill in all values. Minimum required:

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | Groq API key for AI agent |
| `WAZUH_HOST` | Wazuh Manager URL |
| `WAZUH_PORT` | Wazuh API port (default 55000) |
| `WAZUH_USER` | Wazuh API username |
| `WAZUH_PASS` | Wazuh API password |
| `HF_TOKEN` | HuggingFace token for RAG brain models |

All 20+ variables are documented in `.env.example` at the project root.

## Ports

| Port | Service |
|------|---------|
| `8000` | Backend (FastAPI) |
| `55000` | Wazuh Manager API |
| `9200` | Wazuh Indexer (OpenSearch) |

## Dependencies

See `requirements.txt`:
- `fastapi==0.95.2`, `uvicorn==0.22.0`
- `langchain>=0.2.0`, `langgraph>=0.1.0`, `langchain-openai>=0.1.0`
- `scikit-learn==1.3.2`, `numpy==1.26.4`, `joblib==1.2.0`
- `requests==2.31.0`, `httpx==0.25.0`
