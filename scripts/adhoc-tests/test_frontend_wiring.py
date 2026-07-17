"""Test all frontend-facing API endpoints for real data."""
import os
import json
import requests

requests.packages.urllib3.disable_warnings()

BACKEND_URL = os.environ.get("BACKEND_URL", "http://localhost:8000")

def test_endpoint(path, method="GET", data=None):
    """Test a frontend-facing endpoint."""
    url = f"{BACKEND_URL}{path}"
    try:
        if method == "GET":
            resp = requests.get(url, timeout=10)
        elif method == "POST":
            resp = requests.post(url, json=data, timeout=10)
        
        if resp.status_code in [200, 201]:
            try:
                return resp.json()
            except:
                return resp.text
        return None
    except Exception as e:
        return str(e)

print("="*80)
print("FRONTEND API WIRING TEST")
print("="*80)

endpoints = [
    ("/api/health", "GET", None),
    ("/api/wazuh/agents", "GET", None),
    ("/api/wazuh/alerts?limit=10", "GET", None),
    ("/api/wazuh/stats?time_range=24h", "GET", None),
    ("/api/wazuh/manager/status", "GET", None),
    ("/api/wazuh/manager/info", "GET", None),
    ("/api/wazuh/manager/logs", "GET", None),
    ("/api/wazuh/syscheck/001", "GET", None),
    ("/api/wazuh/rootcheck/001", "GET", None),
    ("/api/wazuh/vulnerability/001", "GET", None),
    ("/api/wazuh/sca/001", "GET", None),
    ("/api/wazuh/syscollector/001", "GET", None),
    ("/api/wazuh/agents/001/hardware", "GET", None),
    ("/api/wazuh/agents/001/os", "GET", None),
    ("/api/wazuh/agents/001/packages?limit=5", "GET", None),
    ("/api/wazuh/agents/001/processes", "GET", None),
    ("/api/wazuh/agents/001/config", "GET", None),
    ("/api/wazuh/security/mitre", "GET", None),
    ("/api/wazuh/fim/policies", "GET", None),
    ("/api/wazuh/fim/baseline", "POST", {"agent_id": "001"}),
    ("/api/wazuh/mitre/stats", "GET", None),
    ("/api/wazuh/mitre/tactics", "GET", None),
    ("/api/wazuh/mitre/alerts?limit=10", "GET", None),
    ("/api/wazuh/rules", "GET", None),
    ("/api/wazuh/rules/test", "POST", {"log_sample": "test ssh failed", "ruleset": "ossec"}),
    ("/api/wazuh/rules/info", "GET", None),
    ("/api/incidents", "GET", None),
    ("/api/incidents/a1b2c3d4", "GET", None),
    ("/api/incidents/a1b2c3d4/feedback", "POST", {"type": "up", "comment": "test"}),
    ("/api/logs", "GET", None),
    ("/api/logs/stats", "GET", None),
    ("/api/users", "GET", None),
    ("/api/users/stats", "GET", None),
    ("/api/stats/trends?time_range=24h", "GET", None),
    ("/api/predict", "POST", {"features": [0.1, 0.2, 0.3, 0.4]}),
    ("/api/audit/logs", "GET", None),
]

wired_endpoints = []
unwired_endpoints = []

for path, method, data in endpoints:
    result = test_endpoint(path, method, data)
    
    has_data = False
    data_preview = ""
    
    if result is not None and not isinstance(result, str):
        if isinstance(result, dict):
            if result.get("error"):
                data_preview = f"Error: {result.get('error')}"
            elif "data" in result:
                items = result.get("data", {})
                if isinstance(items, list) and len(items) > 0:
                    has_data = True
                    data_preview = f"[{len(items)} items]"
                elif isinstance(items, dict) and len(items) > 0:
                    has_data = True
                    data_preview = f"[{list(items.keys())[:3]}]"
            elif "affected_items" in result:
                items = result.get("affected_items", [])
                if len(items) > 0:
                    has_data = True
                    data_preview = f"[{len(items)} items]"
                elif len(items) == 0:
                    has_data = True
                    data_preview = "[empty list]"
            elif "total_affected_items" in result:
                has_data = True
                data_preview = f"[{result.get('total_affected_items')} total]"
            elif any(k in result for k in ["kpis", "severity_distribution", "top_rules", "total_alerts", "total_count", "active_users"]):
                has_data = True
                data_preview = str(result)[:80]
            elif any(k in result for k in ["message", "reply"]):
                has_data = True
                data_preview = str(result)[:50]
            elif len(result) > 0:
                has_data = True
                data_preview = str(result)[:50]
        elif isinstance(result, list):
            has_data = True
            data_preview = f"[{len(result)} items]"
    elif isinstance(result, str):
        has_data = len(result) > 0
        data_preview = result[:50]
    
    status = "[OK]" if has_data else "[EMPTY]"
    print(f"{status:12s} {method:4s} {path:45s} {data_preview}")
    
    if has_data:
        wired_endpoints.append(path)
    else:
        unwired_endpoints.append(path)

print("\n" + "="*80)
print("SUMMARY")
print("="*80)
print(f"✅ Working endpoints: {len(wired_endpoints)}")
print(f"❌ Empty/Broken: {len(unwired_endpoints)}")
print("\nUnwired/Empty endpoints:")
for path in unwired_endpoints:
    print(f"  - {path}")