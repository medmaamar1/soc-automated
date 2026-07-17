# SOC Automated — Prerequisites & Setup Guide

> Everything you need to install and run the SOC Automated platform.

---

## 1. Hardware Requirements

| Resource | Minimum | Recommended | Why |
|----------|---------|-------------|-----|
| **RAM** | 16 GB | 32 GB | Wazuh Indexer (2×512MB heap) + Milvus (~2GB) + Neo4j (~1GB) + TGI LLM (~4GB) |
| **Disk** | 20 GB free | 50 GB free | 11 Docker images + model files + CVE database |
| **CPU** | 4 cores | 8 cores | All services run concurrently; RF model training uses all cores |
| **Network** | Broadband internet | — | First-time Docker image pulls (~8 GB total) |

### Docker Image Sizes (approximate first-pull)

| Image | Size |
|-------|------|
| `wazuh/wazuh-manager:4.7.3` | ~1.5 GB |
| `wazuh/wazuh-indexer:4.7.3` | ~1.2 GB |
| `milvusdb/milvus:v2.3.9` | ~1.0 GB |
| `neo4j:5-community` | ~1.0 GB |
| `ghcr.io/huggingface/text-generation-inference:latest` | ~2.5 GB |
| `minio/minio:latest` | ~200 MB |
| `quay.io/coreos/etcd:v3.5.12` | ~60 MB |
| `python:3.11-slim` (backend build) | ~120 MB |
| `node:20-alpine` (frontend build) | ~120 MB |
| **Total** | **~8 GB** |

---

## 2. Software Requirements

### Required (all platforms)

| Software | Version | Purpose |
|----------|---------|---------|
| **Docker Desktop** (Windows/macOS) or **Docker Engine + Docker Compose v2** (Linux) | Docker Engine 24+, Compose v2 | Container orchestration |
| **Git** | Any | Clone the repository |

### Windows-specific

| Software | Version | Purpose |
|----------|---------|---------|
| **WSL 2** | Ubuntu 22.04 or later recommended | Backend for Docker Desktop |
| **Docker Desktop** | 4.x+ | Must be configured with WSL 2 backend |

### Local development only (not required for Docker deployment)

| Software | Version | Purpose |
|----------|---------|---------|
| **Python** | 3.11+ | Running backend outside Docker |
| **Node.js** | 18+ | Running frontend outside Docker |
| **npm** | 9+ | Frontend package management |

---

## 3. Windows Setup (WSL 2 + Docker Desktop)

If you're on Windows, this is the most common setup path.

### Step 1: Install WSL 2

Open **PowerShell as Administrator** and run:

```powershell
wsl --install -d Ubuntu
```

Restart your computer when prompted. After restart, Ubuntu will open and ask you to create a Linux username/password.

Verify WSL 2 is set as default:

```powershell
wsl --set-default-version 2
```

### Step 2: Install Docker Desktop

