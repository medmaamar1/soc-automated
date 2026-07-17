import requests
import urllib3
urllib3.disable_warnings()

tests = [
    ('No auth', 'http://wazuh:55000/'),
]

for name, url in tests:
    try:
        r = requests.get(url, timeout=5, verify=False)
        print(f'{name}: {r.status_code}')
        print(f'  Response: {r.text[:200]}')
    except Exception as e:
        print(f'{name}: ERROR - {e}')