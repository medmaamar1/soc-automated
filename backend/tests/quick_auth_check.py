import os
import requests
import urllib3
from base64 import b64encode

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


# Use environment variables or Docker Compose defaults
host = os.environ.get("WAZUH_HOST", "wazuh")
port = os.environ.get("WAZUH_PORT", "55000")
user = os.environ.get("WAZUH_USER", "wazuh-wui")
pw   = os.environ.get("WAZUH_PASS", "MyS3cr37P450r.*-")

if host.startswith("http://") or host.startswith("https://"):
    base_url = f"{host}:{port}"
else:
    base_url = f"https://{host}:{port}"

url = f"{base_url}/security/user/authenticate?raw=true"

url = f"https://{host}:{port}/security/user/authenticate?raw=true"
auth = b64encode(f"{user}:{pw}".encode()).decode()

print(f"Testing connection to {url}...")
try:
    resp = requests.get(url, headers={"Authorization": f"Basic {auth}"}, verify=False, timeout=10)
    print(f"Status: {resp.status_code}")
    if resp.status_code == 200:
        print("SUCCESS! Token received:")
        print(resp.text[:50] + "...")
    else:
        print(f"FAILED: {resp.text}")
except Exception as e:
    print(f"ERROR: {e}")
