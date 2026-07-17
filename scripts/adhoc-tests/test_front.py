import requests
for url in ['http://frontend:3000/api/wazuh/agents', 'http://backend:8000/api/wazuh/agents']:
    try:
        r = requests.get(url, timeout=5)
        print(f"{url}: {r.status_code}")
    except Exception as e:
        print(f"{url}: ERROR - {e}")