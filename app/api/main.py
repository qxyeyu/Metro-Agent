import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from app.api.schemas import ChatRequest, ChatResponse
from app.agent.service import AgentService
from app.core.config import get_settings
app = FastAPI(title="Metro Passenger Service Agent", version="0.1.0")
service = AgentService()
@app.get("/health")
def health():
    settings = get_settings()
    return {
        "status": "ok",
        "provider": settings.llm_provider,
        "model": settings.llm_model,
        "planner_model": settings.llm_planner_model or settings.llm_model,
        "api_configured": bool(settings.openai_api_key),
    }
@app.get("/api/stats")
def stats(): return {"name":"metro-passenger-agent","mode":"single-agent","knowledge_documents":"demo-only","note":"No production usage metrics are claimed."}
@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try: return service.chat(request.message, request.session_id)
    except Exception as exc: raise HTTPException(status_code=500, detail="agent service unavailable") from exc

@app.post("/api/chat/stream")
def chat_stream(request: ChatRequest):
    def events():
        try:
            for event in service.stream_chat(request.message, request.session_id):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'type':'error','message':str(exc)}, ensure_ascii=False)}\n\n"
    return StreamingResponse(events(), media_type="text/event-stream")