1. Download from [docker.com/products/docker-desktop](https://www.docker.com/products/docker-desktop/)
2. During installation, ensure **"Use WSL 2 based engine"** is checked
3. After install, open Docker Desktop → Settings → Resources → WSL Integration
4. Ensure your Ubuntu distro is toggled ON
5. Click Apply & Restart

### Step 3: Verify Docker

```powershell
docker --version
docker compose version
```

### Step 4: Clone the repository

```powershell
git clone <repo-url> C:\Users\YourName\Desktop\tools\Soc Automated
```

Or navigate to the existing directory:

```powershell
cd C:\Users\Bvmt2025\Desktop\tools\Soc Automated
```

---

## 4. Wazuh Manager Setup (Required External Dependency)

SOC Automated connects to an existing Wazuh Manager 4.7.x deployment. If you don't have one, you must deploy Wazuh first.

### Option A: Wazuh as a Docker container (included in docker-compose)

The `wazuh` and `wazuh-indexer` services are already in `docker-compose.yml`. They start automatically with `docker compose up -d`.

### Option B: Connect to an existing Wazuh Manager

Update your `.env` file with your Wazuh Manager details:

```ini
WAZUH_HOST=https://your-wazuh-manager-ip
WAZUH_PORT=55000
WAZUH_USER=wazuh-wui
WAZUH_PASS=your-api-password
```

### Creating a Wazuh API User (if you need one)

On your Wazuh Manager server:

```bash
sudo /var/ossec/framework/python/bin/python3
```

Then in the Python shell:

```python
from wazuh.core import wazuh
wazuh.create_user('wazuh-wui', 'your-password-here')
```

Or via the Wazuh API directly:

```bash
curl -k -u admin:admin -X POST "https://localhost:55000/security/users" \
  -H "Content-Type: application/json" \
  -d '{"username": "wazuh-wui", "password": "your-password-here"}'
```

---

## 5. External API Keys

| Key | Required? | How to Get | What It's Used For |
|-----|-----------|-----------|-------------------|
| **Groq API Key** | Yes | Free at [console.groq.com](https://console.groq.com) → API Keys → Create Key | AI SOC Agent LLM inference |
| **HuggingFace Token** | Yes | Free at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) → New Token | Downloading models for webui/TGI container |

---

## 6. Network Requirements

### Ports Used by SOC Automated

| Port | Service | Purpose | Can change? |
|------|---------|---------|-------------|
| `3000` | Frontend (Next.js) | Web dashboard | Edit docker-compose.yml |
| `8000` | Backend (FastAPI) | API server | Edit docker-compose.yml |
| `55000` | Wazuh Manager API | SIEM control plane | Configured in .env |
| `1514` | Wazuh Manager (UDP) | Agent event collection | Hardcoded |
| `1515` | Wazuh Manager (TCP) | Agent enrollment | Hardcoded |
| `9200` | Wazuh Indexer | Alert storage (OpenSearch) | Configured in .env |
| `2379` | etcd | Milvus coordination | Hardcoded |
| `9000` | MinIO API | S3 storage for Milvus | Hardcoded |
| `9001` | MinIO Console | S3 admin UI | Hardcoded |
| `5000` | TGI / WebUI | LLM inference server | Hardcoded |
| `19530` | Milvus gRPC | Vector database queries | Hardcoded |
| `19121` | Milvus REST | Vector DB management | Hardcoded |
| `7474` | Neo4j HTTP | Graph DB admin UI | Hardcoded |
| `7687` | Neo4j Bolt | Graph DB queries | Hardcoded |
| `8501` | RAG Brain (Streamlit) | Knowledge retrieval UI | Hardcoded |

### Firewall Rules

- **Outbound**: Required to Groq API, HuggingFace, Docker Hub (first pull)
- **Inbound**: Ports 3000 and 8000 if accessing the dashboard from another machine
- **Wazuh Manager**: Must be reachable on ports 55000 and 9200 from the Docker host

---

## 7. Environment Variables Reference

See `.env.example` in the project root for a complete template. Below is every variable used by the platform.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `WAZUH_HOST` | ✅ | — | Wazuh Manager URL (e.g. `https://192.168.1.121`) |
| `WAZUH_PORT` | ✅ | `55000` | Wazuh Manager API port |
| `WAZUH_USER` | ✅ | — | Wazuh API username |
| `WAZUH_PASS` | ✅ | — | Wazuh API password |
| `WAZUH_INDEXER_HOST` | ✅ | `localhost` | Wazuh Indexer hostname/IP |
| `WAZUH_INDEXER_PORT` | ✅ | `9200` | Wazuh Indexer API port |
| `WAZUH_INDEXER_USER` | ✅ | `admin` | Indexer OpenSearch username |
| `WAZUH_INDEXER_PASSWORD` | ✅ | `SecretPassword` | Indexer OpenSearch password |
| `GROQ_API_KEY` | ✅ | — | Groq API key for AI agent |
| `HF_TOKEN` | ✅ | — | HuggingFace token for model downloads |
| `ML_MODEL_PATH` | ❌ | `anomaly_detection_model/data/training/rf_model.pkl` | Path to RF model pickle |
| `MILVUS_HOST` | ❌ | `milvus` | Milvus vector DB host |
| `MILVUS_PORT` | ❌ | `19530` | Milvus gRPC port |
| `MINIO_HOST` | ❌ | `minio` | MinIO S3 host |
| `MINIO_PORT` | ❌ | `9000` | MinIO API port |
| `RAG_BRAIN_URL` | ❌ | `http://brain:8501` | RAG brain webhook URL |
| `NEO4J_URI` | ❌ | `bolt://neo4j:7687` | Neo4j connection URI |
| `NEO4J_USER` | ❌ | `neo4j` | Neo4j username |
| `NEO4J_PASS` | ❌ | `socgraph123` | Neo4j password |
| `BACKEND_URL` | ❌ | `http://localhost:8000` | Backend URL (frontend proxy target) |

---

## 8. Anomaly Detection Model

The `rf_model.pkl` file is in `.gitignore` and will **not** exist after cloning. The platform runs in heuristic-only mode without it, but for full functionality you need to train or obtain it.

### Option A: Train from scratch (recommended)

Requirements: `scikit-learn`, `imbalanced-learn`, `pandas`, `numpy`

```powershell
cd anomaly_detection_model
python -m venv .venv
.venv\Scripts\activate
pip install scikit-learn imbalanced-learn pandas numpy
```

Then run the training pipeline:

```powershell
python scripts\training\train_random_forest.py
```

This will:
1. Load `data/splits/train_stratified.csv` and `test_stratified.csv`
2. Apply SMOTE oversampling
3. Train a 200-tree Random Forest
4. Save `rf_model.pkl` to `data/training/`

### Option B: Download pre-trained model

If a pre-trained model is available, place it at:

```
anomaly_detection_model/data/training/rf_model.pkl
```

### Verifying the model loads

```powershell
docker compose restart backend
docker compose logs backend | findstr "LogProcessor"
```

Expected output: `[LogProcessor] Model loaded from ...`

---

## 9. First-Time Startup Checklist

- [ ] Docker Desktop installed and running (WSL 2 backend on Windows)
- [ ] WSL 2 installed with Ubuntu distro
- [ ] `.env` file created from `.env.example` with all values filled
- [ ] Wazuh Manager is running and reachable
- [ ] Wazuh Indexer is running and reachable
- [ ] At least one Wazuh agent is enrolled and active
- [ ] Groq API key is valid
- [ ] HuggingFace token is valid
- [ ] Ports 3000, 8000, 55000, 9200 are not occupied by other services
- [ ] `rf_model.pkl` exists or you accept heuristic-only mode
- [ ] At least 8 GB free disk space for Docker images

---

## 10. Troubleshooting Common Setup Issues

### Docker Desktop won't start
```
Ensure WSL 2 is installed:
  wsl --set-default-version 2
  wsl --install -d Ubuntu
```
Then restart Docker Desktop.

### Port already in use
```powershell
netstat -ano | findstr :3000
```
Stop the conflicting service or change the port mapping in `docker-compose.yml`.

### Wazuh Manager unreachable
```powershell
docker compose exec backend curl -k -o /dev/null -w "%{http_code}" https://192.168.1.121:55000
```
If this fails, check your `.env` values and network connectivity.

### Backend container exits immediately
```powershell
docker compose logs backend
```
Common causes: missing `.env` variables, model file path invalid, Wazuh connection timeout.
