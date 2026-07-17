import logging
from typing import Optional
from fastapi import APIRouter
from app_state import wazuh, _severity_label

router = APIRouter()
log = logging.getLogger(__name__)

@router.get("/api/wazuh/logs", tags=["Logs"])
async def get_logs(
    search: Optional[str] = None,
    agent_id: Optional[str] = None,
    severity: Optional[str] = None,
    level: Optional[int] = None,
    start_time: Optional[str] = None,
    end_time: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    alerts = wazuh.get_alerts(limit=200, min_level=1, time_range="24h")
    logs = []
    for alert in alerts:
        rule = alert.get("rule", {})
        agent = alert.get("agent", {})
        rule_level = int(rule.get("level", 0))
        logs.append({
            "id": alert.get("id"),
            "timestamp": alert.get("timestamp", ""),
            "agent_id": agent.get("id", ""),
            "agent_name": agent.get("name", ""),
            "rule_id": rule.get("id"),
            "rule_description": rule.get("description", ""),
            "level": rule_level,
            "severity": _severity_label(rule_level).lower(),
            "source": rule.get("groups", [""])[0] if rule.get("groups") else "",
            "location": alert.get("location", ""),
            "message": (alert.get("full_log", "") or "")[:200],
            "full_log": alert.get("full_log", ""),
            "tags": rule.get("groups", []),
        })
    filtered = logs
    if search:
        s = search.lower()
        filtered = [l for l in filtered if s in str(l.get("message", "")).lower() or s in str(l.get("agent_name", "")).lower() or s in str(l.get("rule_description", "")).lower() or s in str(l.get("source", "")).lower()]
    if agent_id:
        a = agent_id.lower()
        filtered = [l for l in filtered if a in str(l.get("agent_id", "")).lower() or a in str(l.get("agent_name", "")).lower()]
    if severity:
        filtered = [l for l in filtered if l.get("severity", "").lower() == severity.lower()]
    return {"data": filtered[offset:offset+limit], "total": len(filtered)}

@router.get("/api/wazuh/logs/stats", tags=["Logs"])
async def get_log_stats(time_range: str = "24h"):
    alerts = wazuh.get_alerts(limit=500, min_level=1, time_range=time_range)
    by_severity = {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0}
    by_source = {}
    by_agent = {}
    for alert in alerts:
        rule = alert.get("rule", {})
        agent = alert.get("agent", {})
        level = int(rule.get("level", 0))
        sev = _severity_label(level).lower()
        if sev in by_severity:
            by_severity[sev] += 1
        groups = rule.get("groups", [])
        if groups:
            src = groups[0]
            by_source[src] = by_source.get(src, 0) + 1
        aid = agent.get("id", "")
        if aid:
            by_agent[aid] = by_agent.get(aid, 0) + 1
    return {
        "total_count": len(alerts),
        "by_severity": by_severity,
        "by_source": dict(sorted(by_source.items(), key=lambda x: x[1], reverse=True)),
        "by_agent": dict(sorted(by_agent.items(), key=lambda x: x[1], reverse=True)),
        "time_distribution": [],
    }
