"""Test all Wazuh API endpoints in Docker backend."""
import os
import json
import requests
from base64 import b64encode

requests.packages.urllib3.disable_warnings()

WAZUH_HOST = "http://wazuh"
WAZUH_PORT = "55000"
WAZUH_USER = os.environ.get("WAZUH_USER", "wazuh-wui")
WAZUH_PASS = os.environ.get("WAZUH_PASS", "MyS3cr37P450r.*-")
WAZUH_INDEXER_HOST = "http://wazuh-indexer"
WAZUH_INDEXER_PORT = "9200"
WAZUH_INDEXER_USER = os.environ.get("WAZUH_INDEXER_USER", "admin")
WAZUH_INDEXER_PASS = os.environ.get("WAZUH_INDEXER_PASS", "SecretPassword")

BASE_URL = f"{WAZUH_HOST}:{WAZUH_PORT}"
INDEXER_URL = f"{WAZUH_INDEXER_HOST}:{WAZUH_INDEXER_PORT}"

def get_token():
    b64 = b64encode(f"{WAZUH_USER}:{WAZUH_PASS}".encode()).decode()
    resp = requests.get(f"{BASE_URL}/security/user/authenticate?raw=true",
        headers={"Authorization": f"Basic {b64}"}, verify=False, timeout=15)
    if resp.status_code == 200:
        return resp.text.strip()
    return None

print("="*80)
print("DOCKER BACKEND - WAZUH API TEST")
print("="*80)

token = get_token()
print(f"\n[1] Auth: {'SUCCESS' if token else 'FAILED'}")

if token:
    endpoints = [
        ("GET", "/agents"),
        ("GET", "/agents/000"),
        ("GET", "/syscheck/000"),
        ("GET", "/syscheck/001"),
        ("GET", "/rootcheck/001"),
        ("GET", "/vulnerability/001"),
        ("GET", "/sca/001"),
        ("GET", "/syscollector/001"),
        ("GET", "/syscollector/001/hardware"),
        ("GET", "/syscollector/001/os"),
        ("GET", "/syscollector/001/packages"),
        ("GET", "/syscollector/001/processes"),
        ("GET", "/manager/status"),
        ("GET", "/manager/info"),
        ("GET", "/manager/logs"),
        ("GET", "/cluster/nodes"),
        ("GET", "/cluster/health"),
        ("GET", "/security/rules"),
        ("GET", "/agents/001/configuration"),
        ("GET", "/agents/001/config"),
        ("GET", "/agents/001/group"),
    ]
    
    working = []
    for method, path in endpoints:
        try:
            resp = requests.get(f"{BASE_URL}{path}",
                headers={"Authorization": f"Bearer {token}"}, verify=False, timeout=15)
            has_data = resp.status_code == 200 and len(resp.text) > 10
            status = "[OK]" if has_data else "[EMPTY]"
            if has_data:
                working.append(path)
            print(f"{status} {method} {path}")
        except Exception as e:
            print(f"[ERR] {method} {path} - {e}")

print("\n" + "="*80)
print("INDEXER TEST")
print("="*80)

query = {"size": 5, "query": {"bool": {"filter": [{"range": {"rule.level": {"gte": 1}}}]}}}
try:
    resp = requests.post(f"{INDEXER_URL}/wazuh-alerts-*/_search",
        headers={"Content-Type": "application/json"},
        auth=(WAZUH_INDEXER_USER, WAZUH_INDEXER_PASS),
        json=query, verify=False, timeout=15)
    total = resp.json().get("hits", {}).get("total", {}).get("value", 0)
    print(f"[OK] Indexer alerts: {total} total")
except Exception as e:
    print(f"[ERR] Indexer: {e}")

print("\n" + "="*80)
print(f"Working: {len(working)} / {len(endpoints)} endpoints")
print("="*80)