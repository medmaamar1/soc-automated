"""Example: embed a query and search Milvus for nearest techniques."""
import argparse
from sentence_transformers import SentenceTransformer
from pymilvus import connections, Collection


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--query", required=True, help="Query text")
    p.add_argument("--model", default="all-MiniLM-L6-v2")
    p.add_argument("--milvus-host", default="milvus")
    p.add_argument("--milvus-port", default="19530")
    p.add_argument("--collection", default="mitre_techniques")
    p.add_argument("--top-k", type=int, default=5)
    args = p.parse_args()

    model = SentenceTransformer(args.model)
    qvec = model.encode([args.query], convert_to_numpy=True)[0].tolist()

    connections.connect(alias="default", host=args.milvus_host, port=args.milvus_port)
    coll = Collection(args.collection)
    coll.load()

    search_params = {"metric_type": "L2", "params": {"nprobe": 10}}
    # request stored fields in the search response using `output_fields`
    output_fields = ["attack_id", "name", "file", "tactics"]
    results = coll.search([qvec], "embedding", param=search_params, limit=args.top_k, expr=None, output_fields=output_fields)
    for res in results[0]:
        print(f"score={res.distance:.4f}, id={res.id}")
        # fields: attack_id, name, tactics, file
        print(res.entity.get("attack_id"), res.entity.get("name"), res.entity.get("file"), res.entity.get("tactics"))


if __name__ == "__main__":
    main()
