import json
import logging
import asyncio
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from app_state import wazuh, processor, alert_event_queue, _forward_to_rag, RAG_TRIGGER_LEVEL

router = APIRouter()
log = logging.getLogger(__name__)

@router.get("/api/alerts/stream", tags=["Alerts"])
async def alerts_stream():
    async def event_generator():
        while True:
            try:
                alert = await asyncio.get_event_loop().run_in_executor(None, alert_event_queue.get)
                yield f"data: {json.dumps(alert)}\n\n"
            except Exception as exc:
                log.warning(f"SSE event generator error: {exc}")
                await asyncio.sleep(1)
    return StreamingResponse(event_generator(), media_type="text/event-stream")

@router.get("/api/wazuh/alerts", tags=["Alerts"])
async def get_wazuh_alerts(limit: int = 20, min_level: int = 3, time_range: str = "24h", rule: str = None):
    raw_alerts = wazuh.get_alerts(limit=limit, min_level=min_level, time_range=time_range)
    if rule:
        raw_alerts = [a for a in raw_alerts if rule.lower() in (a.get("rule", {}).get("description", "") or "").lower()]
    log.info("[WAZUH API RESPONSE] %s", json.dumps(raw_alerts, indent=2, ensure_ascii=False))
    processed = []
    for alert in raw_alerts:
        features = processor.extract_features_from_wazuh(alert)
        is_malicious = processor.predict_malicious(features)
        level = int(alert.get("rule", {}).get("level", 0))
        rag_sent = False
        if is_malicious or level >= RAG_TRIGGER_LEVEL:
            rag_payload = processor.build_rag_payload(alert, is_malicious)
            _forward_to_rag(rag_payload)
            rag_sent = True
        full_log = alert.get("full_log", "")
        processed.append({
            "id": alert.get("id"),
            "level": level,
            "title": alert.get("rule", {}).get("description"),
            "description": full_log[:140] + ("…" if len(full_log) > 140 else ""),
            "time": alert.get("timestamp"),
            "agent": alert.get("agent", {}).get("name"),
            "agent_ip": alert.get("agent", {}).get("ip"),
            "prediction": "Malicious" if is_malicious else "Benign",
            "rag_triggered": rag_sent,
            "mitre": alert.get("rule", {}).get("mitre", {}),
        })
    return processed
