import os
import json
import time
import logging
import queue
import threading
from typing import Optional
import requests
import joblib
import numpy as np
from datetime import datetime, timedelta
from dotenv import load_dotenv
from integrations.wazuh_client import WazuhClient
from services.log_processor import LogProcessor
from schemas.models import AuditLogEntry

load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

# Shared service instances
wazuh = WazuhClient()
processor = LogProcessor()

# ML model
_DEFAULT_MODEL_PATH = os.path.join(
    os.path.dirname(__file__), "..", "anomaly_detection_model",
    "data", "training", "rf_model.pkl",
)
MODEL_PATH = os.environ.get("ML_MODEL_PATH", _DEFAULT_MODEL_PATH)

def _create_default_model(path):
    try:
        from sklearn.ensemble import RandomForestClassifier
        X = np.array([[0,0,0,0],[1,1,1,1],[0.5,0.5,0.5,0.5]])
        y = [0, 1, 0]
        m = RandomForestClassifier(n_estimators=10)
        m.fit(X, y)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(m, path)
        log.info("Created default ML model at %s", path)
        return m
    except Exception as exc:
        log.warning("Failed to create default ML model: %s", exc)
        return None

def _load_model(path):
    normed = os.path.normpath(path)
    if os.path.exists(normed) and os.path.isfile(normed):
        try:
            mdl = joblib.load(normed)
            log.info("ML model loaded from %s", normed)
            return mdl
        except Exception as exc:
            log.warning("Failed to load ML model: %s", exc)
    else:
        log.warning("ML model not found at %s — creating default.", normed)
        return _create_default_model(normed)

model = _load_model(MODEL_PATH)

# In-memory stores
AUDIT_LOG = []
INCIDENTS: dict = {}
CUSTOM_RULES_DB = []

USERS_DB = [
    {"id": 1, "username": "admin", "email": "admin@soc.local", "role": "admin", "roles": ["admin"], "status": "active", "created_at": "2026-01-01", "last_login": "2026-04-13"},
    {"id": 2, "username": "analyst1", "email": "analyst1@soc.local", "full_name": "John Smith", "role": "analyst", "roles": ["analyst"], "status": "active", "created_at": "2026-02-15", "last_login": "2026-04-12"},
    {"id": 3, "username": "analyst2", "email": "analyst2@soc.local", "full_name": "Jane Doe", "role": "analyst", "roles": ["analyst"], "status": "inactive", "created_at": "2026-02-20", "last_login": "2026-03-01"},
    {"id": 4, "username": "readonly", "email": "readonly@soc.local", "role": "readonly", "roles": ["readonly"], "status": "active", "created_at": "2026-03-01"},
    {"id": 5, "username": "guest", "email": "guest@soc.local", "role": "guest", "roles": ["guest"], "status": "locked", "created_at": "2026-03-10"},
]

# RAG bridge config
RAG_BRAIN_URL = os.environ.get("RAG_BRAIN_URL", "http://localhost:8503")
RAG_TRIGGER_LEVEL = 12

# Alert event queue (real-time SSE)
alert_event_queue = queue.Queue()

def _forward_to_rag(payload: dict) -> None:
    try:
        resp = requests.post(
            f"{RAG_BRAIN_URL}/alert",
            json=payload,
            timeout=5,
        )
        resp.raise_for_status()
        log.info("[RAG] Forwarded alert %s — status %s", payload.get("alert_id"), resp.status_code)
    except Exception as exc:
        log.warning("[RAG] Forward failed for alert %s: %s", payload.get("alert_id"), exc)

def _severity_label(level: int) -> str:
    if level >= 12: return "Critical"
    if level >= 10: return "High"
    if level >= 7:  return "Medium"
    return "Low"

def log_audit_action(user: str, action: str, resource: str, details: Optional[dict] = None):
    entry = AuditLogEntry(
        timestamp=datetime.utcnow().isoformat(),
        user=user,
        action=action,
        resource=resource,
        details=details or {},
    )
    AUDIT_LOG.append(entry)

# Background alert producer thread
def alert_event_producer():
    last_alert_ids = set()
    while True:
        try:
            alerts = wazuh.get_alerts(limit=5, min_level=3, time_range="1h")
            new_alerts = [a for a in alerts if a.get("id") not in last_alert_ids]
            for alert in new_alerts:
                alert_event_queue.put(alert)
                last_alert_ids.add(alert.get("id"))
            if len(last_alert_ids) > 100:
                last_alert_ids = set(list(last_alert_ids)[-50:])
        except Exception as exc:
            log.warning(f"Alert event producer error: {exc}")
        finally:
            time.sleep(5)

producer_thread = threading.Thread(target=alert_event_producer, daemon=True)
producer_thread.start()
