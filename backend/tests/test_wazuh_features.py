"""
test_wazuh_features.py
----------------------
Test all new Wazuh feature endpoints for live data.
"""
import sys
import os
import json
from dotenv import load_dotenv

# Load .env from project root
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env_path = os.path.join(base_dir, "..", ".env")
load_dotenv(env_path)

# Ensure backend directory is in path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from integrations.wazuh_client import WazuhClient

client = WazuhClient()

print("[1] Agents:")
agents = client.get_agents()
print(json.dumps(agents[:2], indent=2))
if not agents:
    print("❌ No agents found!")
else:
    cap_map = client.build_agent_capability_map()
    # Find the first agent that supports at least one feature
    for agent in agents:
        agent_id = agent.get("id")
        print(f"\n---\nTesting agent_id: {agent_id}")
        # Syscheck
        if client.agent_supports(agent_id, "syscheck", cap_map):
            print("[2] Syscheck:")
            print(json.dumps(client.get_syscheck(agent_id), indent=2))
        else:
            print("[2] Syscheck: Skipped (not supported)")
        # Rootcheck
        if client.agent_supports(agent_id, "rootcheck", cap_map):
            print("[3] Rootcheck:")
            print(json.dumps(client.get_rootcheck(agent_id), indent=2))
        else:
            print("[3] Rootcheck: Skipped (not supported)")
        # Vulnerability
        if client.agent_supports(agent_id, "vulnerability", cap_map):
            print("[4] Vulnerability:")
            print(json.dumps(client.get_vulnerability(agent_id, cap_map), indent=2))
        else:
            print("[4] Vulnerability: Skipped (not supported)")
        # SCA
        if client.agent_supports(agent_id, "sca", cap_map):
            print("[5] SCA:")
            print(json.dumps(client.get_sca(agent_id), indent=2))
        else:
            print("[5] SCA: Skipped (not supported)")
        # Syscollector
        if client.agent_supports(agent_id, "syscollector", cap_map):
            print("[6] Syscollector:")
            print(json.dumps(client.get_syscollector(agent_id, cap_map), indent=2))
        else:
            print("[6] Syscollector: Skipped (not supported)")
        # Active Response (noop)
        print("[7] Active Response (noop):")
        print(json.dumps(client.run_active_response(agent_id, "restart-wazuh"), indent=2))
        # Only test the first valid agent for brevity
        break
