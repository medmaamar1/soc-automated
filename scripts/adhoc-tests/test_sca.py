"""Check SCA data."""
import requests, json

r = requests.get('http://localhost:8000/api/wazuh/sca/001', timeout=10)
j = r.json()
print('keys:', list(j.keys()))
items = j.get('affected_items', [])
print('SCA items:', len(items))
if items:
    print('\nFirst item:')
    for k, v in items[0].items():
        print(f'  {k}: {v}')
    print('\nAll item keys:', list(items[0].keys()))