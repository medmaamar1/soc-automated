"""
test_wazuh_advanced.py
----------------------
Focused testing for Manager, Cluster, and Detailed Inventory endpoints.
"""
import sys
import os
import json
from dotenv import load_dotenv

# Path setup
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, base_dir)
load_dotenv(os.path.join(base_dir, "..", ".env"))

from integrations.wazuh_client import WazuhClient

def main():
    client = WazuhClient()
    print("=== Wazuh Advanced Features Integration Test ===\n")

    # 1. Manager Status
    print("[1] Manager Status:")
    status = client.get_manager_status()
    print(f"Services: {json.dumps(status, indent=2)}")

    # 2. Manager Info
    print("\n[2] Manager Info:")
    info = client.get_manager_info()
    print(f"Info: {json.dumps(info, indent=2)}")

    # 3. Cluster Nodes
    print("\n[3] Cluster Nodes:")
    nodes = client.get_cluster_nodes()
    print(f"Nodes: {json.dumps(nodes, indent=2)}")

    # 4. MITRE ATT&CK Info
    print("\n[4] MITRE Security Info:")
    mitre = client.get_mitre_info()
    print(f"MITRE Data Found: {len(mitre) > 0}")

    # 5. Detailed Inventory (Agent 000 or first available)
    agents = client.get_agents()
    if agents:
        agent_id = agents[0].get("id", "000")
        print(f"\n[5] Detailed Inventory for Agent {agent_id}:")
        
        print("--- Hardware ---")
        print(json.dumps(client.get_agent_hardware(agent_id), indent=2))
        
        print("--- OS ---")
        print(json.dumps(client.get_agent_os(agent_id), indent=2))
        
        print("--- Config ---")
        config = client.get_agent_config(agent_id)
        print(f"Config keys retrieved: {list(config.keys()) if isinstance(config, dict) else 'Error'}")
    else:
        print("\n[5] Detailed Inventory: Skipped (No agents found)")

    print("\n=== Test Complete ===")

if __name__ == "__main__":
    main()
