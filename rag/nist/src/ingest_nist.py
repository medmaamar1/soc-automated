import argparse
import json
import time
from pathlib import Path
import hashlib
import yaml

from sentence_transformers import SentenceTransformer
from pymilvus import (
    connections,
    FieldSchema,
    CollectionSchema,
    DataType,
    Collection,
    utility,
)

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "config.yaml"


def load_config(path: Path):
    if not path.exists():
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f) or {}


def make_hash(text: str):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def read_metadata(path: Path):
    docs = []
    with open(path, 'r', encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                docs.append(json.loads(line))
            except Exception:
                continue
    return docs


def create_collection(collection_name: str, dim: int):
    if utility.has_collection(collection_name):
        return Collection(collection_name)

    fields = [
        FieldSchema(name='pk', dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name='embedding', dtype=DataType.FLOAT_VECTOR, dim=dim),
        FieldSchema(name='file', dtype=DataType.VARCHAR, max_length=256),
        FieldSchema(name='chunk_id', dtype=DataType.INT64),
        FieldSchema(name='content', dtype=DataType.VARCHAR, max_length=8192),
        FieldSchema(name='content_hash', dtype=DataType.VARCHAR, max_length=128),
        FieldSchema(name='ir_phase', dtype=DataType.VARCHAR, max_length=256),
        FieldSchema(name='attack_categories', dtype=DataType.VARCHAR, max_length=512),
        FieldSchema(name='severity', dtype=DataType.VARCHAR, max_length=64),
        FieldSchema(name='platforms', dtype=DataType.VARCHAR, max_length=256),
    ]

    schema = CollectionSchema(fields, description='NIST SP800-61 chunks with extracted metadata')
    coll = Collection(name=collection_name, schema=schema)
    return coll


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--metadata', '-m', required=False, help='metadata.jsonl file', default=str(Path(__file__).resolve().parents[2] / 'external' / 'chunks' / 'nist' / 'metadata.jsonl'))
    p.add_argument('--config', '-c', default=str(DEFAULT_CONFIG))
    p.add_argument('--model', default=None)
    p.add_argument('--milvus-host', default=None)
    p.add_argument('--milvus-port', default=None)
    args = p.parse_args()

    cfg = load_config(Path(args.config))
    model_name = args.model or cfg.get('model') or 'all-MiniLM-L6-v2'
    milvus_host = args.milvus_host or cfg.get('milvus', {}).get('host', '127.0.0.1')
    milvus_port = str(args.milvus_port or cfg.get('milvus', {}).get('port', 19530))
    collection_name = cfg.get('milvus', {}).get('collection', 'nist_ir')

    meta_path = Path(args.metadata)
    if not meta_path.exists():
        print('Metadata file not found:', meta_path)
        return

    docs = read_metadata(meta_path)
    if not docs:
        print('No metadata records found in', meta_path)
        return

    model = SentenceTransformer(model_name)
    dim = model.get_sentence_embedding_dimension()

    print(f'Connecting to Milvus at {milvus_host}:{milvus_port}')
    # retry connecting to Milvus while it finishes startup
    max_attempts = 60
    for attempt in range(1, max_attempts + 1):
        try:
            connections.connect(alias='default', host=milvus_host, port=milvus_port)
            print(f'Connected to Milvus (attempt {attempt})')
            break
        except Exception as e:
            print(f'Milvus connect attempt {attempt}/{max_attempts} failed: {e}')
            time.sleep(2)
    else:
        raise RuntimeError(f"Unable to connect to Milvus at {milvus_host}:{milvus_port} after {max_attempts} attempts")

    coll = create_collection(collection_name, dim)

    # fetch existing hashes to avoid re-insert
    existing_hashes = set()
    try:
        try:
            coll.load()
            print('Collection loaded into memory for query')
        except Exception:
            print('Collection load skipped or failed; proceeding to query (may error)')

        rows = coll.query(expr='pk >= 0', output_fields=['content_hash'])
        for r in rows:
            h = r.get('content_hash')
            if h:
                existing_hashes.add(h)
    except Exception as e:
        print('Warning: could not query existing hashes from Milvus:', e)

    contents = []
    files = []
    chunk_ids = []
    contents_raw = []
    hashes = []
    ir_phases = []
    attack_cats = []
    severities = []
    platforms = []

    for rec in docs:
        content = (rec.get('content') or '')
        h = rec.get('content_hash') or make_hash(content)
        if h in existing_hashes:
            continue
        contents.append(content)
        files.append(rec.get('file') or '')
        chunk_ids.append(int(rec.get('chunk_id') or 0))
        contents_raw.append(content)
        hashes.append(h)
        ir_phases.append(','.join(rec.get('ir_phase') or []))
        attack_cats.append(','.join(rec.get('attack_categories') or []))
        severities.append(rec.get('severity') or '')
        platforms.append(','.join(rec.get('platforms') or []))

    if not contents:
        print('No new NIST chunks to insert')
        return

    print(f'Encoding {len(contents)} chunks using model {model_name}...')
    try:
        embeddings = model.encode(contents, convert_to_numpy=True, show_progress_bar=True)
    except Exception as e:
        print('Embedding failed:', e)
        return

    vectors = [vec.tolist() for vec in embeddings]

    batch_size = cfg.get('batch_size', 64)
    total = 0
    for i in range(0, len(vectors), batch_size):
        batch_vec = vectors[i:i+batch_size]
        batch_files = files[i:i+batch_size]
        batch_chunk_ids = chunk_ids[i:i+batch_size]
        batch_contents = contents_raw[i:i+batch_size]
        batch_hashes = hashes[i:i+batch_size]
        batch_ir = ir_phases[i:i+batch_size]
        batch_ac = attack_cats[i:i+batch_size]
        batch_sev = severities[i:i+batch_size]
        batch_plat = platforms[i:i+batch_size]

        coll.insert([batch_vec, batch_files, batch_chunk_ids, batch_contents, batch_hashes, batch_ir, batch_ac, batch_sev, batch_plat])
        try:
            coll.flush()
        except Exception:
            pass
        total += len(batch_vec)

    print('Inserted:', total)
    try:
        if not coll.has_index():
            index_params = {'index_type': 'IVF_FLAT', 'metric_type': 'L2', 'params': {'nlist': 128}}
            coll.create_index(field_name='embedding', index_params=index_params)
            print('Index created')
        try:
            coll.load()
            print('Collection loaded into memory')
        except Exception as e:
            print('Collection load after index creation failed:', e)
    except Exception as e:
        print('Index creation failed:', e)


if __name__ == '__main__':
    main()
