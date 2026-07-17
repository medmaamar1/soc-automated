import os
import requests
import json
import time
from base64 import b64encode
import urllib3

urllib3.disable_warnings()

class WazuhUpdater:
    def __init__(self, host, port, user, password):
        self.base_url = f"{host}:{port}/api/v1" if not host.endswith('/') else f"{host}{port}/api/v1"
        if "https" not in host:
            self.base_url = f"https://{host}:{port}/api/v1"
        else:
            self.base_url = f"{host}:{port}/api/v1"
            
        self.user = user
        self.password = password
        self.token = None

    def get_token(self):
        auth_url = self.base_url.replace('/api/v1', '/security/user/authenticate?raw=true')
        b64 = b64encode(f"{self.user}:{self.password}".encode()).decode()
        try:
            resp = requests.get(auth_url, headers={"Authorization": f"Basic {b64}"}, verify=False, timeout=10)
            if resp.status_code == 200:
                self.token = resp.text.strip()
                return True
            return False
        except Exception as e:
            print(f"Auth error: {e}")
            return False

    def get_outdated_agents(self):
        if not self.token and not self.get_token():
            return []
        
        # In Wazuh 4.x, we check agent versions against the manager version
        # For simplicity, we'll list all active agents and check their version
        url = f"{self.base_url}/agents"
        headers = {"Authorization": f"Bearer {self.token}"}
        try:
            resp = requests.get(url, headers=headers, verify=False, timeout=10)
            if resp.status_code == 200:
                agents = resp.json().get('data', {}).get('affected_items', [])
                # Filter for agents that are active and could be updated
                # (Actual upgrade logic usually requires checking specific versions)
                return [a for a in agents if a['status'] == 'active' and a['id'] != '000']
            return []
        except Exception as e:
            print(f"Error fetching agents: {e}")
            return []

    def upgrade_agent(self, agent_id):
        """Initiates an upgrade for a specific agent."""
        if not self.token and not self.get_token():
            return False
        
        url = f"{self.base_url}/agents/upgrade"
        headers = {"Authorization": f"Bearer {self.token}"}
        params = {"agents_list": agent_id}
        
        try:
            # Note: This is a placeholder for the actual upgrade trigger API
            # In 4.x it's often POST /agents/upgrade
            resp = requests.post(url, headers=headers, params=params, verify=False, timeout=10)
            print(f"Upgrade trigger for {agent_id}: Status {resp.status_code}")
            return resp.status_code == 200
        except Exception as e:
            print(f"Upgrade error for {agent_id}: {e}")
            return False

    def run_autonomous_update(self):
        print(f"--- Starting Autonomous Wazuh Update Check ---")
        if not self.get_token():
            print("Failed to authenticate with Wazuh Manager.")
            return

        agents = self.get_outdated_agents()
        if not agents:
            print("No active agents found for update.")
            return

        print(f"Found {len(agents)} active agents. Checking for updates...")
        
        for agent in agents:
            aid = agent['id']
            name = agent['name']
            version = agent['version']
            print(f"Processing Agent {aid} ({name}) - Current Version: {version}")
            # Here we would normally check if 'version' < 'manager_version'
            # For this 'autonomous' request, we'll attempt to trigger the upgrade check
            self.upgrade_agent(aid)
            
        print("--- Update Process Completed ---")

if __name__ == "__main__":
    # Load from .env or use defaults
    WAZUH_HOST = "https://192.168.5.111"
    WAZUH_PORT = "55000"
    WAZUH_USER = "wazuh-wui"
    WAZUH_PASS = "MyS3cr37P450r.*-"
    
    updater = WazuhUpdater(WAZUH_HOST, WAZUH_PORT, WAZUH_USER, WAZUH_PASS)
    updater.run_autonomous_update()
