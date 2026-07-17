import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Various Wazuh endpoint combinations
tests = [
    # Different auth approaches
    ('Basic auth', 'http://wazuh:55000/api/vol7/agents', ('wazuh-wui', 'MyS3cr37P450r.*-')),
    ('No auth', 'http://wazuh:55000/api/vol7/agents', None),
    ('Bearer wazuh-wui', 'http://wazuh:55000/api/vol7/agents', 'Bearer wazuh-wui'),
    # Different versions
    ('v4.7 agents', 'http://wazuh:55000/api/v4.7/agents?limit=1', ('wazuh-wui', 'MyS3cr37P450r.*-')),
    ('v4.6 agents', 'http://wazuh:55000/api/v4.6/agents?limit=1', ('wazuh-wui', 'MyS3cr37P450r.*-')),
    # Try HTTPS
    ('HTTPS basic', 'https://wazuh:55000/api/vol7/agents', ('wazuh-wui', 'MyS3cr37P450r.*-')),
    # Localhost (outside container)
    ('localhost http', 'http://localhost:55000/api/vol7/agents', ('wazuh-wui', 'MyS3cr37P450r.*-')),
    ('localhost https', 'https://localhost:55000/api/vol7/agents', ('wazuh-wui', 'MyS3cr37P450r.*-')),
]

for name, url, auth in tests:
    try:
        if auth and isinstance(auth, tuple):
            r = requests.get(url, auth=auth, timeout=5, verify=False)
        elif auth:
            r = requests.get(url, headers={'Authorization': auth}, timeout=5, verify=False)
        else:
            r = requests.get(url, timeout=5, verify=False)
        
        has_data = r.status_code == 200 and len(r.text) > 10
        print(f'{name}: data={has_data}, status={r.status_code}')
        if has_data:
            print(f'  Sample: {r.text[:100]}')
    except Exception as e:
        err = str(e)[:50]
        print(f'{name}: ERROR - {err}')