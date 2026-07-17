import requests
tests = [
    'http://frontend:3000/api/wazuh/agents',
    'http://backend:8000/api/wazuh/agents',
]
for url in tests:
    try:
        r = requests.get(url, timeout=5)
        print(f"{url.split('/')[-1]}: {r.status_code}")
        if r.status_code == 200:
            data = r.json()
            print(f"  Agents: {len(data)}")
    except Exception as e:
        print(f"ERROR: {e}")