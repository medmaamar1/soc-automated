from pymilvus import MilvusClient
c = MilvusClient(uri='http://milvus:19530')
r = c.query(collection_name='mitre_attack', filter='attack_id != ""', output_fields=['attack_id'], limit=5)
print('mitre_attack results:', len(r))
for item in r:
    print(' ', item)
