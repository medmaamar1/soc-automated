import sys, time
print('start')
sys.stdout.flush()
from pymilvus import MilvusClient
print('imported MilvusClient')
sys.stdout.flush()
c = MilvusClient(uri='http://milvus:19530')
print('connected to Milvus')
sys.stdout.flush()
r = c.query(collection_name='nvd_cve', filter='cve_id != ""', output_fields=['cve_id'], limit=2)
print('queried', len(r))
sys.stdout.flush()
print(r)
