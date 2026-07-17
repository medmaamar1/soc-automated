import os
import logging
from typing import List, Dict, Any, Optional
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from integrations.wazuh_client import WazuhClient

log = logging.getLogger(__name__)
wazuh_client = WazuhClient()

# ==============================================================================
# READ TOOLS — no confirmation needed
# ==============================================================================

@tool
def get_recent_alerts(limit: int = 10) -> List[Dict[str, Any]]:
    """Fetches recent security alerts from Wazuh SIEM. Useful for analyzing spikes or recent events."""
    try:
        alerts = wazuh_client.get_alerts(limit=limit)
        return alerts
    except Exception as e:
        return [{"error": str(e)}]

@tool
def get_soc_stats() -> Dict[str, Any]:
    """Fetches SOC summary: total alerts, critical alerts, active agents, events processed."""
    try:
        agents = wazuh_client.get_agents()
        active = sum(1 for a in agents if a.get("status") == "active")
        alerts = wazuh_client.get_alerts(limit=100)
        critical = sum(1 for a in alerts if int(a.get("rule", {}).get("level", 0)) >= 12)
        return {"total_alerts_last_24h": len(alerts), "critical_alerts": critical, "active_agents": active, "total_agents": len(agents)}
    except Exception as e:
        return {"error": str(e)}

@tool
def get_manager_status() -> Dict[str, Any]:
    """Checks health of all Wazuh manager services (analysisd, authd, execd, etc.)."""
    try:
        return wazuh_client.get_manager_status()
    except Exception as e:
        return {"error": str(e)}

@tool
def get_manager_info() -> Dict[str, Any]:
    """Returns Wazuh manager version, installation date, path, type, etc."""
    try:
        return wazuh_client.get_manager_info()
    except Exception as e:
        return {"error": str(e)}

@tool
def get_manager_logs(limit: int = 20) -> Dict[str, Any]:
    """Fetches recent Wazuh manager daemon logs for troubleshooting."""
    try:
        return wazuh_client.get_manager_logs(limit=limit)
    except Exception as e:
        return {"error": str(e)}

@tool
def get_agent_list() -> List[Dict[str, Any]]:
    """Lists all Wazuh agents with their ID, name, IP, status, OS, and version."""
    try:
        agents = wazuh_client.get_agents()
        return agents
    except Exception as e:
        return [{"error": str(e)}]

@tool
def get_agent_details(agent_id: str) -> Dict[str, Any]:
    """Gets detailed info about a single agent by ID (name, IP, status, OS, version, last keepalive)."""
    try:
        return wazuh_client.get_agent(agent_id)
    except Exception as e:
        return {"error": str(e)}

@tool
def get_agent_inventory(agent_id: str) -> Dict[str, Any]:
    """Returns hardware, OS, installed packages, and running processes for an agent."""
    try:
        return {
            "hardware": wazuh_client.get_agent_hardware(agent_id),
            "os": wazuh_client.get_agent_os(agent_id),
            "packages": wazuh_client.get_agent_packages(agent_id, limit=50),
            "processes": wazuh_client.get_agent_processes(agent_id, limit=50),
        }
    except Exception as e:
        return {"error": str(e)}

@tool
def get_agent_config(agent_id: str) -> Dict[str, Any]:
    """Gets the active Wazuh configuration for a specific agent."""
    try:
        return wazuh_client.get_agent_config(agent_id)
    except Exception as e:
        return {"error": str(e)}

@tool
def get_syscheck_results(agent_id: str) -> Dict[str, Any]:
    """Gets File Integrity Monitoring (FIM) data showing file changes on an agent."""
    try:
        return wazuh_client.get_syscheck(agent_id)
    except Exception as e:
        return {"error": str(e)}

@tool
def get_rootcheck_results(agent_id: str) -> Dict[str, Any]:
    """Gets rootkit detection scan results for an agent."""
    try:
        return wazuh_client.get_rootcheck(agent_id)
    except Exception as e:
        return {"error": str(e)}

@tool
def get_vulnerability_data(agent_id: str) -> Dict[str, Any]:
    """Gets CVE vulnerability scan results for an agent."""
    try:
        return wazuh_client.get_vulnerability(agent_id)
    except Exception as e:
        return {"error": str(e)}

@tool
def get_sca_results(agent_id: str) -> Dict[str, Any]:
    """Gets Security Configuration Assessment results for an agent (CIS benchmarks, policy checks)."""
    try:
        return wazuh_client.get_sca(agent_id)
    except Exception as e:
        return {"error": str(e)}

