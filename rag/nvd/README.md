# NVD / CVE Ingest

Purpose
- Ingest NVD (full CVE) feeds into the RAG datastore so alerts can be correlated to CVEs beyond the KEV list.

Repository layout
- `rag/nvd/external/data/` — place downloaded NVD JSON/GZ or XML/GZ files here (fetch script writes here when possible).
- `rag/nvd/external/cleaned/` — cleaned JSONL output produced by the cleaner.
- `rag/nvd/src/fetch_nvd.py` — optional fetch helper (may be blocked by nvd.nist.gov from this environment).
- `rag/nvd/src/clean_and_validate_nvd.py` — validates, normalizes, deduplicates and writes cleaned JSONL + validation report.
- `rag/nvd/src/ingest_nvd.py` — ingests cleaned JSONL (preferred) or raw feeds into Milvus collection `nvd_cve`.
- `rag/nvd/src/check_collections.py` / `rag/nvd/src/flush_and_check.py` — helper scripts to verify Milvus state.

Dependencies
- Python packages: `pymilvus`, `sentence-transformers`, `requests`.
	Install with:
```powershell
pip install pymilvus sentence-transformers requests
```

Recommended workflow (run in workspace root)
1. Place NVD feed files in `rag/nvd/external/data` (preferred) or `rag/nvd/data`/other local path. Typical files: `nvdcve-2.0-modified.json.gz`, `nvdcve-2.0-recent.json.gz`, yearly `nvdcve-2.0-<YEAR>.json.gz`. Translation XMLs (e.g. `nvdcve-2026trans.xml.gz`) are supported.
2. Run the cleaner (produces JSONL in `rag/nvd/external/cleaned` and a report in `rag/reports`):
```powershell
python "rag/nvd/src/clean_and_validate_nvd.py"
```
3. Ingest cleaned data into Milvus (`nvd_cve` collection). The ingest script prefers cleaned JSONL; if none are present it will fall back to raw feeds (JSON or XML):
```powershell
python "rag/nvd/src/ingest_nvd.py"
```
4. Flush/load and verify collection counts:
```powershell
python "rag/nvd/src/flush_and_check.py"
python "rag/nvd/src/check_collections.py"
```

Notes about automated fetches
- In this environment automated downloads from `nvd.nist.gov` were observed to return HTTP 403. The `fetch_nvd.py` includes a browser-like `User-Agent` header, but if downloads fail you should manually download the feeds from:
	https://nvd.nist.gov/vuln/data-feeds
- Place the downloaded files into `rag/nvd/external/data` (or `rag/nvd/data`) before running the cleaner. The cleaner now searches several likely locations and falls back to a recursive workspace search.

Cleaner behavior
- Deduplicates by `cve_id` and a SHA256 of `cve_id||description`.
- Normalizes `publishedDate` to ISO format when possible.
- Outputs cleaned JSONL to `rag/nvd/external/cleaned/nvd_cleaned_<TIMESTAMP>.jsonl` and a validation report to `rag/reports/nvd_validation_<TIMESTAMP>.txt`.

Ingest behavior
- Embeds CVE description text with `sentence-transformers/all-MiniLM-L6-v2` by default and inserts into Milvus collection `nvd_cve` (float vector field `embedding`).
- Creates an `IVF_FLAT` index on `embedding` if not present and loads the collection.
- To change the embedding model, edit the `EMBED_MODEL` constant in `rag/nvd/src/ingest_nvd.py`.

If you want, I can run the cleaner+ingest for the files you already placed in the workspace and report the final counts and validation report. Simply confirm and I will run them now.
