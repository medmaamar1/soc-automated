"""Test all Wazuh API endpoints independently and check for real data."""
import os
import json
import requests
from base64 import b64encode

requests.packages.urllib3.disable_warnings()

WAZUH_HOST = os.environ.get("WAZUH_HOST", "https://192.168.1.121")
WAZUH_PORT = os.environ.get("WAZUH_PORT", "55000")
WAZUH_USER = os.environ.get("WAZUH_USER", "wazuh-wui")
WAZUH_PASS = os.environ.get("WAZUH_PASS", "MyS3cr37P450r.*-")
WAZUH_INDEXER_HOST = os.environ.get("WAZUH_INDEXER_HOST", "https://192.168.1.121")
WAZUH_INDEXER_PORT = os.environ.get("WAZUH_INDEXER_PORT", "9200")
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

def check_endpoint(method, path, token, data=None, params=None):
    """Test an endpoint and return real data if any."""
    url = f"{BASE_URL}{path}"
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        if method == "GET":
            resp = requests.get(url, headers=headers, params=params, verify=False, timeout=15)
        elif method == "POST":
            resp = requests.post(url, headers=headers, json=data, verify=False, timeout=15)
        elif method == "PUT":
            resp = requests.put(url, headers=headers, json=data, verify=False, timeout=15)
        elif method == "DELETE":
            resp = requests.delete(url, headers=headers, params=params, verify=False, timeout=15)
        
        if resp.status_code == 200:
            try:
                json_data = resp.json()
                return json_data
            except:
                return resp.text
        else:
            return None
    except Exception as e:
        return None

def check_indexer(query):
    """Test Indexer API."""
    url = f"{INDEXER_URL}/wazuh-alerts-*/_search"
    auth = (WAZUH_INDEXER_USER, WAZUH_INDEXER_PASS)
    try:
        resp = requests.post(url, headers={"Content-Type": "application/json"}, 
            auth=auth, json=query, verify=False, timeout=15)
        if resp.status_code == 200:
            return resp.json()
        return None
    except:
        return None

print("="*80)
print("WAZUH API ENDPOINT TESTING")
print("="*80)

token = get_token()
print(f"\n[1] Authentication: {'SUCCESS' if token else 'FAILED'}\n")

if token:
    endpoints = [
        ("GET", "/agents", None),
        ("GET", "/agents/000", None),
        ("GET", "/agents/001", None),
        ("GET", "/syscheck/000", None),
        ("GET", "/syscheck/001", None),
        ("GET", "/rootcheck/001", None),
        ("GET", "/vulnerability/001", None),
        ("GET", "/sca/001", None),
        ("GET", "/syscollector/001", None),
        ("GET", "/syscollector/001/hardware", None),
        ("GET", "/syscollector/001/os", None),
        ("GET", "/syscollector/001/packages", None),
        ("GET", "/syscollector/001/processes", None),
        ("GET", "/manager/status", None),
        ("GET", "/manager/info", None),
        ("GET", "/manager/logs", None),
        ("PUT", "/manager/restart", {}),
        ("GET", "/cluster/nodes", None),
        ("GET", "/cluster/health", None),
        ("GET", "/security/rules", None),
        ("GET", "/agents/001/config/active", None),
        ("POST", "/active-response", {"command": "test"}),
    ]
    
    for i, (method, path, data) in enumerate(endpoints, 1):
        result = check_endpoint(method, path, token, data)
        has_data = False
        data_preview = ""
        
        if result is not None:
            if isinstance(result, dict):
                if "data" in result:
                    items = result.get("data", {}).get("affected_items", result.get("data", {}).get("total_affected_items", []))
                    if isinstance(items, list) and len(items) > 0:
                        has_data = True
                        data_preview = f"[{len(items)} items]"
                    elif isinstance(items, dict):
                        has_data = True
                        data_preview = f"[keys: {list(items.keys())[:5]}]"
                    else:
                        has_data = True
                        data_preview = str(items)[:100]
                elif "error" not in result:
                    has_data = True
                    data_preview = str(result)[:100]
            elif isinstance(result, str) and len(result) > 0:
                has_data = True
                data_preview = result[:100]
        
        status = "HAS DATA" if has_data else "EMPTY"
        print(f"[{i:02d}] {method:4s} {path:40s} -> {status:10s} {data_preview}")

print("\n" + "="*80)
print("WAZUH INDEXER TESTING")
print("="*80)

indexer_queries = [
    ("Basic search (last 24h)", {"size": 10, "query": {"bool": {"filter": [{"range": {"rule.level": {"gte": 1}}}]}}}),
    ("High severity only", {"size": 5, "query": {"bool": {"filter": [{"range": {"rule.level": {"gte": 10}}}]}}}),
    ("No query - all", {"size": 5, "query": {"match_all": {}}}),
]

for i, (name, query) in enumerate(indexer_queries, 1):
    result = check_indexer(query)
    has_data = False
    data_preview = ""
    
    if result is not None:
        hits = result.get("hits", {}).get("hits", [])
        total = result.get("hits", {}).get("total", {}).get("value", 0)
        if total > 0:
            has_data = True
            data_preview = f"[{total} total, {len(hits)} returned]"
        elif len(hits) > 0:
            has_data = True
            data_preview = f"[{len(hits)} hits]"
    
    status = "HAS DATA" if has_data else "EMPTY"
    print(f"[{i:02d}] Indexer {name:30s} -> {status:10s} {data_preview}")

print("\n" + "="*80)