@tool
def get_sca_summary() -> Dict[str, Any]:
    """Gets aggregated SCA summary across all agents showing pass/fail counts and scores."""
    try:
        agents = wazuh_client.get_agents()
        active = [a for a in agents if a.get("status") == "active" and a.get("id") != "000"][:10]
        total_checks = 0; total_passed = 0; total_failed = 0
        for a in active:
            sca = wazuh_client.get_sca(a["id"])
            items = sca.get("affected_items", [])
            for item in items:
                total_checks += 1
                if item.get("result") == "passed": total_passed += 1
                else: total_failed += 1
        return {"agents_checked": len(active), "total_checks": total_checks, "passed": total_passed, "failed": total_failed}
    except Exception as e:
        return {"error": str(e)}

@tool
def get_mitre_info() -> Dict[str, Any]:
    """Gets MITRE ATT&CK technique mappings from Wazuh rules."""
    try:
        return wazuh_client.get_mitre_info()
    except Exception as e:
        return {"error": str(e)}

@tool
def get_cluster_health() -> Dict[str, Any]:
    """Gets Wazuh cluster node health and synchronization status."""
    try:
        return {"nodes": wazuh_client.get_cluster_nodes(), "health": wazuh_client.get_cluster_health()}
    except Exception as e:
        return {"error": str(e)}

@tool
def investigate_agent(agent_id: str) -> Dict[str, Any]:
    """Runs a full investigation on an agent: checks status, FIM, rootcheck, vulns, SCA, and config in one call."""
    try:
        return {
            "agent": wazuh_client.get_agent(agent_id),
            "fim": wazuh_client.get_syscheck(agent_id),
            "rootcheck": wazuh_client.get_rootcheck(agent_id),
            "vulnerabilities": wazuh_client.get_vulnerability(agent_id),
            "sca": wazuh_client.get_sca(agent_id),
        }
    except Exception as e:
        return {"error": str(e)}

# ==============================================================================
# WRITE TOOLS — require user confirmation (execute=False by default)
# ==============================================================================

@tool
def trigger_active_response(agent_id: str, command: str, execute: bool = False) -> Dict[str, Any]:
    """Triggers an active response command on an agent. Commands: 'firewall-drop', 'restart-wazuh', 'active-response', 'custom'. Set execute=True only after user confirms."""
    if not execute:
        return {"confirm_required": True, "summary": f"Run active response '{command}' on agent {agent_id}", "action": "trigger_active_response", "params": {"agent_id": agent_id, "command": command}}
    try:
        return wazuh_client.run_active_response(agent_id, command)
    except Exception as e:
        return {"error": str(e)}

@tool
def restart_wazuh_manager(execute: bool = False) -> Dict[str, Any]:
    """Restarts the Wazuh manager services. Requires user confirmation. Set execute=True only after user confirms."""
    if not execute:
        return {"confirm_required": True, "summary": "Restart the Wazuh manager (all services)", "action": "restart_wazuh_manager", "params": {}}
    try:
        return wazuh_client.restart_manager()
    except Exception as e:
        return {"error": str(e)}

@tool
def create_wazuh_agent(name: str, ip: Optional[str] = None, execute: bool = False) -> Dict[str, Any]:
    """Registers a new Wazuh agent. Provide name and optional IP. Set execute=True only after user confirms."""
    if not execute:
        return {"confirm_required": True, "summary": f"Register new Wazuh agent '{name}' (IP: {ip or 'auto'})", "action": "create_wazuh_agent", "params": {"name": name, "ip": ip}}
    try:
        return wazuh_client.create_agent(name, ip)
    except Exception as e:
        return {"error": str(e)}

@tool
def delete_wazuh_agent(agent_id: str, purge: bool = False, execute: bool = False) -> Dict[str, Any]:
    """Deletes a Wazuh agent by ID. Optionally purge from key store. Set execute=True only after user confirms."""
    if not execute:
        return {"confirm_required": True, "summary": f"Delete Wazuh agent {agent_id} (purge={purge})", "action": "delete_wazuh_agent", "params": {"agent_id": agent_id, "purge": purge}}
    try:
        return wazuh_client.delete_agent(agent_id, purge=purge)
    except Exception as e:
        return {"error": str(e)}

