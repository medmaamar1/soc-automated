from pymilvus import MilvusClient

c = MilvusClient(uri='http://milvus:19530')
print('nvd_cve desc:', c.describe_collection('nvd_cve'))
print('mitre_attack desc:', c.describe_collection('mitre_attack'))

# Try query with proper filter
r = c.query(collection_name='nvd_cve', filter='cve_id != ""', output_fields=['cve_id'], limit=2)
print('query result count:', len(r))
for item in r:
    print(' ', item)

# Try get
r = c.get(collection_name='nvd_cve', ids=[0], output_fields=['cve_id', 'description'])
print('get result:', r)
