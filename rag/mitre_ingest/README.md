MITRE ATT&CK Ingest
====================

This folder contains a small, Docker-ready ingestion module to download and parse the MITRE Enterprise ATT&CK JSON and emit a normalized set of technique documents for the RAG knowledge base.

Quick start (Docker)

1. Build the image from repo root (BuildKit enabled):

```bash
DOCKER_BUILDKIT=1 docker build -t rag-mitre-ingest -f "rag/mitre_ingest/Dockerfile" .
```

Build note: This Dockerfile uses BuildKit cache mounts for pip (speeds repeated builds). Enable BuildKit with `DOCKER_BUILDKIT=1` as shown above.

2. Run (example, using local data/ mount):

```bash
docker run --rm -v "%CD%/rag/mitre_ingest/data:/app/data" rag-mitre-ingest parse --input data/enterprise-attack.json
```

Local dev (venv)

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r "rag/mitre_ingest/requirements.txt"
python "rag/mitre_ingest/src/download_enterprise_attack.py" --output data/enterprise-attack.json
python "rag/mitre_ingest/src/parse_enterprise_attack.py" --input data/enterprise-attack.json --outdir data/techniques
```

Files
- `src/download_enterprise_attack.py` — download or copy MITRE enterprise JSON
- `src/parse_enterprise_attack.py` — parse JSON into per-technique JSON files + index
- `requirements.txt` — Python deps
- `Dockerfile` — container image for integration/testing

Notes
- If your environment is air-gapped, place `enterprise-attack.json` in `data/` and run the parse step.
