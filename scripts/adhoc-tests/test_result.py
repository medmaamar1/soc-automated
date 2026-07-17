import requests
import urllib3
urllib3.disable_warnings()

endpoints = [
    "http://backend:8000/api/wazuh/agents",
    "http://backend:8000/api/wazuh/alerts",
    "http://backend:8000/api/wazuh/manager/info",
    "http://backend:8000/api/health",
]

for ep in endpoints:
    name = ep.split("/")[-1]
    try:
        r = requests.get(ep, timeout=10)
        has_data = r.status_code == 200 and len(r.text) > 20
        print(f"{name}: data={has_data}, status={r.status_code}")
        if has_data:
            print(f"  Sample: {r.text[:150]}")
    except Exception as e:
        print(f"{name}: ERROR")