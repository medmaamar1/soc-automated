"""Embed playbook chunks and insert into Milvus as `playbooks` collection.

Usage:
  python insert_playbooks.py --chunks-dir external/chunks/playbooks --collection playbooks --milvus-host milvus --milvus-port 19530

This script reads JSON chunk files produced by `chunk_playbooks.py`, embeds the
`content` field using SentenceTransformer, inserts vectors and metadata into
Milvus, creates an index and loads the collection.
"""
import argparse
import json
import time
from pathlib import Path
from datetime import datetime
from sentence_transformers import SentenceTransformer
from pymilvus import (
    connections,
    FieldSchema,
    CollectionSchema,
    DataType,
    Collection,
    utility,
)


def load_chunks(chunks_dir: Path):
    docs = []
    for p in sorted(chunks_dir.glob('*.json')):
        try:
            with open(p, 'r', encoding='utf-8') as f:
                j = json.load(f)
        except Exception:
            continue
        # expected fields: content, source, file, chunk_id, content_hash, last_updated, title
        docs.append(j)
    return docs


def create_collection(collection_name: str, dim: int):
    if utility.has_collection(collection_name):
        print(f"Collection {collection_name} exists")
        return Collection(collection_name)

    fields = [
        FieldSchema(name='pk', dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name='embedding', dtype=DataType.FLOAT_VECTOR, dim=dim),
        FieldSchema(name='source', dtype=DataType.VARCHAR, max_length=128),
        FieldSchema(name='file', dtype=DataType.VARCHAR, max_length=512),
        FieldSchema(name='chunk_id', dtype=DataType.VARCHAR, max_length=64),
        FieldSchema(name='title', dtype=DataType.VARCHAR, max_length=256),
        FieldSchema(name='content', dtype=DataType.VARCHAR, max_length=4096),
        FieldSchema(name='content_hash', dtype=DataType.VARCHAR, max_length=128),
        FieldSchema(name='last_updated', dtype=DataType.VARCHAR, max_length=64),
        FieldSchema(name='ingest_run_id', dtype=DataType.VARCHAR, max_length=64),
    ]

    schema = CollectionSchema(fields, description='Community playbooks chunks')
    coll = Collection(name=collection_name, schema=schema)
    return coll


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--chunks-dir', required=True)
    p.add_argument('--collection', default='playbooks')
    p.add_argument('--milvus-host', default='milvus')
    p.add_argument('--milvus-port', default='19530')
    p.add_argument('--model', default='all-MiniLM-L6-v2')
    p.add_argument('--batch-size', type=int, default=32)
    p.add_argument('--max-chunks', type=int, default=0, help='If >0, limit number of chunks to process')
    args = p.parse_args()

    chunks_dir = Path(args.chunks_dir)
    docs = load_chunks(chunks_dir)
    if not docs:
        print('No chunks found in', chunks_dir)
        return

    if args.max_chunks and args.max_chunks > 0:
        docs = docs[: args.max_chunks]

    model = SentenceTransformer(args.model)
    dim = model.get_sentence_embedding_dimension()

    print(f"Connecting to Milvus at {args.milvus_host}:{args.milvus_port}")
    for attempt in range(1, 31):
        try:
            connections.connect(alias='default', host=args.milvus_host, port=args.milvus_port)
            print(f"Connected to Milvus (attempt {attempt})")
            break
        except Exception as e:
            print(f"Milvus connect attempt {attempt} failed: {e}")
            time.sleep(2)
    else:
        raise RuntimeError('Unable to connect to Milvus')

    collection = create_collection(args.collection, dim)

    ingest_run_id = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')

    total_inserted = 0
    try:
        for i in range(0, len(docs), args.batch_size):
            batch = docs[i:i+args.batch_size]
            texts = [d.get('content','') for d in batch]
            emb = model.encode(texts, convert_to_numpy=True)

            vectors = [vec.tolist() for vec in emb]
            sources = [d.get('source','') for d in batch]
            files = [d.get('file','') for d in batch]
            chunk_ids = [str(d.get('chunk_id','')) for d in batch]
            titles = [d.get('title','') for d in batch]
            contents = [d.get('content','')[:4000] for d in batch]
            content_hashes = [d.get('content_hash','') for d in batch]
            last_upds = [d.get('last_updated','') for d in batch]
            ingest_ids = [ingest_run_id for _ in batch]

            print(f'Inserting batch {i//args.batch_size + 1}: {len(vectors)} vectors')
            collection.insert([vectors, sources, files, chunk_ids, titles, contents, content_hashes, last_upds, ingest_ids])
            # flush per batch to ensure persistence and visibility to DataCoord
            try:
                collection.flush()
                print('Flushed batch to storage')
            except Exception as e:
                print('Flush failed for batch:', e)
            total_inserted += len(vectors)
            # attempt to report current count
            try:
                print('Current collection count (approx):', collection.num_entities)
            except Exception:
                print('Could not retrieve collection.num_entities after batch')

        if not collection.has_index():
            index_params = {'index_type': 'IVF_FLAT', 'params': {'nlist': 128}, 'metric_type': 'L2'}
            collection.create_index(field_name='embedding', index_params=index_params)
            print('Index created')

        collection.load()
        print('Load complete. Collection ready for search.')
        print('Total inserted (reported):', total_inserted)
        try:
            print('Final collection count:', collection.num_entities)
        except Exception:
            print('Could not retrieve final collection.num_entities')
    except Exception as e:
        print('Insert failed:', e)


if __name__ == '__main__':
    main()
