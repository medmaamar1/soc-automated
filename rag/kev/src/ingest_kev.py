import argparse
import json
from pathlib import Path
from datetime import datetime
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


def read_kev(path: Path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def make_hash(text: str):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def create_collection(collection_name: str, dim: int):
    if utility.has_collection(collection_name):
        return Collection(collection_name)

    fields = [
        FieldSchema(name='pk', dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name='embedding', dtype=DataType.FLOAT_VECTOR, dim=dim),
        FieldSchema(name='cveID', dtype=DataType.VARCHAR, max_length=64),
        FieldSchema(name='vendor', dtype=DataType.VARCHAR, max_length=256),
        FieldSchema(name='product', dtype=DataType.VARCHAR, max_length=256),
        FieldSchema(name='dateAdded', dtype=DataType.VARCHAR, max_length=64),
        FieldSchema(name='requiredAction', dtype=DataType.VARCHAR, max_length=1024),
        FieldSchema(name='description', dtype=DataType.VARCHAR, max_length=4096),
        FieldSchema(name='content_hash', dtype=DataType.VARCHAR, max_length=128),
    ]
    schema = CollectionSchema(fields, description='CISA KEV entries')
    coll = Collection(name=collection_name, schema=schema)
    return coll


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--file', '-f', required=True)
    p.add_argument('--config', '-c', default=str(DEFAULT_CONFIG))
    p.add_argument('--model', default=None)
    p.add_argument('--milvus-host', default=None)
    p.add_argument('--milvus-port', default=None)
    args = p.parse_args()

    cfg = load_config(Path(args.config))
    model_name = args.model or cfg.get('model') or 'all-MiniLM-L6-v2'
    milvus_host = args.milvus_host or cfg.get('milvus', {}).get('host', '127.0.0.1')
    milvus_port = str(args.milvus_port or cfg.get('milvus', {}).get('port', 19530))
    collection_name = cfg.get('milvus', {}).get('collection', 'kev')

    data = read_kev(Path(args.file))
    entries = data.get('vulnerabilities') or data.get('vulnerabilities', [])
    if not entries:
        print('No vulnerabilities found in file')
        return

    model = SentenceTransformer(model_name)
    dim = model.get_sentence_embedding_dimension()

    print(f'Connecting to Milvus at {milvus_host}:{milvus_port}')
    for attempt in range(1, 6):
        try:
            connections.connect(alias='default', host=milvus_host, port=milvus_port)
            print('Connected to Milvus')
            break
        except Exception as e:
            print('Milvus connect failed:', e)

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

    # Collect new entries (metadata and raw text) then embed in batches
    contents_to_embed = []
    metas = []
    for e in entries:
        cve = e.get('cveID')
        vendor = e.get('vendorProject') or ''
        product = e.get('product') or ''
        dateAdded = e.get('dateAdded') or ''
        requiredAction = e.get('requiredAction') or ''
        desc = e.get('shortDescription') or ''
        content = (cve or '') + ' ' + desc + ' ' + requiredAction
        h = make_hash(content)
        if h in existing_hashes:
            continue
        metas.append((cve, vendor, product, dateAdded, requiredAction, desc, h))
        contents_to_embed.append(content)

    if not metas:
        print('No new entries to insert')
        return

    # Embed all contents in batches (more efficient and avoids repeated model init)
    print(f'Encoding {len(contents_to_embed)} entries using model {model_name}...')
    try:
        embeddings = model.encode(contents_to_embed, convert_to_numpy=True, show_progress_bar=True)
    except Exception as e:
        print('Embedding failed:', e)
        return

    vectors = [vec.tolist() for vec in embeddings]
    cves = [m[0] for m in metas]
    vendors = [m[1] for m in metas]
    products = [m[2] for m in metas]
    dates = [m[3] for m in metas]
    actions = [m[4] for m in metas]
    descs = [m[5] for m in metas]
    hashes = [m[6] for m in metas]

    batch_size = cfg.get('batch_size', 64)
    total = 0
    for i in range(0, len(vectors), batch_size):
        batch_vec = vectors[i:i+batch_size]
        batch_cve = cves[i:i+batch_size]
        batch_vendor = vendors[i:i+batch_size]
        batch_product = products[i:i+batch_size]
        batch_dates = dates[i:i+batch_size]
        batch_actions = actions[i:i+batch_size]
        batch_descs = descs[i:i+batch_size]
        batch_hashes = hashes[i:i+batch_size]

        coll.insert([batch_vec, batch_cve, batch_vendor, batch_product, batch_dates, batch_actions, batch_descs, batch_hashes])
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
