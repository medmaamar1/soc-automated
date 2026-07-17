import os
import requests
from base64 import b64encode
import urllib3
import json

urllib3.disable_warnings()

# Configuration from .env
WAZUH_HOST = "https://192.168.5.111"
WAZUH_PORT = "55000"
WAZUH_USER = "wazuh-wui"
WAZUH_PASS = "MyS3cr37P450r.*-"

BASE_URL = f"{WAZUH_HOST}:{WAZUH_PORT}"

def get_token():
    print(f"Attempting to authenticate at {BASE_URL}...")
    b64 = b64encode(f"{WAZUH_USER}:{WAZUH_PASS}".encode()).decode()
    try:
        resp = requests.get(
            f"{BASE_URL}/security/user/authenticate?raw=true", 
            headers={"Authorization": f"Basic {b64}"}, 
            verify=False, 
            timeout=10
        )
        if resp.status_code == 200:
            print("Authentication: SUCCESS")
            return resp.text.strip()
        else:
            print(f"Authentication: FAILED with status {resp.status_code}")
            print(f"Response: {resp.text}")
            return None
    except Exception as e:
        print(f"Authentication: ERROR - {e}")
        return None

def check_endpoint(path, token):
    url = f"{BASE_URL}{path}"
    headers = {"Authorization": f"Bearer {token}"}
    print(f"Checking {path}...")
    try:
        resp = requests.get(url, headers=headers, verify=False, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            # Check if there is actual data (e.g., items in the list)
            item_count = 0
            if 'data' in data:
                if 'affected_items' in data['data']:
                    item_count = len(data['data']['affected_items'])
                elif 'items' in data['data']:
                    item_count = len(data['data']['items'])
                else:
                    item_count = 1 # Generic success
            
            print(f"  Result: SUCCESS ({item_count} items found)")
            return True
        else:
            print(f"  Result: FAILED (Status {resp.status_code})")
            return False
    except Exception as e:
        print(f"  Result: ERROR - {e}")
        return False

if __name__ == "__main__":
    token = get_token()
    if token:
        endpoints = [
            "/agents",
            "/manager/status",
            "/syscheck/000",
            "/security/rules?limit=1"
        ]
        for ep in endpoints:
            check_endpoint(ep, token)
    else:
        print("\nCould not connect to Wazuh. Please check if the IP 192.168.5.111 is reachable.")
