# rag/mitre_ingest/src — Source Documentation

This document summarizes the Python modules under `rag/mitre_ingest/src` and shows how to run the main scripts.

---

## download_enterprise_attack.py

Purpose: Download the MITRE Enterprise ATT&CK JSON file to disk.

Key functions
- `load_config(path: Path)` — Load YAML config from `config.yaml` (returns dict).
- `download(url: str, outpath: Path, force: bool = False)` — Download URL to `outpath`. Skips download if file exists unless `force`.
- `main()` — CLI entry. Args:
  - `--output, -o` output path (default from config or `data/enterprise-attack.json`)
  - `--config, -c` path to `config.yaml`
  - `--url` override download URL
  - `--force` force re-download

Run example:

```powershell
python rag/mitre_ingest/src/download_enterprise_attack.py --config rag/mitre_ingest/config.yaml
```

---

## parse_enterprise_attack.py

Module docstring: "Parse MITRE Enterprise ATT&CK JSON into per-technique documents."

Purpose: Parse a downloaded enterprise-attack JSON and write per-technique JSON files into an output directory, plus a `techniques-index.json` file.

Key functions
- `safe_mkdir(path: Path)` — Create output directory if missing.
- `parse_with_mitre_lib(input_path: Path, outdir: Path)` — Use `mitreattack.stix20.MitreAttackData` when available to extract technique objects, build per-technique JSON files and an index. Attempts to also extract mitigations.
- `fallback_parse(input_path: Path, outdir: Path)` — Fallback parser that reads `objects` from the STIX JSON and extracts attack-pattern objects.
- `main()` — CLI entry. Args:
  - `--input, -i` path to `enterprise-attack.json` (required)
  - `--outdir, -o` output directory (default `data/techniques`)

Notes: If `mitreattack` library is installed, `parse_with_mitre_lib` is used; otherwise falls back.

Run example:

```powershell
python rag/mitre_ingest/src/parse_enterprise_attack.py --input data/enterprise-attack.json --outdir rag/mitre_ingest/data/techniques
```

---

## embed_and_load.py

Module docstring: "Compute embeddings for technique documents and load them into Milvus."

Purpose: Read technique JSON files, compute sentence-transformer embeddings (default model `all-MiniLM-L6-v2`), and insert vectors and metadata into a Milvus collection.

Key functions
- `load_documents(input_dir: Path) -> list[dict]` — Read `*.json` files from `input_dir`. Supports files with a single object or a list of objects. Each document will have `_file` set to the filename (or `filename#index` for list items).
- `create_collection(collection_name: str, dim: int) -> Collection` — Create a Milvus collection with fields: `pk` (INT64 primary auto-id), `embedding` (FLOAT_VECTOR), `attack_id` (VARCHAR), `name` (VARCHAR), `tactics` (VARCHAR), `file` (VARCHAR). If the collection exists, returns it.
- `main()` — CLI entry. Args:
  - `--input-dir` directory with technique JSON files (default `data/techniques`)
  - `--model` SentenceTransformers model (default `all-MiniLM-L6-v2`)
  - `--milvus-host` host (default `milvus`)
  - `--milvus-port` port (default `19530`)
  - `--collection` Milvus collection name (default `mitre_techniques`)
  - `--batch-size` embedding batch size (default 64)

Behavior notes:
- The script retries Milvus connection for up to ~60 attempts while Milvus starts.
- It inserts vectors along with metadata columns and creates an `IVF_FLAT` index (nlist=128) on `embedding` if no index exists, then loads the collection for search.

Run example (container network where `milvus` resolves):

```powershell
python rag/mitre_ingest/src/embed_and_load.py --input-dir rag/mitre_ingest/data/techniques --collection mitre_techniques --milvus-host milvus --milvus-port 19530
```

---

## query_example.py

Module docstring: "Example: embed a query and search Milvus for nearest techniques."

Purpose: Encode a short query using the sentence-transformers model and search the Milvus `embedding` field returning stored metadata fields.

Main behavior (CLI args):
- `--query` (required)
- `--model` default `all-MiniLM-L6-v2`
- `--milvus-host` default `milvus`
- `--milvus-port` default `19530`
- `--collection` default `mitre_techniques`
- `--top-k` default `5`

The script requests `output_fields = ["attack_id","name","file","tactics"]` from Milvus and prints score, id, and those metadata fields for each hit.

Run example (mount workspace into container or run locally with dependencies):

```powershell
python rag/mitre_ingest/src/query_example.py --milvus-host milvus --milvus-port 19530 --collection mitre_techniques --top-k 5 --query "credential dumping"
```

Notes about observed output:
- You may see HF Hub warnings about unauthenticated downloads when the model downloads; set `HF_TOKEN` or mount a Hugging Face cache to speed repeated runs.
- If `res.entity` fields print `None` it usually indicates the collection's stored fields were not requested (older Milvus clients) or metadata columns were empty. The current `query_example.py` uses `output_fields` which returns stored fields if they were inserted into Milvus.

---

## __init__.py

Package marker with a short docstring: "mitre_ingest package".

---

## Next steps / suggestions
- If you want fully generated HTML docs, I can run `pydoc` or `mkdocstrings` in a container and produce an HTML output directory.
- I can also add inline docstrings to functions that lack them (e.g., `download`, `load_documents`) if you want more explicit documentation.

---

Generated on: 2026-02-24
