import logging
from fastapi import APIRouter
from app_state import wazuh

router = APIRouter()
log = logging.getLogger(__name__)

@router.get("/api/wazuh/mitre/stats", tags=["MITRE"])
async def mitre_stats(time_range: str = "24h"):
    alerts = wazuh.get_alerts(limit=500, min_level=3, time_range=time_range)
    techniques = set()
    critical = 0
    for alert in alerts:
        mitre = alert.get("rule", {}).get("mitre", {})
        if not mitre:
            continue
        tech_ids = mitre.get("id", [])
        if isinstance(tech_ids, str):
            tech_ids = [tech_ids]
        for tid in tech_ids:
            techniques.add(tid)
        level = int(alert.get("rule", {}).get("level", 0))
        if level >= 12:
            critical += 1
    return {
        "total_alerts": len(alerts),
        "techniques_observed": len(techniques),
        "tactics_covered": 0,
        "critical_techniques": critical
    }

@router.get("/api/wazuh/mitre/tactics", tags=["MITRE"])
async def mitre_tactics(time_range: str = "24h"):
    alerts = wazuh.get_alerts(limit=500, min_level=3, time_range=time_range)
    tech_counts = {}
    for alert in alerts:
        mitre = alert.get("rule", {}).get("mitre", {})
        if not mitre:
            continue
        tech_ids = mitre.get("id", [])
        if isinstance(tech_ids, str):
            tech_ids = [tech_ids]
        for tid in tech_ids:
            tech_counts[tid] = tech_counts.get(tid, 0) + 1
    return [
        {"id": tid, "name": tid, "description": "", "techniques": [], "count": cnt}
        for tid, cnt in sorted(tech_counts.items(), key=lambda x: x[1], reverse=True)
    ]

@router.get("/api/wazuh/mitre/alerts", tags=["MITRE"])
async def mitre_alerts(limit: int = 100, time_range: str = "24h"):
    alerts = wazuh.get_alerts(limit=limit, min_level=3, time_range=time_range)
    result = []
    for alert in alerts:
        mitre = alert.get("rule", {}).get("mitre", {})
        tech_ids = mitre.get("id", [])
        if isinstance(tech_ids, str):
            tech_ids = [tech_ids]
        if not tech_ids:
            continue
        result.append({
            "id": alert.get("id"),
            "rule_id": alert.get("rule", {}).get("id"),
            "description": alert.get("rule", {}).get("description", ""),
            "technique_id": tech_ids[0],
            "tactic": mitre.get("tactic", ""),
            "agent_id": alert.get("agent", {}).get("id"),
            "timestamp": alert.get("timestamp"),
            "severity": int(alert.get("rule", {}).get("level", 0)),
        })
    return result[:limit]

@router.get("/api/wazuh/security/mitre", tags=["Wazuh Security"])
async def get_mitre_info():
    return wazuh.get_mitre_info()
