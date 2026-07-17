import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException
from schemas.models import Incident, IncidentUpdateRequest, IncidentFeedback
from app_state import INCIDENTS

router = APIRouter()
log = logging.getLogger(__name__)

@router.get("/api/incidents", tags=["Incidents"])
async def list_incidents():
    return list(INCIDENTS.values())

@router.get("/api/incidents/{alert_id}", tags=["Incidents"])
async def get_incident(alert_id: str):
    incident = INCIDENTS.get(alert_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@router.post("/api/incidents", tags=["Incidents"])
async def create_incident(incident: Incident):
    if incident.alert_id in INCIDENTS:
        raise HTTPException(status_code=400, detail="Incident already exists")
    INCIDENTS[incident.alert_id] = incident
    return incident

@router.patch("/api/incidents/{alert_id}", tags=["Incidents"])
async def update_incident(alert_id: str, req: IncidentUpdateRequest):
    incident = INCIDENTS.get(alert_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    if req.assigned_to is not None:
        incident.assigned_to = req.assigned_to
    if req.escalation_level is not None:
        incident.escalation_level = req.escalation_level
    if req.timeline_event is not None:
        incident.timeline.append(req.timeline_event)
    INCIDENTS[alert_id] = incident
    return incident

@router.delete("/api/incidents/{alert_id}", tags=["Incidents"])
async def delete_incident(alert_id: str):
    if alert_id not in INCIDENTS:
        raise HTTPException(status_code=404, detail="Incident not found")
    del INCIDENTS[alert_id]
    return {"ok": True}

@router.post("/api/incidents/{alert_id}/feedback", tags=["Incidents"])
async def add_incident_feedback(alert_id: str, feedback: IncidentFeedback):
    incident = INCIDENTS.get(alert_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    entry = feedback.dict()
    if not entry.get("timestamp"):
        entry["timestamp"] = datetime.utcnow().isoformat()
    incident.feedback.append(entry)
    INCIDENTS[alert_id] = incident
    return {"ok": True, "feedback": entry}
