import json, os
from pymilvus import MilvusClient

c = MilvusClient(uri='http://milvus:19530')

cves = c.query(collection_name='nvd_cve', filter='cve_id != ""', output_fields=['cve_id', 'description', 'content_hash'], limit=10000)
print(f'CVEs: {len(cves)}')

with open('/tmp/cves.json', 'w') as f:
    json.dump(cves, f)

techniques = c.query(collection_name='mitre_attack', filter='attack_id != ""', output_fields=['attack_id', 'name', 'tactics'], limit=10000)
print(f'Techniques: {len(techniques)}')

with open('/tmp/techniques.json', 'w') as f:
    json.dump(techniques, f)

print('Done dumping')
