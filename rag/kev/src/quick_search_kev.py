import argparse
from pathlib import Path
import yaml
from sentence_transformers import SentenceTransformer
from pymilvus import connections, Collection, utility

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "config.yaml"


def load_config(path: Path):
    if not path.exists():
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f) or {}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--query', default='ransomware')
    p.add_argument('--topk', type=int, default=5)
    p.add_argument('--config', default=str(DEFAULT_CONFIG))
    args = p.parse_args()

    cfg = load_config(Path(args.config))
    milvus = cfg.get('milvus', {})
    host = milvus.get('host', '127.0.0.1')
    port = str(milvus.get('port', 19530))
    collection_name = milvus.get('collection', 'kev')

    print('Connecting to Milvus at', host, port)
    connections.connect(alias='default', host=host, port=port)
    if not utility.has_collection(collection_name):
        print('Collection not found:', collection_name)
        return

    coll = Collection(collection_name)

    model_name = cfg.get('model', 'all-MiniLM-L6-v2')
    model = SentenceTransformer(model_name)
    q_emb = model.encode([args.query], convert_to_numpy=True)[0].tolist()

    search_params = {'metric_type': 'L2', 'params': {'nprobe': 10}}
    results = coll.search([q_emb], 'embedding', param=search_params, limit=args.topk,
                          output_fields=['cveID','vendor','product','requiredAction','description'])

    print(f"Query: {args.query} — Top {args.topk} results:")
    if not results:
        print('No results')
        return
    for hit in results[0]:
        print('---')
        print('score:', getattr(hit, 'distance', None))
        ent = hit.entity
        print('cveID:', ent.get('cveID'))
        print('vendor:', ent.get('vendor'))
        print('product:', ent.get('product'))
        print('requiredAction:', ent.get('requiredAction'))
        desc = ent.get('description') or ''
        print('snippet:', desc[:300].replace('\n',' '))


if __name__ == '__main__':
    main()
