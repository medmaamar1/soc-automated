import requests
import urllib3
urllib3.disable_warnings()

try:
    r = requests.get('http://backend:8000/alerts', timeout=10)
    print(f'/alerts: {r.status_code}')
    print(f'Data: {r.text[:200]}')
except Exception as e:
    print(f'ERROR: {e}')