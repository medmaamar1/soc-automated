import requests
r = requests.get('http://backend:8000/api/wazuh/agents', timeout=10)
import json
data = r.json()
print(f"Agents count: {len(data)}")
for a in data:
    print(f"  - ID: {a.get('id')}, Name: {a.get('name')}, Status: {a.get('status')}")