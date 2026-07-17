import json
import logging
from datetime import datetime, timedelta
from fastapi import APIRouter
from app_state import wazuh, processor, _severity_label, _forward_to_rag, RAG_TRIGGER_LEVEL

router = APIRouter()
log = logging.getLogger(__name__)

@router.get("/api/wazuh/stats", tags=["Dashboard"])
async def get_dashboard_stats(time_range: str = "24h"):
    limit_map = {"1h": 20, "24h": 100, "7d": 500, "30d": 1000}
    limit = limit_map.get(time_range, 100)
    alerts = wazuh.get_alerts(limit=limit, min_level=3, time_range=time_range)
    log.info("[WAZUH API RESPONSE] %s", json.dumps(alerts, indent=2, ensure_ascii=False))
    total = len(alerts)
    critical_count = 0
    malicious = 0
    severity_dist = {"Low": 0, "Medium": 0, "High": 0, "Critical": 0}
    top_rules = {}
    agent_ids = set()
    for alert in alerts:
        level = int(alert.get("rule", {}).get("level", 0))
        features = processor.extract_features_from_wazuh(alert)
        is_malicious = processor.predict_malicious(features)
        if is_malicious:
            malicious += 1
        if is_malicious or level >= RAG_TRIGGER_LEVEL:
            rag_payload = processor.build_rag_payload(alert, is_malicious)
            _forward_to_rag(rag_payload)
        if level >= 12:
            severity_dist["Critical"] += 1
            critical_count += 1
        elif level >= 10:
            severity_dist["High"] += 1
        elif level >= 7:
            severity_dist["Medium"] += 1
        else:
            severity_dist["Low"] += 1
        desc = alert.get("rule", {}).get("description", "Unknown")
        if desc not in top_rules:
            top_rules[desc] = {"count": 0, "level": level}
        top_rules[desc]["count"] += 1
        top_rules[desc]["level"] = max(top_rules[desc]["level"], level)
        agent_id = alert.get("agent", {}).get("id")
        if agent_id:
            agent_ids.add(agent_id)
    sorted_rules = sorted(top_rules.items(), key=lambda x: x[1]["count"], reverse=True)[:5]
    rules_table = [
        {"rule": r, "count": d["count"], "level": _severity_label(d["level"])}
        for r, d in sorted_rules
    ]
    return {
        "kpis": {
            "total_alerts": total,
            "critical_alerts": critical_count,
            "ai_detections": malicious,
            "active_agents": len(agent_ids),
            "events_processed": total,
        },
        "severity_distribution": [{"name": k, "value": v} for k, v in severity_dist.items()],
        "top_rules": rules_table,
    }

