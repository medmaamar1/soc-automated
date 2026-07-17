import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException
from app_state import USERS_DB

router = APIRouter()
log = logging.getLogger(__name__)

@router.get("/api/users", tags=["Users"])
async def get_users():
    return USERS_DB

@router.get("/api/users/stats", tags=["Users"])
async def get_user_stats():
    return {
        "total_users": len(USERS_DB),
        "active_users": len([u for u in USERS_DB if u["status"] == "active"]),
        "admin_users": len([u for u in USERS_DB if u["role"] == "admin"]),
        "by_role": {"admin": 1, "analyst": 2, "readonly": 1, "guest": 1}
    }

@router.post("/api/users", tags=["Users"])
async def create_user(payload: dict):
    new_user = {
        "id": max(u["id"] for u in USERS_DB) + 1,
        "username": payload["username"],
        "email": payload["email"],
        "full_name": payload.get("full_name", ""),
        "role": payload["role"],
        "roles": [payload["role"]],
        "status": "active",
        "created_at": datetime.utcnow().isoformat(),
    }
    USERS_DB.append(new_user)
    return new_user

@router.put("/api/users/{user_id}", tags=["Users"])
async def update_user(user_id: int, payload: dict):
    for user in USERS_DB:
        if user["id"] == user_id:
            user.update({k: v for k, v in payload.items() if v is not None})
            return user
    raise HTTPException(status_code=404, detail="User not found")

@router.delete("/api/users/{user_id}", tags=["Users"])
async def delete_user(user_id: int):
    global USERS_DB
    USERS_DB = [u for u in USERS_DB if u["id"] != user_id]
    return {"success": True}

# wazuh-prefixed aliases for frontend api.ts compatibility
@router.get("/api/wazuh/users", tags=["Users"])
async def get_users_wazuh():
    return USERS_DB

@router.get("/api/wazuh/users/stats", tags=["Users"])
async def get_user_stats_wazuh():
    return await get_user_stats()

@router.post("/api/wazuh/users", tags=["Users"])
async def create_user_wazuh(payload: dict):
    return await create_user(payload)

@router.put("/api/wazuh/users/{user_id}", tags=["Users"])
async def update_user_wazuh(user_id: int, payload: dict):
    return await update_user(user_id, payload)

@router.delete("/api/wazuh/users/{user_id}", tags=["Users"])
async def delete_user_wazuh(user_id: int):
    return await delete_user(user_id)
