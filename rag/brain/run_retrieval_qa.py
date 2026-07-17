import argparse
from rag.brain.chains import retrieval_qa


parser = argparse.ArgumentParser()
parser.add_argument('query')
parser.add_argument('--collection', default='mitre_techniques')
parser.add_argument('--top_k', type=int, default=5)
args = parser.parse_args()

resp = retrieval_qa(args.query, collection=args.collection, top_k=args.top_k)
print(resp)
