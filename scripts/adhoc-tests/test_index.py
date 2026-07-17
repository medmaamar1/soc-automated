import requests
import urllib3
urllib3.disable_warnings()

r = requests.get('https://wazuh-indexer:9200/', verify=False, auth=('admin', 'SecretPassword'))
print(f'Indexer: {r.status_code}')
print(f'Response: {r.text[:200]}')