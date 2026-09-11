from pydantic import BaseModel, Field
class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str | None = None
class Source(BaseModel):
    title: str | None = None
    source: str | None = None
    category: str | None = None
    relevance: float | None = None
class ChatResponse(BaseModel):
    answer: str
    sources: list[Source] = Field(default_factory=list)
    tool_calls: list[dict] = Field(default_factory=list)
    latency_ms: float
    error: str | None = None
    session_id: str | None = None
