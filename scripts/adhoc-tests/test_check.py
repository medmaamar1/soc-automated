"""Check agent IDs."""
import requests, json

r = requests.get('http://localhost:8000/api/wazuh/agents', timeout=10)
agents = r.json()
print(f"Total agents: {len(agents)}")
for a in agents:
    print(f"  id={a.get('id')}, name={a.get('name')}, status={a.get('status')}")

r2 = requests.get('http://localhost:8000/api/wazuh/fim/policies', timeout=10)
print(f"\nfim/policies: {r2.status_code}")
j = r2.json()
if 'error' in j:
    print(f"  error: {j['error']}")
else:
    print(f"  total: {j.get('total_affected_items', 0)}")
    print(f"  keys: {list(j.keys())[:5]}")

r3 = requests.get('http://localhost:8000/api/wazuh/sca/summary', timeout=10)
print(f"\nsca/summary: {r3.status_code}")
j3 = r3.json()
print(f"  keys: {list(j3.keys())}")
print(f"  total checks: {j3.get('total', 0)}")
print(f"  passed: {j3.get('passed', 0)}")
print(f"  failed: {j3.get('failed', 0)}")
checks = j3.get('checks', [])
print(f"  checks returned: {len(checks)}")

r4 = requests.get('http://localhost:8000/api/wazuh/syscheck/001', timeout=10)
print(f"\nsyscheck/001: {r4.status_code}")
j4 = r4.json()
print(f"  items: {len(j4.get('items', []))}, total: {j4.get('total', 0)}")
if j4.get('items'):
    print(f"  sample: {json.dumps(j4['items'][0], indent=2)[:200]}")