import json
import logging
from fastapi import APIRouter, HTTPException, Query, Path
from schemas.models import AgentCreateRequest, AgentGroupUpdateRequest, AgentDeleteResponse
from app_state import wazuh

router = APIRouter()
log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Agent CRUD
# ---------------------------------------------------------------------------

@router.post("/api/wazuh/agents", tags=["Wazuh"], status_code=201)
async def create_wazuh_agent(req: AgentCreateRequest):
    result = wazuh.create_agent(req.name, req.ip)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@router.get("/api/wazuh/agents/{agent_id}", tags=["Wazuh"])
async def get_wazuh_agent(agent_id: str = Path(..., description="Agent ID")):
    result = wazuh.get_agent(agent_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result

@router.put("/api/wazuh/agents/{agent_id}/group", tags=["Wazuh"])
async def update_wazuh_agent_group(agent_id: str, req: AgentGroupUpdateRequest):
    result = wazuh.update_agent_group(agent_id, req.group_id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@router.delete("/api/wazuh/agents/{agent_id}", tags=["Wazuh"], response_model=AgentDeleteResponse)
async def delete_wazuh_agent(agent_id: str, purge: bool = False):
    result = wazuh.delete_agent(agent_id, purge=purge)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@router.get("/api/wazuh/agents", tags=["Wazuh"])
async def get_wazuh_agents():
    agents = wazuh.get_agents()
    log.info("[WAZUH API RESPONSE] /agents %s", json.dumps(agents, indent=2, ensure_ascii=False))
    return agents

# ---------------------------------------------------------------------------
# FIM, SCA, Syscheck, Rootcheck, Vulnerability
# ---------------------------------------------------------------------------

@router.get("/api/wazuh/fim/policies", tags=["Wazuh FIM"])
async def get_fim_policies(agent_id: str | None = None):
    return wazuh.get_fim_policies(agent_id)

@router.post("/api/wazuh/fim/baseline", tags=["Wazuh FIM"])
async def post_fim_baseline(agent_id: str):
    result = wazuh.request_fim_baseline(agent_id)
    if "error" in result:
        return {"status": "skipped", "message": "Baseline scan not available for this agent", "details": result.get("error")}
    return result

@router.get("/api/wazuh/syscheck/{agent_id}", tags=["Wazuh"])
async def get_wazuh_syscheck(agent_id: str):
    syscheck = wazuh.get_syscheck(agent_id)
    log.info("[WAZUH API RESPONSE] /syscheck/%s %s", agent_id, json.dumps(syscheck, indent=2, ensure_ascii=False))
    items = syscheck.get("affected_items", [])
    return {"items": items[:100], "total": len(items)}

@router.get("/api/wazuh/rootcheck/{agent_id}", tags=["Wazuh"])
async def get_wazuh_rootcheck(agent_id: str):
    rootcheck = wazuh.get_rootcheck(agent_id)
    log.info("[WAZUH API RESPONSE] /rootcheck/%s %s", agent_id, json.dumps(rootcheck, indent=2, ensure_ascii=False))
    return rootcheck

@router.get("/api/wazuh/vulnerability/{agent_id}", tags=["Wazuh"])
async def get_wazuh_vulnerability(agent_id: str):
    vuln = wazuh.get_vulnerability(agent_id)
    log.info("[WAZUH API RESPONSE] /vulnerability/%s %s", agent_id, json.dumps(vuln, indent=2, ensure_ascii=False))
    return vuln

@router.get("/api/wazuh/sca/summary", tags=["Wazuh SCA"])
async def get_sca_summary():
    try:
        agents = wazuh.get_agents()
        all_checks = []
        active_agents = [a for a in agents if a.get("status") == "active"][:10]
        for agent in active_agents:
            agent_id = agent.get("id")
            if not agent_id or agent_id == "000": continue
            sca = wazuh.get_sca(agent_id)
            items = sca.get("affected_items", [])
            for item in items:
                all_checks.append({
                    "policy_id": item.get("policy_id", "N/A"),
                    "id": item.get("id", 0),
                    "title": item.get("name") or item.get("description") or f"Policy {item.get('policy_id')}",
                    "result": "passed" if item.get("result") == "passed" else "failed",
                    "reason": f"Agent: {agent.get('name')} | Score: {item.get('score', 0)}%",
                    "pass_count": item.get("pass", 0),
                    "fail_count": item.get("fail", 0),
                    "score": item.get("score", 0),
                    "agent_name": agent.get("name"),
                    "agent_id": agent_id
                })
        all_checks.sort(key=lambda x: x["result"] == "passed")
        total = len(all_checks)
        passed = sum(1 for c in all_checks if c["result"] == "passed")
        failed = sum(1 for c in all_checks if c["result"] == "failed")
        return {"checks": all_checks[:200], "total": total, "passed": passed, "failed": failed, "agent_count": len(active_agents)}
    except Exception as e:
        return {"checks": [], "total": 0, "passed": 0, "failed": 0, "error": str(e)}

@router.get("/api/wazuh/sca/{agent_id}/checks", tags=["Wazuh SCA"])
async def get_wazuh_sca_checks(agent_id: str, policy_id: str):
    checks = wazuh.get_sca_checks(agent_id, policy_id)
    items = checks.get("affected_items", [])
    return {"checks": items, "total": len(items)}

@router.get("/api/wazuh/sca/{agent_id}", tags=["Wazuh"])
async def get_wazuh_sca(agent_id: str):
    sca = wazuh.get_sca(agent_id)
    log.info("[WAZUH API RESPONSE] /sca/%s %s", agent_id, json.dumps(sca, indent=2, ensure_ascii=False))
    return sca

@router.get("/api/wazuh/syscollector/{agent_id}", tags=["Wazuh"])
async def get_wazuh_syscollector(agent_id: str):
    syscollector = wazuh.get_syscollector(agent_id)
    log.info("[WAZUH API RESPONSE] /syscollector/%s %s", agent_id, json.dumps(syscollector, indent=2, ensure_ascii=False))
    return syscollector

@router.post("/api/wazuh/active-response", tags=["Wazuh"])
async def post_wazuh_active_response(agent_id: str = Query(...), command: str = Query(...)):
    result = wazuh.run_active_response(agent_id, command)
    log.info("[WAZUH API RESPONSE] /active-response %s %s %s", agent_id, command, json.dumps(result, indent=2, ensure_ascii=False))
    return result

# ---------------------------------------------------------------------------
# Manager & Cluster
# ---------------------------------------------------------------------------

@router.get("/api/wazuh/manager/status", tags=["Wazuh Manager"])
async def get_manager_status():
    return wazuh.get_manager_status()

@router.get("/api/wazuh/manager/info", tags=["Wazuh Manager"])
async def get_manager_info():
    return wazuh.get_manager_info()

@router.get("/api/wazuh/manager/logs", tags=["Wazuh Manager"])
async def get_manager_logs(limit: int = 10, offset: int = 0):
    return wazuh.get_manager_logs(limit=limit, offset=offset)

@router.put("/api/wazuh/manager/restart", tags=["Wazuh Manager"])
async def restart_manager():
    return wazuh.restart_manager()

@router.get("/api/wazuh/cluster/nodes", tags=["Wazuh Cluster"])
async def get_cluster_nodes():
    return wazuh.get_cluster_nodes()

@router.get("/api/wazuh/cluster/health", tags=["Wazuh Cluster"])
async def get_cluster_health():
    return wazuh.get_cluster_health()

# ---------------------------------------------------------------------------
# Inventory
# ---------------------------------------------------------------------------

@router.get("/api/wazuh/agents/{agent_id}/hardware", tags=["Wazuh Inventory"])
async def get_agent_hardware(agent_id: str):
    return wazuh.get_agent_hardware(agent_id)

@router.get("/api/wazuh/agents/{agent_id}/os", tags=["Wazuh Inventory"])
async def get_agent_os(agent_id: str):
    return wazuh.get_agent_os(agent_id)

@router.get("/api/wazuh/agents/{agent_id}/packages", tags=["Wazuh Inventory"])
async def get_agent_packages(agent_id: str, limit: int = 50):
    return wazuh.get_agent_packages(agent_id, limit=limit)

@router.get("/api/wazuh/agents/{agent_id}/processes", tags=["Wazuh Inventory"])
async def get_agent_processes(agent_id: str, limit: int = 50):
    return wazuh.get_agent_processes(agent_id, limit=limit)

@router.get("/api/wazuh/agents/{agent_id}/config", tags=["Wazuh Inventory"])
async def get_agent_config(agent_id: str):
    return wazuh.get_agent_config(agent_id)