@router.get("/api/wazuh/stats/trends", tags=["Stats"])
async def get_trends(time_range: str = "24h"):
    try:
        logging.info(f"Fetching trends for range: {time_range}")
        alerts = wazuh.get_alerts(limit=1000, min_level=3, time_range=time_range)
        if not alerts:
            logging.info("No alerts found in Indexer for this range.")
            return {
                "alerts": {"time_range": time_range, "data": [], "total": 0, "change_percent": 0, "trend": "flat"},
                "severities": [],
                "top_rules": [],
                "agent_health": [],
                "time_range": {"label": f"Last {time_range}"}
            }
        delta_map = {"1h": 5, "24h": 60, "7d": 1440, "30d": 1440, "90d": 4320}
        bucket_mins = delta_map.get(time_range, 60)
        buckets = {}
        for alert in alerts:
            ts_str = alert.get("timestamp", "")
            if not ts_str: continue
            try:
                dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                dt_bucket = dt - timedelta(minutes=dt.minute % bucket_mins, seconds=dt.second, microseconds=dt.microsecond)
                bucket_key = dt_bucket.isoformat()
                buckets[bucket_key] = buckets.get(bucket_key, 0) + 1
            except: continue
        volume_data = []
        for key in sorted(buckets.keys()):
            volume_data.append({
                "timestamp": key,
                "value": buckets[key],
                "label": datetime.fromisoformat(key).strftime("%H:%M") if time_range in ["1h", "24h"] else datetime.fromisoformat(key).strftime("%b %d")
            })
        sev_counts = {"Critical": {}, "High": {}, "Medium": {}, "Low": {}}
        for alert in alerts:
            lvl = int(alert.get("rule", {}).get("level", 0))
            sev = "Low"
            if lvl >= 13: sev = "Critical"
            elif lvl >= 10: sev = "High"
            elif lvl >= 5: sev = "Medium"
            ts_str = alert.get("timestamp", "")
            try:
                dt = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                dt_bucket = dt - timedelta(minutes=dt.minute % bucket_mins, seconds=dt.second, microseconds=dt.microsecond)
                bucket_key = dt_bucket.isoformat()
                sev_counts[sev][bucket_key] = sev_counts[sev].get(bucket_key, 0) + 1
            except: continue
        severities_output = []
        colors = {"Critical": "#ef4444", "High": "#f97316", "Medium": "#f59e0b", "Low": "#22c55e"}
        for sev, b_data in sev_counts.items():
            s_volume = []
            for key in sorted(buckets.keys()):
                s_volume.append({
                    "timestamp": key,
                    "value": b_data.get(key, 0),
                    "label": datetime.fromisoformat(key).strftime("%H:%M") if time_range in ["1h", "24h"] else datetime.fromisoformat(key).strftime("%b %d")
                })
            severities_output.append({"severity": sev, "color": colors[sev], "data": s_volume})
        rule_stats = {}
        for alert in alerts:
            rule = alert.get("rule", {})
            rid = rule.get("id")
            if not rid: continue
            if rid not in rule_stats:
                rule_stats[rid] = {
                    "rule_id": rid, "description": rule.get("description", "No description"),
                    "count": 0, "last_occurrence": alert.get("timestamp"),
                    "severity": int(rule.get("level", 0)), "change": 0
                }
            rule_stats[rid]["count"] += 1
            if alert.get("timestamp") > rule_stats[rid]["last_occurrence"]:
                rule_stats[rid]["last_occurrence"] = alert.get("timestamp")
        top_rules = sorted(rule_stats.values(), key=lambda x: x["count"], reverse=True)[:10]
        logging.info(f"Returning {len(alerts)} alerts data.")
        change_pct = 0
        trend = "flat"
        if len(volume_data) >= 2:
            first_half = sum(v["value"] for v in volume_data[:len(volume_data)//2])
            second_half = sum(v["value"] for v in volume_data[len(volume_data)//2:])
            if first_half > 0:
                change_pct = round(((second_half - first_half) / first_half) * 100, 1)
                trend = "up" if change_pct > 5 else "down" if change_pct < -5 else "flat"
            elif second_half > 0:
                change_pct = 100
                trend = "up"
        return {
            "alerts": {
                "time_range": time_range, "data": volume_data, "total": len(alerts),
                "change_percent": change_pct, "trend": trend,
            },
            "severities": severities_output,
            "top_rules": top_rules,
            "agent_health": [],
            "time_range": {"label": f"Last {time_range}"}
        }
    except Exception as e:
        logging.error(f"Error in get_trends: {e}")
        return {"error": str(e)}

@router.get("/api/wazuh/stats/mttr", tags=["Dashboard"])
async def get_mttr(time_range: str = "24h"):
    try:
        alerts = wazuh.get_alerts(limit=1000, min_level=3, time_range=time_range)
        if not alerts:
            return {"mttr_seconds": 0, "mttr_display": "0s", "method": "avg_alert_span", "alerts_analyzed": 0}
        rule_groups = {}
        for alert in alerts:
            rule_id = str(alert.get("rule", {}).get("id", "unknown"))
            ts = alert.get("timestamp")
            if ts:
                rule_groups.setdefault(rule_id, []).append(ts)
        spans = []
        for rule_id, timestamps in rule_groups.items():
            if len(timestamps) >= 2:
                try:
                    times = sorted([datetime.fromisoformat(ts.replace("Z", "+00:00")) for ts in timestamps])
                    span = (times[-1] - times[0]).total_seconds()
                    spans.append(span)
                except:
                    continue
        if not spans:
            return {"mttr_seconds": 0, "mttr_display": "0s", "method": "avg_alert_span", "alerts_analyzed": len(alerts)}
        avg_mttr = sum(spans) / len(spans)
        hours = int(avg_mttr // 3600)
        minutes = int((avg_mttr % 3600) // 60)
        seconds = int(avg_mttr % 60)
        if hours > 0:
            display = f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            display = f"{minutes}m {seconds}s"
        else:
            display = f"{seconds}s"
        return {
            "mttr_seconds": round(avg_mttr, 1), "mttr_display": display,
            "method": "avg_alert_span", "alerts_analyzed": len(alerts),
            "rule_groups_analyzed": len(spans)
        }
    except Exception as e:
        log.error(f"Error calculating MTTR: {e}")
        return {"mttr_seconds": 0, "mttr_display": "0s", "method": "error", "error": str(e)}
