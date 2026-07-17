import os
import json
import glob
import gzip
import hashlib
import time
from pathlib import Path
from typing import List

from pymilvus import (
    connections,
    FieldSchema,
    CollectionSchema,
    DataType,
    Collection,
    utility,
)
from sentence_transformers import SentenceTransformer


EMBED_MODEL = 'sentence-transformers/all-MiniLM-L6-v2'
MILVUS_HOST = os.environ.get('MILVUS_HOST', '127.0.0.1')
MILVUS_PORT = os.environ.get('MILVUS_PORT', '19530')
COLLECTION_NAME = 'nvd_cve'
DIM = 384


def read_cve_items_from_file(path: Path):
    data = None
    if path.suffix == '.gz':
        with gzip.open(path, 'rt', encoding='utf-8') as fh:
            data = json.load(fh)
    else:
        with open(path, 'r', encoding='utf-8') as fh:
            data = json.load(fh)
    for item in data.get('CVE_Items', []):
        cve_id = item.get('cve', {}).get('CVE_data_meta', {}).get('ID')
        descriptions = item.get('cve', {}).get('description', {}).get('description_data', [])
        desc_text = ''
        if descriptions:
            # pick English description if present
            for d in descriptions:
                if d.get('lang') == 'en':
                    desc_text = d.get('value', '')
                    break
            if not desc_text:
                desc_text = descriptions[0].get('value', '')
        published = item.get('publishedDate')
        yield {'cve_id': cve_id, 'description': desc_text or '', 'publishedDate': published}


def ensure_collection(conn, dim: int = DIM):
    if utility.has_collection(COLLECTION_NAME):
        return Collection(COLLECTION_NAME)

    fields = [
        FieldSchema(name='pk', dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name='cve_id', dtype=DataType.VARCHAR, max_length=100),
        FieldSchema(name='description', dtype=DataType.VARCHAR, max_length=8192),
        FieldSchema(name='content_hash', dtype=DataType.VARCHAR, max_length=128),
        FieldSchema(name='embedding', dtype=DataType.FLOAT_VECTOR, dim=dim),
    ]
    schema = CollectionSchema(fields, description='NVD CVE feed')
    col = Collection(COLLECTION_NAME, schema=schema)
    return col


def make_hash(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def batch(iterable: List, n: int = 128):
    for i in range(0, len(iterable), n):
        yield iterable[i:i+n]


def main():
    base = Path(__file__).resolve().parents[2]
    cleaned_dir = base / 'external' / 'cleaned'
    enriched_file = cleaned_dir / 'nvd_enriched.jsonl'
    if enriched_file.exists():
        cleaned_files = [str(enriched_file)]
        print('Using enriched CVE file:', cleaned_files)
    else:
        cleaned_files = sorted(glob.glob(str(cleaned_dir / '*.jsonl')))

    data_dir = base / 'external' / 'data'
    raw_files = sorted(glob.glob(str(data_dir / '*nvdcve*.json*')))
    # Prefer cleaned JSONL output from the cleaning step. If none, fall back to raw NVD files.
    use_cleaned = False
    files = []
    if cleaned_files:
        use_cleaned = True
        files = cleaned_files
        print('Using cleaned JSONL files for ingest:', files)
    else:
        files = raw_files
        print('No cleaned files found, falling back to raw NVD files:', files)
    if not files:
        print('No NVD files found in', data_dir)
        return

    # filter out empty files
    files = [f for f in files if os.path.getsize(f) > 0]
    if not files:
        print('No non-empty files found')
        return

    print('Connecting to Milvus at', MILVUS_HOST, MILVUS_PORT)
    for attempt in range(12):
        try:
            connections.connect(host=MILVUS_HOST, port=MILVUS_PORT, timeout=10)
            print('Connected to Milvus')
            break
        except Exception as e:
            if attempt < 11:
                print(f'Milvus connection attempt {attempt+1} failed, retrying in 5s... ({e})')
                time.sleep(5)
            else:
                raise
    # drop and recreate collection fresh
    if utility.has_collection(COLLECTION_NAME):
        utility.drop_collection(COLLECTION_NAME)
        print('Dropped existing', COLLECTION_NAME, 'collection')

    model = SentenceTransformer(EMBED_MODEL)

    col = ensure_collection(connections)

    all_rows = []
    embeddings = []
    seen_hashes = set()
    for path in files:
        print('Reading', path)
        if use_cleaned:
            # cleaned JSONL lines
            with open(path, 'r', encoding='utf-8') as fh:
                for line in fh:
                    if not line.strip():
                        continue
                    rec = json.loads(line)
                    cve = rec.get('cve_id')
                    desc = rec.get('description', '')
                    if not cve:
                        continue
                    txt = desc or cve
                    # prefer provided content_hash, otherwise compute from text
                    h = rec.get('content_hash') or make_hash(txt)
                    if h in seen_hashes:
                        continue
                    seen_hashes.add(h)
                    all_rows.append((cve, desc, h, txt))
        else:
            p = Path(path)
            if '.xml' in p.suffix or p.name.lower().endswith('.xml') or '.xml.' in p.name:
                # attempt to parse XML translation feed
                from rag.nvd.src.clean_and_validate_nvd import parse_xml_gz

                entries = parse_xml_gz(p)
                for rec in entries:
                    cve = rec.get('cve_id')
                    desc = rec.get('description', '')
                    if not cve:
                        continue
                    txt = desc or cve
                    h = make_hash(cve + '||' + desc)
                    if h in seen_hashes:
                        continue
                    seen_hashes.add(h)
                    all_rows.append((cve, desc, h, txt))
            else:
                for rec in read_cve_items_from_file(Path(path)):
                    if not rec['cve_id']:
                        continue
                    txt = rec['description'] or rec['cve_id']
                    h = make_hash(txt)
                    if h in seen_hashes:
                        continue
                    seen_hashes.add(h)
                    all_rows.append((rec['cve_id'], rec['description'], h, txt))

    if not all_rows:
        print('No CVE items parsed')
        return

    texts = [r[3] for r in all_rows]
    print('Encoding', len(texts), 'items using', EMBED_MODEL)
    vectors = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)

    # prepare columns for insert: omit pk (auto)
    cve_ids = [r[0] for r in all_rows]
    descriptions = [r[1] for r in all_rows]
    hashes = [r[2] for r in all_rows]
    vecs = [v.tolist() for v in vectors]

    batch_size = 128
    inserted = 0
    for i in range(0, len(cve_ids), batch_size):
        chunk_ids = cve_ids[i:i+batch_size]
        chunk_desc = descriptions[i:i+batch_size]
        chunk_hash = hashes[i:i+batch_size]
        chunk_vecs = vecs[i:i+batch_size]
        entities = [
            {"cve_id": cid, "description": desc, "content_hash": h, "embedding": v}
            for cid, desc, h, v in zip(chunk_ids, chunk_desc, chunk_hash, chunk_vecs)
        ]
        res = col.insert(entities)
        inserted += len(chunk_ids)
        print('Inserted batch:', inserted)

    # create index on embedding if not exists
    try:
        if not col.has_index():
            index_params = {"index_type": "IVF_FLAT", "metric_type": "L2", "params": {"nlist": 128}}
            col.create_index(field_name='embedding', index_params=index_params)
            print('Index created')
    except Exception as e:
        print('Index creation error:', e)

    col.load()
    print('Collection loaded. num_entities:', col.num_entities)


if __name__ == '__main__':
    main()