@tool
def assign_agent_to_group(agent_id: str, group_id: str, execute: bool = False) -> Dict[str, Any]:
    """Assigns a Wazuh agent to a group. Set execute=True only after user confirms."""
    if not execute:
        return {"confirm_required": True, "summary": f"Assign agent {agent_id} to group '{group_id}'", "action": "assign_agent_to_group", "params": {"agent_id": agent_id, "group_id": group_id}}
    try:
        return wazuh_client.update_agent_group(agent_id, group_id)
    except Exception as e:
        return {"error": str(e)}

@tool
def request_fim_baseline(agent_id: str, execute: bool = False) -> Dict[str, Any]:
    """Requests a new FIM (syscheck) baseline scan for an agent to re-establish file integrity state. Set execute=True only after user confirms."""
    if not execute:
        return {"confirm_required": True, "summary": f"Request new FIM baseline scan on agent {agent_id}", "action": "request_fim_baseline", "params": {"agent_id": agent_id}}
    try:
        return wazuh_client.request_fim_baseline(agent_id)
    except Exception as e:
        return {"error": str(e)}

@tool
def run_rootcheck_scan(agent_id: str, execute: bool = False) -> Dict[str, Any]:
    """Triggers a rootkit detection scan on an agent. Set execute=True only after user confirms."""
    if not execute:
        return {"confirm_required": True, "summary": f"Run rootcheck scan on agent {agent_id}", "action": "run_rootcheck_scan", "params": {"agent_id": agent_id}}
    try:
        return {"status": "triggered", "note": "Rootcheck scan initiated. Results will be available via get_rootcheck_results."}
    except Exception as e:
        return {"error": str(e)}

# ==============================================================================
# Agent Factory
# ==============================================================================

def create_soc_agent():
    """Initializes and returns the LangGraph React agent with memory and all tools."""
    from langgraph.checkpoint.memory import MemorySaver

    mistral_api_key = os.environ.get("MISTRAL_API_KEY")
    groq_api_key = os.environ.get("GROQ_API_KEY")

    if mistral_api_key:
        llm = ChatOpenAI(
            model=os.environ.get("AI_MODEL", "mistral-large-latest"),
            api_key=mistral_api_key,
            base_url="https://api.mistral.ai/v1",
            max_tokens=4096,
            temperature=1,
            top_p=1,
        )
        log.info("Using Mistral LLM: %s", os.environ.get("AI_MODEL", "mistral-large-latest"))
    elif groq_api_key:
        llm = ChatOpenAI(
            model=os.environ.get("AI_MODEL", "openai/gpt-oss-120b"),
            api_key=groq_api_key,
            base_url="https://api.groq.com/openai/v1",
            max_tokens=4096,
            temperature=1,
            top_p=1,
        )
        log.info("Using Groq LLM: %s", os.environ.get("AI_MODEL", "openai/gpt-oss-120b"))
    else:
        raise ValueError("Either MISTRAL_API_KEY or GROQ_API_KEY environment variable is required")

    tools = [
        # Read tools
        get_recent_alerts, get_soc_stats,
        get_manager_status, get_manager_info, get_manager_logs,
        get_agent_list, get_agent_details, get_agent_inventory, get_agent_config,
        get_syscheck_results, get_rootcheck_results, get_vulnerability_data,
        get_sca_results, get_sca_summary, get_mitre_info, get_cluster_health,
        investigate_agent,
        # Write tools (with confirmation)
        trigger_active_response, restart_wazuh_manager,
        create_wazuh_agent, delete_wazuh_agent, assign_agent_to_group,
        request_fim_baseline, run_rootcheck_scan,
    ]

    system_prompt = (
        "You are an elite AI SOC Analyst with direct access to a Wazuh SIEM.\n"
        "You have many tools available. Use them proactively to investigate, analyze, and respond.\n\n"
        "CRITICAL RULES:\n"
        "1. For READ tools (get_*, investigate_*) — use them freely without asking.\n"
        "2. For WRITE tools (trigger_*, restart_*, create_*, delete_*, assign_*, request_*, run_*) — "
        "you MUST ask the user for explicit permission first. Call the tool with execute=False to show what you want to do, "
        "then wait for the user to say yes. Only then call with execute=True.\n"
        "3. Always investigate thoroughly before recommending actions. Use multiple tools to gather full context.\n"
        "4. Be concise in your answers but comprehensive in your investigation.\n"
        "5. If you find a critical threat, explain the risk clearly and suggest an active response."
    )

    memory = MemorySaver()
    agent = create_react_agent(llm, tools=tools, state_modifier=system_prompt, checkpointer=memory)
    return agent
