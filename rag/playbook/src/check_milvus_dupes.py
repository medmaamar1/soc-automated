from pymilvus import connections, Collection, utility
from collections import defaultdict

HOST='127.0.0.1'
PORT='19530'
COL='playbooks'

connections.connect(alias='default', host=HOST, port=PORT)
print('Connected to Milvus at', HOST, PORT)
print('has_collection', utility.has_collection(COL))
if not utility.has_collection(COL):
    raise SystemExit('Collection not found')

coll = Collection(COL)

# Query all entities for content_hash and identifying fields
try:
    # use a true expression to return all rows
    rows = coll.query(expr='pk >= 0', output_fields=['content_hash','file','title','chunk_id','source','ingest_run_id'])
except Exception as e:
    print('Query failed:', e)
    raise

print('Total rows returned:', len(rows))
by_hash = defaultdict(list)
for r in rows:
    h = r.get('content_hash') or ''
    by_hash[h].append(r)

# Identify duplicates
dupes = {h: items for h, items in by_hash.items() if h and len(items) > 1}
print('Unique content_hashes:', len(by_hash))
print('Duplicate content_hash groups:', len(dupes))

for h, items in sorted(dupes.items(), key=lambda x: -len(x[1])):
    print('\nHASH:', h, 'COUNT:', len(items))
    for it in items:
        print(' -', it.get('source'), it.get('file'), it.get('title'), 'chunk:', it.get('chunk_id'), 'ingest:', it.get('ingest_run_id'))

# Also check for empty/blank hashes
empty = [r for r in rows if not r.get('content_hash')]
print('\nRows with empty content_hash:', len(empty))

print('\nDone')
