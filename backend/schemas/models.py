from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class AuditLogEntry(BaseModel):
    timestamp: str
    user: str
    action: str
    resource: str
    details: Optional[dict] = None

class IncidentTimelineEvent(BaseModel):
    time: str
    event: str
    user: str

class IncidentFeedback(BaseModel):
    user: Optional[str] = None
    type: str
    comment: Optional[str] = None
    timestamp: Optional[str] = None

class Incident(BaseModel):
    alert_id: str
    timestamp: str
    severity: str
    detection_type: str
    technique_ids: List[str]
    indicators: Dict[str, Any]
    confidence_score: float
    raw_log: str
    explanation: Dict[str, Any]
    recommended_actions: List[Dict[str, Any]]
    assigned_to: Optional[str] = None
    escalation_level: Optional[str] = None
    timeline: List[IncidentTimelineEvent] = []
    feedback: List[dict] = []

class IncidentUpdateRequest(BaseModel):
    assigned_to: Optional[str] = None
    escalation_level: Optional[str] = None
    timeline_event: Optional[IncidentTimelineEvent] = None

class PredictRequest(BaseModel):
    features: list[float]

class AgentCreateRequest(BaseModel):
    name: str
    ip: str | None = None

class AgentGroupUpdateRequest(BaseModel):
    group_id: str

class AgentDeleteResponse(BaseModel):
    affected_items: list | None = None
    total_affected_items: int | None = None
    total_failed_items: int | None = None
    failed_items: list | None = None
    message: str | None = None
    error: int | None = None
