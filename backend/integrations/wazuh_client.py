"""
wazuh_client.py
-----------------
Interface with the Wazuh Manager & Indexer REST APIs.

In Wazuh 4.x, the Manager API (port 55000) is used for configuration and
node management, while the Indexer API (port 9200) is used for retrieving
security alerts stored in the Wazuh Indexer (OpenSearch-based).

Environment Variables:
  WAZUH_HOST     Base URL of the Wazuh Manager (e.g. https://192.168.1.5)
  WAZUH_PORT     Manager API port, default 55000
  WAZUH_INDEXER_PORT  Indexer API port, default 9200
  WAZUH_USER     API username (e.g. wazuh-wui or admin)
  WAZUH_PASS     API password
"""

import os
import time
import json
import requests
from base64 import b64encode
from datetime import datetime, timezone, timedelta

import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class WazuhClient:
    def get_fim_policies(self, agent_id: str | None = None) -> dict:
        """Get FIM (syscheck) policy for all agents or a specific agent."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            agents = self.get_agents()
            if not agents:
                return {"error": "no agents found"}
            if agent_id:
                aid = agent_id
            else:
                for a in agents:
                    if a.get("id") and a.get("id") != "000":
                        aid = a["id"]
                        break
                else:
                    aid = None
            if aid:
                resp = requests.get(f"{self.manager_url}/syscheck/{aid}", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
                if resp.status_code == 200:
                    return resp.json().get("data", {})
            resp = requests.get(f"{self.manager_url}/syscheck", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            if resp.status_code == 200:
                return resp.json().get("data", {})
            return {"error": "FIM policies not available for this agent"}
        except Exception as exc:
            print(f"[WazuhClient] get_fim_policies error: {exc}")
            return {"error": str(exc)}

    def request_fim_baseline(self, agent_id: str) -> dict:
        """Request a new FIM baseline scan for an agent."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            url = f"{self.manager_url}/syscheck/{agent_id}/baseline"
            resp = requests.post(url, headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            print(f"[WazuhClient] request_fim_baseline error: {exc}")
            return {"error": str(exc)}
    def build_agent_capability_map(self) -> dict:
        """
        Build a capability map for all agents, indicating which endpoints are likely supported.
        Uses agent metadata (status, os, version, etc) to infer support for syscollector, vulnerability, etc.
        Returns: {agent_id: {"syscollector": bool, "vulnerability": bool, ...}}
        """
        agents = self.get_agents()
        cap_map = {}
        for agent in agents:
            agent_id = agent.get("id")
            status = agent.get("status", "")
            os_name = (agent.get("os", {}) or {}).get("name", "").lower()
            os_platform = (agent.get("os", {}) or {}).get("platform", "").lower()
            # Only active agents are considered for most data endpoints
            is_active = status == "active"
            # Syscollector: present on most Linux/Windows agents, not on manager (000)
            syscollector = is_active and agent_id != "000" and (os_platform in ["linux", "windows"] or os_name in ["windows", "ubuntu", "debian", "centos", "redhat", "rhel"])
            # Vulnerability: typically only for Linux agents with vuln detection enabled
            vulnerability = is_active and agent_id != "000" and os_platform in ["linux", "ubuntu", "debian", "centos", "redhat", "rhel"]
            # SCA: present on most agents except manager
            sca = is_active and agent_id != "000"
            # Syscheck/Rootcheck: present on all except manager
            syscheck = is_active and agent_id != "000"
            rootcheck = is_active and agent_id != "000"
            cap_map[agent_id] = {
                "syscollector": syscollector,
                "vulnerability": vulnerability,
                "sca": sca,
                "syscheck": syscheck,
                "rootcheck": rootcheck,
            }
        return cap_map

    def agent_supports(self, agent_id: str, feature: str, cap_map: dict = None) -> bool:
        """
        Check if an agent supports a given feature (syscollector, vulnerability, etc) using the capability map.
        """
        if cap_map is None:
            cap_map = self.build_agent_capability_map()
        return cap_map.get(agent_id, {}).get(feature, False)
    """
    Authenticates with the Wazuh Manager & Indexer to retrieve security alerts.

    Wazuh 4.x Architecture:
      - Manager API (55000): Authentication (JWT) and management.
      - Indexer API (9200):  Historical security alerts (OpenSearch / _search).
    """

    TOKEN_TTL_SEC = 840  # Refresh 1 minute before the Wazuh default 900-s expiry

    def __init__(self):
        self.host         = os.environ.get("WAZUH_HOST", "https://wazuh")
        self.manager_port = os.environ.get("WAZUH_PORT", "55000")
        self.indexer_host = os.environ.get("WAZUH_INDEXER_HOST", "wazuh-indexer")
        self.indexer_port = os.environ.get("WAZUH_INDEXER_PORT", "9200")
        self.user         = os.environ.get("WAZUH_USER", "wazuh-wui")
        self.password     = os.environ.get("WAZUH_PASS", "wazuh-wui")

        # Specific credentials for Indexer
        self.indexer_user = os.environ.get("WAZUH_INDEXER_USER", "admin")
        self.indexer_pass = os.environ.get("WAZUH_INDEXER_PASS", "SecretPassword")
        
        # Base URLs for the two separate APIs
        self.manager_url  = f"{self.host.rstrip('/')}:{self.manager_port}"
        self.indexer_url  = f"https://{self.indexer_host}:{self.indexer_port}"
        
        self._token: str | None = None
        self._token_expiry: float = 0.0

    # ------------------------------------------------------------------
    # Authentication (Manager API)
    # ------------------------------------------------------------------

    def authenticate(self) -> bool:
        """
        Obtain a JWT from the Wazuh Manager using Basic Auth.
        """
        url = f"{self.manager_url}/security/user/authenticate?raw=true"
        # We also support indexer authentication; if indexer requires different 
        # credentials, those could be added later.
        b64 = b64encode(f"{self.user}:{self.password}".encode()).decode()
        headers = {
            "Authorization": f"Basic {b64}",
            "Content-Type":  "application/json",
        }
        try:
            resp = requests.get(url, headers=headers, verify=False, timeout=2)
            resp.raise_for_status()
            token = resp.text.strip()
            if not token:
                print("[WazuhClient] Empty token received.")
                return False
            self._token        = token
            self._token_expiry = time.time() + self.TOKEN_TTL_SEC
            print(f"[WazuhClient] Authenticated at {datetime.now().isoformat()}")
            return True
        except Exception as exc:
            print(f"[WazuhClient] Auth error: {exc}")
            return False

    def _ensure_token(self) -> bool:
        if not self._token or time.time() >= self._token_expiry:
            return self.authenticate()
        return True

    # ------------------------------------------------------------------
    # Alert retrieval (Indexer API)
    # ------------------------------------------------------------------

    def get_alerts(
        self,
        limit: int = 50,
        min_level: int = 3,
        time_range: str = "24h",
    ) -> list[dict]:
        """
        Fetch security alerts from the Wazuh Indexer (Wazuh 4.x).

        Args:
            limit:      Maximum number of alerts to retrieve per call.
            min_level:  Minimum Wazuh rule severity level (1–15).
            time_range: "1h" | "24h" | "7d" | "30d".

        Returns:
            List of alert dicts (Wazuh schema), or mock alerts.
        """
        # Load Delta
        delta_map = {"1h": timedelta(hours=1), "24h": timedelta(hours=24),
                     "7d": timedelta(days=7), "30d": timedelta(days=30)}
        since = datetime.now(timezone.utc) - delta_map.get(time_range, timedelta(hours=24))
        # Indexer format: "@timestamp" field uses ISO-8601 with ms
        since_str = since.strftime("%Y-%m-%dT%H:%M:%S.%fZ")

        # OpenSearch Query DSL
        query = {
            "size": limit,
            "sort": [{"timestamp": {"order": "desc"}}],
            "query": {
                "bool": {
                    "filter": [
                        {"range": {"rule.level": {"gte": min_level}}},
                        {"range": {"timestamp": {"gte": since_str}}}
                    ]
                }
            }
        }

        # Index patterns common in Wazuh: wazuh-alerts-*
        url = f"{self.indexer_url}/wazuh-alerts-*/_search"
        auth = (self.indexer_user, self.indexer_pass) # Use Indexer specific credentials

        try:
            # First try Indexer with Basic Auth
            resp = requests.post(
                url,
                headers={"Content-Type": "application/json"},
                auth=auth,
                json=query,
                verify=False,
                timeout=5
            )
            if resp.status_code != 200:
                print(f"[WazuhClient] Indexer lookup failed ({resp.status_code})")
            resp.raise_for_status()
            
            data = resp.json()
            hits = data.get("hits", {}).get("hits", [])
            return [hit["_source"] for hit in hits]
            
        except Exception as exc:
            print(f"[WazuhClient] Alert fetch (Indexer) failed: {exc}")
            
            # Fallback: Attempt Manager API /experimental/alerts (sometimes exists in 4.x)
            if self._ensure_token():
                try:
                    params = {
                        "limit": limit,
                        "q": f"rule.level>={min_level};timestamp>{since.strftime('%Y-%m-%dT%H:%M:%SZ')}",
                        "sort": "-timestamp"
                    }
                    resp = requests.get(
                        f"{self.manager_url}/experimental/alerts",
                        headers={"Authorization": f"Bearer {self._token}"},
                        params=params, 
                        verify=False, 
                        timeout=2
                    )
                    if resp.status_code == 200:
                        return resp.json().get("data", {}).get("affected_items", [])
                except:
                    pass

            print("[WazuhClient] All fetch methods failed — returning empty list.")
            return []

    # ------------------------------------------------------------------
    # Additional Wazuh API features
    # ------------------------------------------------------------------

    def get_agents(self) -> list[dict]:
        """List all agents."""
        if not self._ensure_token():
            return []
        try:
            resp = requests.get(f"{self.manager_url}/agents", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {}).get("affected_items", [])
        except Exception as exc:
            print(f"[WazuhClient] get_agents error: {exc}")
            return []

    def create_agent(self, name: str, ip: str = None) -> dict:
        """
        Register a new agent with the Wazuh manager.
        Args:
            name: Name of the agent.
            ip: Optional IP address. If not provided, Wazuh will auto-detect.
        Returns:
            Dict with agent id and key, or error info.
        """
        if not self._ensure_token():
            return {"error": "auth failed"}
        payload = {"name": name}
        if ip:
            payload["ip"] = ip
        try:
            resp = requests.post(f"{self.manager_url}/agents", headers={"Authorization": f"Bearer {self._token}"}, json=payload, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] create_agent error: {exc}")
            return {"error": str(exc)}

    def get_agent(self, agent_id: str) -> dict:
        """
        Get details for a single agent by ID.
        Args:
            agent_id: The agent's ID.
        Returns:
            Agent dict or error info.
        """
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            resp = requests.get(f"{self.manager_url}/agents/{agent_id}", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            items = resp.json().get("data", {}).get("affected_items", [])
            return items[0] if items else {"error": "not found"}
        except Exception as exc:
            print(f"[WazuhClient] get_agent error: {exc}")
            return {"error": str(exc)}

    def update_agent_group(self, agent_id: str, group_id: str) -> dict:
        """
        Assign an agent to a group (update operation).
        Args:
            agent_id: The agent's ID.
            group_id: The group to assign.
        Returns:
            Result dict or error info.
        """
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            resp = requests.put(f"{self.manager_url}/agents/{agent_id}/group/{group_id}", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] update_agent_group error: {exc}")
            return {"error": str(exc)}

    def delete_agent(self, agent_id: str, purge: bool = False) -> dict:
        """
        Delete an agent by ID.
        Args:
            agent_id: The agent's ID.
            purge: If True, permanently delete from key store.
        Returns:
            Result dict or error info.
        """
        if not self._ensure_token():
            return {"error": "auth failed"}
        params = {"agents_list": agent_id, "purge": str(purge).lower(), "status": "all"}
        try:
            resp = requests.delete(f"{self.manager_url}/agents", headers={"Authorization": f"Bearer {self._token}"}, params=params, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] delete_agent error: {exc}")
            return {"error": str(exc)}

    def get_syscheck(self, agent_id: str) -> dict:
        """Get FIM (syscheck) data for an agent."""
        if not self._ensure_token():
            return {}
        try:
            resp = requests.get(f"{self.manager_url}/syscheck/{agent_id}", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_syscheck error: {exc}")
            return {}

    def get_rootcheck(self, agent_id: str) -> dict:
        """Get rootcheck scan results for an agent."""
        if not self._ensure_token():
            return {}
        try:
            resp = requests.get(f"{self.manager_url}/rootcheck/{agent_id}", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_rootcheck error: {exc}")
            return {}

    def get_vulnerability(self, agent_id: str, cap_map: dict = None) -> dict:
        """Get vulnerability scan results for an agent, with smart filtering."""
        if cap_map is None:
            cap_map = self.build_agent_capability_map()
        if not self.agent_supports(agent_id, "vulnerability", cap_map):
            print(f"[WazuhClient] Skipping vulnerability for agent {agent_id}: not supported by agent metadata.")
            return {}
        if not self._ensure_token():
            return {}
        try:
            resp = requests.get(f"{self.manager_url}/vulnerability/{agent_id}", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            if resp.status_code in (404, 405):
                print(f"[WazuhClient] vulnerability endpoint not supported for agent {agent_id} (HTTP {resp.status_code}). Updating capability map.")
                if cap_map and agent_id in cap_map:
                    cap_map[agent_id]["vulnerability"] = False
                return {}
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_vulnerability error: {exc}")
            return {}

    def get_sca(self, agent_id: str) -> dict:
        """Get SCA (Security Configuration Assessment) results for an agent."""
        if not self._ensure_token():
            return {}
        try:
            resp = requests.get(f"{self.manager_url}/sca/{agent_id}", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_sca error: {exc}")
            return {}

    def get_sca_checks(self, agent_id: str, policy_id: str) -> dict:
        """Get individual SCA check results for a specific policy on an agent."""
        if not self._ensure_token():
            return {}
        try:
            resp = requests.get(
                f"{self.manager_url}/sca/{agent_id}/checks/{policy_id}",
                headers={"Authorization": f"Bearer {self._token}"},
                verify=False, timeout=10
            )
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_sca_checks error: {exc}")
            return {}

    def get_syscollector(self, agent_id: str, cap_map: dict = None) -> dict:
        """Get syscollector (inventory) data for an agent, with smart filtering."""
        if cap_map is None:
            cap_map = self.build_agent_capability_map()
        if not self.agent_supports(agent_id, "syscollector", cap_map):
            print(f"[WazuhClient] Skipping syscollector for agent {agent_id}: not supported by agent metadata.")
            return {}
        if not self._ensure_token():
            return {}
        try:
            resp = requests.get(f"{self.manager_url}/syscollector/{agent_id}", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            if resp.status_code in (404, 405):
                hardware = self.get_agent_hardware(agent_id)
                os_info = self.get_agent_os(agent_id)
                packages = self.get_agent_packages(agent_id, limit=50)
                processes = self.get_agent_processes(agent_id, limit=50)
                if any([hardware, os_info, packages, processes]):
                    result = {"hardware": hardware, "os": os_info, "packages": packages, "processes": processes}
                    print(f"[WazuhClient] syscollector/{agent_id} returned partial data (HTTP {resp.status_code})")
                    return result
                print(f"[WazuhClient] syscollector endpoint not supported for agent {agent_id} (HTTP {resp.status_code}). Updating capability map.")
                if cap_map and agent_id in cap_map:
                    cap_map[agent_id]["syscollector"] = False
                return {}
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_syscollector error: {exc}")
            return {}

    # ------------------------------------------------------------------
    # Manager & Cluster Methods
    # ------------------------------------------------------------------
    def get_manager_status(self) -> dict:
        """Get the status of the Wazuh manager's services."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            resp = requests.get(f"{self.manager_url}/manager/status", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_manager_status error: {exc}")
            return {"error": str(exc)}

    def get_manager_info(self) -> dict:
        """Get information about the Wazuh manager."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            resp = requests.get(f"{self.manager_url}/manager/info", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_manager_info error: {exc}")
            return {"error": str(exc)}

    def get_manager_logs(self, limit: int = 10, offset: int = 0) -> dict:
        """Get recent logs from the Wazuh manager."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            params = {"limit": limit, "offset": offset, "sort": "-timestamp"}
            resp = requests.get(f"{self.manager_url}/manager/logs", headers={"Authorization": f"Bearer {self._token}"}, params=params, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_manager_logs error: {exc}")
            return {"error": str(exc)}

    def restart_manager(self) -> dict:
        """Request a restart of the Wazuh manager."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            resp = requests.put(f"{self.manager_url}/manager/restart", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=15)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            print(f"[WazuhClient] restart_manager error: {exc}")
            return {"error": str(exc)}

    def get_cluster_nodes(self) -> dict:
        """Get information about all nodes in the Wazuh cluster."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            resp = requests.get(f"{self.manager_url}/cluster/nodes", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_cluster_nodes error: {exc}")
            return {"error": str(exc)}

    def get_cluster_health(self) -> dict:
        """Get health state for the Wazuh cluster nodes."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            resp = requests.get(f"{self.manager_url}/cluster/health", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_cluster_health error: {exc}")
            return {"error": str(exc)}

    # ------------------------------------------------------------------
    # Detailed Inventory & Configuration (Syscollector / Files)
    # ------------------------------------------------------------------
    def get_agent_hardware(self, agent_id: str) -> dict:
        """Get hardware inventory for an agent."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            resp = requests.get(f"{self.manager_url}/syscollector/{agent_id}/hardware", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_agent_hardware error: {exc}")
            return {"error": str(exc)}

    def get_agent_os(self, agent_id: str) -> dict:
        """Get OS inventory for an agent."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            resp = requests.get(f"{self.manager_url}/syscollector/{agent_id}/os", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_agent_os error: {exc}")
            return {"error": str(exc)}

    def get_agent_packages(self, agent_id: str, limit: int = 50) -> dict:
        """Get package inventory for an agent."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            params = {"limit": limit}
            resp = requests.get(f"{self.manager_url}/syscollector/{agent_id}/packages", headers={"Authorization": f"Bearer {self._token}"}, params=params, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_agent_packages error: {exc}")
            return {"error": str(exc)}

    def get_agent_processes(self, agent_id: str, limit: int = 50) -> dict:
        """Get running processes inventory for an agent."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            params = {"limit": limit}
            resp = requests.get(f"{self.manager_url}/syscollector/{agent_id}/processes", headers={"Authorization": f"Bearer {self._token}"}, params=params, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] get_agent_processes error: {exc}")
            return {"error": str(exc)}

    # ------------------------------------------------------------------
    # MITRE ATT&CK & Security
    # ------------------------------------------------------------------
    def get_mitre_info(self) -> dict:
        """Get MITRE ATT&CK mapping from rules endpoint (Wazuh 4.14.x)."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            resp = requests.get(f"{self.manager_url}/security/rules", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
            resp.raise_for_status()
            data = resp.json().get("data", {})
            # Filter rules with MITRE mapping
            items = data.get("affected_items", [])
            mitre_rules = [rule for rule in items if rule.get("mitre")]
            data["affected_items"] = mitre_rules
            data["total_affected_items"] = len(mitre_rules)
            return data
        except Exception as exc:
            print(f"[WazuhClient] get_mitre_info error: {exc}")
            print(f"[WazuhClient] Response body: {getattr(exc, 'response', None)}")
            return {"error": str(exc)}

    def get_agent_config(self, agent_id: str) -> dict:
        """Get the active configuration of an agent."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        paths_to_try = [
            f"/agents/{agent_id}/configuration",
            f"/agents/{agent_id}/config",
            f"/agents/{agent_id}/group",
        ]
        for path in paths_to_try:
            try:
                resp = requests.get(f"{self.manager_url}{path}", headers={"Authorization": f"Bearer {self._token}"}, verify=False, timeout=10)
                if resp.status_code == 200:
                    return resp.json().get("data", {})
            except:
                continue
        return {"error": "agent config not available"}

    def run_active_response(self, agent_id: str, command: str) -> dict:
        """Trigger an active response command on an agent."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            payload = {"agent_id": agent_id, "command": command}
            resp = requests.post(f"{self.manager_url}/active-response", headers={"Authorization": f"Bearer {self._token}"}, json=payload, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            print(f"[WazuhClient] run_active_response error: {exc}")
            return {"error": str(exc)}

    def test_log(self, log_event: str, log_format: str = "syslog") -> dict:
        """Test a log against Wazuh decoders and rules using /logtest endpoint."""
        if not self._ensure_token():
            return {"error": "auth failed"}
        try:
            # Wazuh 4.x logtest endpoint
            payload = {
                "event": log_event,
                "log_format": log_format,
                "location": "rule-tester"
            }
            resp = requests.put(f"{self.manager_url}/logtest", headers={"Authorization": f"Bearer {self._token}"}, json=payload, verify=False, timeout=10)
            resp.raise_for_status()
            return resp.json().get("data", {})
        except Exception as exc:
            print(f"[WazuhClient] test_log error: {exc}")
            return {"error": str(exc)}


# ---------------------------------------------------------------------------
# CLI quick-test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    client = WazuhClient()
    alerts = client.get_alerts(limit=5)
    print(json.dumps(alerts, indent=2))
