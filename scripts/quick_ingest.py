#!/usr/bin/env python3
"""Quick ingest NVD data into Milvus with configurable embedding dimension."""
import os
import json
import hashlib
import argparse
from pathlib import Path

MILVUS_HOST = os.environ.get('MILVUS_HOST', 'localhost')
MILVUS_PORT = os.environ.get('MILVUS_PORT', '19530')
HF_TOKEN = os.environ.get('HF_TOKEN')
COLLECTION = 'nvd_cve'

from pymilvus import connections, Collection, CollectionSchema, FieldSchema, DataType, utility

def make_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()

def get_local_model(dim):
    from sentence_transformers import SentenceTransformer
    model_name = {
        384: 'sentence-transformers/all-MiniLM-L6-v2',
    }.get(dim)
    if not model_name:
        raise ValueError(f"No local model for dim={dim}")
    print(f"Loading local model: {model_name}")
    return SentenceTransformer(model_name)

def embed_hf_requests(texts, token):
    url = "https://api-inference.huggingface.co/pipeline/feature-extraction/Qwen/Qwen3-Embedding-8B"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(url, headers=headers, json={"inputs": texts, "truncate": 512}, timeout=120)
    resp.raise_for_status()
    return resp.json()

def embed_hf_client(texts, token):
    import numpy as np
    from huggingface_hub import InferenceClient
    client = InferenceClient(provider="scaleway", api_key=token)
    results = []
    for text in texts:
        emb = client.feature_extraction(text, model="Qwen/Qwen3-Embedding-8B")
        if isinstance(emb, np.ndarray):
            pooled = emb.mean(axis=0).tolist()
        else:
            pooled = emb
        results.append(pooled)
    return results

def main():
    parser = argparse.ArgumentParser(description="Ingest NVD data into Milvus")
    parser.add_argument('--dim', type=int, default=384, choices=[384, 4096],
                        help="Embedding dimension (384=local MiniLM, 4096=HF Qwen3-8B)")
    parser.add_argument('--data', type=str, default=None,
                        help="Path to NVD JSONL data file")
    parser.add_argument('--hf-mode', type=str, default='client', choices=['requests', 'client'],
                        help="HF API mode (only for dim=4096)")
    args = parser.parse_args()

    DIM = args.dim
    USE_HF = DIM != 384

    if USE_HF and not HF_TOKEN:
        print("HF_TOKEN environment variable required for dim=4096")
        return

    if args.data:
        data_file = Path(args.data)
    elif USE_HF:
        data_file = Path("/app/rag/external/cleaned/nvd_cleaned_20260302T151054Z.jsonl")
    else:
        data_file = Path("rag/external/cleaned/nvd_cleaned_20260302T151054Z.jsonl")

    print(f"Reading {data_file}")
    items = []
    with open(data_file) as f:
        for line in f:
            line = line.strip()
            if line:
                items.append(json.loads(line))

    print(f"Loaded {len(items)} items")

    connections.connect(host=MILVUS_HOST, port=MILVUS_PORT)

    if utility.has_collection(COLLECTION):
        utility.drop_collection(COLLECTION)
        print(f"Dropped old {COLLECTION}")

    fields = [
        FieldSchema(name="content_hash", dtype=DataType.VARCHAR, max_length=64, is_primary=True),
        FieldSchema(name="cve_id", dtype=DataType.VARCHAR, max_length=32),
        FieldSchema(name="description", dtype=DataType.VARCHAR, max_length=4096),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=DIM),
    ]
    schema = CollectionSchema(fields, description="NVD CVE")
    col = Collection(COLLECTION, schema)
    col.create_index("embedding", {"index_type": "IVF_FLAT", "metric_type": "L2", "params": {"nlist": 128, "dim": DIM}})

    texts = [f"{item['cve_id']}: {item.get('description', '')[:500]}" for item in items]

    if USE_HF:
        print(f"Getting embeddings from HF (Qwen3-Embedding-8B - {DIM} dims)...")
        batch_size = 10
        all_embeddings = []
        total_batches = (len(items) + batch_size - 1) // batch_size
        for i in range(0, len(items), batch_size):
            batch_texts = texts[i:i+batch_size]
            print(f"  Embedding batch {i//batch_size + 1}/{total_batches}")
            try:
                if args.hf_mode == 'requests':
                    import requests
                    emb = embed_hf_requests(batch_texts, HF_TOKEN)
                else:
                    emb = embed_hf_client(batch_texts, HF_TOKEN)
                if isinstance(emb, list):
                    all_embeddings.extend(emb)
                else:
                    all_embeddings.append(emb)
            except Exception as e:
                print(f"    Error: {e}")
                all_embeddings.extend([[0.0] * DIM] * len(batch_texts))
        embeddings = all_embeddings
    else:
        print("Loading sentence-transformers model...")
        model = get_local_model(DIM)
        print("Encoding embeddings...")
        embeddings = model.encode(texts, show_progress_bar=True, batch_size=100).tolist()

    print(f"Inserting {len(items)} vectors...")
    hashes = [i.get('content_hash') or make_hash(i['cve_id']) for i in items]
    cve_ids = [i['cve_id'] for i in items]
    descriptions = [i.get('description', '')[:4000] for i in items]

    col.insert([hashes, cve_ids, descriptions, embeddings])
    col.flush()

    print(f"Done! Collection {COLLECTION} has {col.num_entities} entities")

if __name__ == '__main__':
    main()
