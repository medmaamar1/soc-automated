from fastapi import APIRouter, HTTPException, Request
from schemas.models import PredictRequest, AuditLogEntry
from app_state import model, AUDIT_LOG, log_audit_action

router = APIRouter()

@router.get("/api/health", tags=["System"])
def health():
    return {"ok": True, "model_loaded": model is not None}

@router.get("/api/audit/logs", tags=["Audit"])
async def get_audit_logs(limit: int = 100):
    return AUDIT_LOG[-limit:][::-1]

@router.post("/api/audit/logs", tags=["Audit"])
async def add_audit_log(entry: AuditLogEntry):
    AUDIT_LOG.append(entry)
    return {"ok": True}

@router.post("/api/predict", tags=["ML"])
def predict(req: PredictRequest):
    if model is None:
        raise HTTPException(status_code=503, detail="ML model not loaded. Check ML_MODEL_PATH.")
    try:
        import numpy as np
        arr = np.array(req.features, dtype=float).reshape(1, -1)
        pred = model.predict(arr).tolist()
        proba = model.predict_proba(arr).tolist() if hasattr(model, "predict_proba") else None
        return {"prediction": pred, "probabilities": proba}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.post("/api/brain/chat", tags=["AI"])
async def brain_chat(req: Request):
    data = await req.json()
    message = data.get("message", "")
    system_prompt = data.get("systemPrompt", "")
    thread_id = data.get("threadId", "default-thread")
    import logging
    log = logging.getLogger(__name__)
    log.info("[AI DEBUG] Incoming /api/brain/chat: message=%r", message)
    try:
        from ai_agent import create_soc_agent
        from langchain_core.messages import HumanMessage, SystemMessage
        agent = create_soc_agent()
        messages = []
        strong_persona = (
            "You are an elite AI Security Operations Center (SOC) Analyst and Incident Responder. "
            "You have direct access to a Wazuh SIEM through your tools. "
            "Your persona is highly analytical, decisive, and investigative. "
            "When asked to analyze or investigate, immediately use your tools to pull real-time data, vulnerabilities, FIM, or logs. "
            "Generate actionable intelligence reports. Do not make excuses about lacking data; use your tools to find it. "
            "If a threat is critical, recommend or execute active response triggers."
        )
        if system_prompt:
            messages.append(SystemMessage(content=strong_persona + "\n\nAdditional Context:\n" + system_prompt))
        else:
            messages.append(SystemMessage(content=strong_persona))
        messages.append(HumanMessage(content=message))
        log.info(f"[AI DEBUG] Invoking LangGraph agent for thread {thread_id}...")
        result = agent.invoke(
            {"messages": messages},
            config={"configurable": {"thread_id": thread_id}}
        )
        final_reply = result["messages"][-1].content
        return {"reply": final_reply}
    except Exception as exc:
        log.error("[AI DEBUG] Chat error: %s", exc)
        return {"reply": f"[AI error] {exc}"}
