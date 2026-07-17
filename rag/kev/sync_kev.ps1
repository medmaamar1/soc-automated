#!/usr/bin/env pwsh
# Sync wrapper: downloads KEV JSON then ingests into Milvus
set -e
python "rag\kev\src\download_kev.py" --force
python "rag\kev\src\ingest_kev.py" --file "data\known_exploited_vulnerabilities.json"
Write-Host "KEV sync complete"
