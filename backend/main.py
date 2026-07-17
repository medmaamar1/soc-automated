"""
main.py
-------
SOC Automated — FastAPI backend.
"""
import os
import sys
import logging
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure the backend package directory is on sys.path so internal imports
# (from routers, schemas, app_state) work regardless of how main is loaded.
_backend_dir = os.path.dirname(os.path.abspath(__file__))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger(__name__)

app = FastAPI(title="SOC Automated API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from routers.system import router as system_router
from routers.alerts import router as alerts_router
from routers.dashboard import router as dashboard_router
from routers.incidents import router as incidents_router
from routers.logs import router as logs_router
from routers.mitre import router as mitre_router
from routers.rules import router as rules_router
from routers.users import router as users_router
from routers.wazuh import router as wazuh_router

app.include_router(system_router)
app.include_router(alerts_router)
app.include_router(dashboard_router)
app.include_router(incidents_router)
app.include_router(logs_router)
app.include_router(mitre_router)
app.include_router(rules_router)
app.include_router(users_router)
app.include_router(wazuh_router)

log.info("App initialized with %d route groups", 9)
