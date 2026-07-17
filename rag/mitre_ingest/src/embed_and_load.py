"""Compute embeddings for technique documents and load them into Milvus."""
import argparse
import json
import time
from pathlib import Path
from sentence_transformers import SentenceTransformer
from pymilvus import (
    connections,
    FieldSchema,
    CollectionSchema,
    DataType,
    Collection,
    utility,
    Index,
)


def load_documents(input_dir: Path):
    docs = []
    for p in sorted(input_dir.glob("*.json")):
        try:
            with open(p, "r", encoding="utf-8") as f:
                obj = json.load(f)
        except Exception:
            continue
        # support files that contain a single object or a list of objects
        if isinstance(obj, dict):
            obj["_file"] = p.name
            docs.append(obj)
        elif isinstance(obj, list):
            for idx, item in enumerate(obj):
                if not isinstance(item, dict):
                    continue
                item["_file"] = f"{p.name}#{idx}"
                docs.append(item)
        else:
            # skip unknown types
            continue
    return docs


def create_collection(collection_name: str, dim: int):
    if utility.has_collection(collection_name):
        print(f"Collection {collection_name} exists")
        return Collection(collection_name)

    fields = [
        FieldSchema(name="pk", dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=dim),
        FieldSchema(name="attack_id", dtype=DataType.VARCHAR, max_length=64),
        FieldSchema(name="name", dtype=DataType.VARCHAR, max_length=512),
        FieldSchema(name="tactics", dtype=DataType.VARCHAR, max_length=512),
        FieldSchema(name="file", dtype=DataType.VARCHAR, max_length=256),
    ]

    schema = CollectionSchema(fields, description="MITRE ATT&CK techniques collection")
    collection = Collection(name=collection_name, schema=schema)
    return collection


def main():
    p = argparse.ArgumentParser(description="Embed technique docs and load into Milvus")
    p.add_argument("--input-dir", default="data/techniques", help="Directory with technique JSON files")
    p.add_argument("--model", default="all-MiniLM-L6-v2", help="SentenceTransformers model")
    p.add_argument("--milvus-host", default="milvus", help="Milvus host")
    p.add_argument("--milvus-port", default="19530", help="Milvus port")
    p.add_argument("--collection", default="mitre_techniques", help="Milvus collection name")
    p.add_argument("--batch-size", type=int, default=64, help="Embedding batch size")
    args = p.parse_args()

    input_dir = Path(args.input_dir)
    docs = load_documents(input_dir)
    if not docs:
        print("No documents found in", input_dir)
        return

    model = SentenceTransformer(args.model)
    dim = model.get_sentence_embedding_dimension()

    print(f"Connecting to Milvus at {args.milvus_host}:{args.milvus_port}")
    # retry connecting to Milvus while it finishes startup
    max_attempts = 60
    for attempt in range(1, max_attempts + 1):
        try:
            connections.connect(alias="default", host=args.milvus_host, port=args.milvus_port)
            print(f"Connected to Milvus (attempt {attempt})")
            break
        except Exception as e:
            print(f"Milvus connect attempt {attempt}/{max_attempts} failed: {e}")
            time.sleep(2)
    else:
        raise RuntimeError(f"Unable to connect to Milvus at {args.milvus_host}:{args.milvus_port} after {max_attempts} attempts")

    collection = create_collection(args.collection, dim)

    # prepare data columns
    vectors = []
    attack_ids = []
    names = []
    tactics = []
    files = []

    texts = [d.get("description") or d.get("name") or "" for d in docs]

    for i in range(0, len(texts), args.batch_size):
        batch_texts = texts[i : i + args.batch_size]
        emb = model.encode(batch_texts, show_progress_bar=False, convert_to_numpy=True)
        for j, vec in enumerate(emb):
            idx = i + j
            d = docs[idx]
            vectors.append(vec.tolist())
            attack_ids.append(d.get("attack_id") or "")
            names.append(d.get("name") or "")
            tactics.append(",".join(d.get("tactics") or []))
            files.append(d.get("_file") or "")

    print(f"Inserting {len(vectors)} vectors into collection {args.collection}")
    collection.insert([vectors, attack_ids, names, tactics, files])

    # create an index on the vector field if not exists
    idx_name = "ivf_flat_idx"
    if not collection.has_index():
        index_params = {"index_type": "IVF_FLAT", "params": {"nlist": 128}, "metric_type": "L2"}
        collection.create_index(field_name="embedding", index_params=index_params)
        print("Index created")

    collection.load()
    print("Load complete. Collection ready for search.")


if __name__ == "__main__":
    main()
