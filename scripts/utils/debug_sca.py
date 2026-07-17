"""Debug sca summary."""
import requests, json

r = requests.get('http://localhost:8000/api/wazuh/agents', timeout=10)
agents = r.json()
print("Agents:", len(agents))
for a in agents:
    print(f"  {a.get('id')}: {a.get('name')}")

for agent in agents[:5]:
    aid = agent.get("id")
    if aid and aid != "000":
        print(f"\nFetching SCA for {aid}...")
        r2 = requests.get(f'http://localhost:8000/api/wazuh/sca/{aid}', timeout=10)
        print(f"  Status: {r2.status_code}")
        j = r2.json()
        items = j.get("affected_items", [])
        print(f"  Items: {len(items)}")
        if items:
            it = items[0]
            print(f"  Pass: {it.get('pass')}, Fail: {it.get('fail')}")