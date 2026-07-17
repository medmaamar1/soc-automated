import logging
from fastapi import APIRouter, HTTPException
from app_state import wazuh, CUSTOM_RULES_DB

router = APIRouter()
log = logging.getLogger(__name__)

@router.get("/api/wazuh/rules", tags=["Rules"])
async def get_rules(limit: int = 50):
    alerts = wazuh.get_alerts(limit=limit, min_level=1, time_range="24h")
    seen_rules = {}
    for alert in alerts:
        rule = alert.get("rule", {})
        rid = rule.get("id")
        if rid and rid not in seen_rules:
            seen_rules[rid] = {
                "id": rid, "level": int(rule.get("level", 0)),
                "description": rule.get("description", ""),
                "groups": rule.get("groups", []), "frequency": 0, "ignore": 0,
                "if_group": "", "if_level": 0, "if_matched_group": "",
                "if_matched_sid": 0, "ruleset": "ossec", "status": "enabled",
            }
    return list(seen_rules.values()) + CUSTOM_RULES_DB

@router.post("/api/wazuh/rules/test", tags=["Rules"])
async def test_rule(payload: dict):
    log_sample = payload.get("log_sample", "")
    ruleset = payload.get("ruleset", "ossec")
    
    if not log_sample:
        return []
        
    result = wazuh.test_log(log_sample, log_format="syslog")
    if "error" in result:
        return [{
            "rule_id": 0,
            "matched": False,
            "rule_description": f"Logtest failed: {result['error']}",
            "level": 0,
            "groups": [],
            "processing_time_ms": 0
        }]
    
    results_list = []
    # Parse Wazuh 4.x logtest response
    messages = result.get("messages", [])
    for msg in messages:
        rule = msg.get("rule", {})
        if rule:
            results_list.append({
                "rule_id": int(rule.get("id", 0)),
                "matched": True,
                "rule_description": rule.get("description", "No description"),
                "level": int(rule.get("level", 0)),
                "groups": rule.get("groups", []),
                "processing_time_ms": 10.5
            })
            
    if not results_list:
        output = result.get("output", {}).get("rule", {})
        if output:
            results_list.append({
                "rule_id": int(output.get("id", 0)),
                "matched": True,
                "rule_description": output.get("description", "No description"),
                "level": int(output.get("level", 0)),
                "groups": output.get("groups", []),
                "processing_time_ms": 10.5
            })
            
    if not results_list:
        return [{
            "rule_id": 0,
            "matched": False,
            "rule_description": "No rules triggered for this log.",
            "level": 0,
            "groups": [],
            "processing_time_ms": 5.0
        }]
        
    return results_list

@router.post("/api/wazuh/rules/{rule_id}/toggle", tags=["Rules"])
async def toggle_rule(rule_id: int):
    for rule in CUSTOM_RULES_DB:
        if rule["id"] == rule_id:
            rule["status"] = "disabled" if rule["status"] == "enabled" else "enabled"
            return {"status": "success", "rule_id": rule_id, "new_status": rule["status"]}
    raise HTTPException(status_code=404, detail="Rule not found")

@router.post("/api/wazuh/rules", tags=["Rules"])
async def create_custom_rule(payload: dict):
    description = payload.get("description", "Custom Rule")
    level = payload.get("level", 5)
    new_id = 100000 + len(CUSTOM_RULES_DB) + 1
    new_rule = {
        "id": new_id, "level": int(level), "description": description,
        "groups": ["custom"], "frequency": 0, "ignore": 0,
        "if_group": "", "if_level": 0, "if_matched_group": "",
        "if_matched_sid": 0, "ruleset": "custom", "status": "enabled"
    }
    CUSTOM_RULES_DB.append(new_rule)
    return {"status": "success", "rule": new_rule}

@router.get("/api/wazuh/rules/info", tags=["Rules"])
async def get_rules_info():
    alerts = wazuh.get_alerts(limit=200, min_level=1, time_range="24h")
    unique_rules = set()
    for alert in alerts:
        rid = alert.get("rule", {}).get("id")
        if rid:
            unique_rules.add(rid)
    total = len(unique_rules) + len(CUSTOM_RULES_DB)
    enabled = len(unique_rules) + sum(1 for r in CUSTOM_RULES_DB if r["status"] == "enabled")
    disabled = sum(1 for r in CUSTOM_RULES_DB if r["status"] == "disabled")
    return {
        "total_rules": total, "enabled_rules": enabled,
        "disabled_rules": disabled, "total_decoders": 0,
        "custom_rules": len(CUSTOM_RULES_DB)
    }
