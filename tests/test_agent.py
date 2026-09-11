from fastapi.testclient import TestClient
from app.agent.service import AgentService
from app.api.main import app
from app.llm.factory import OpenAICompatibleLLM
def test_multi_tool_agent():
    r=AgentService().chat("我带老人从杭州东站去武林广场站，怎么坐？需要注意什么？")
    assert {x["tool"] for x in r["tool_calls"]} == {"route_query","knowledge_search"}
    assert "静态 DEMO" in r["answer"] and r["latency_ms"] >= 0
def test_api_health_and_chat():
    c=TestClient(app); assert c.get("/health").status_code == 200
    r=c.post("/api/chat",json={"message":"杭州东站有哪些出入口？"}); assert r.status_code == 200 and r.json()["tool_calls"]

def test_empty_retrieval_is_not_presented_as_a_fact():
    answer = OpenAICompatibleLLM._grounding_fallback([{"tool": "knowledge_search", "result": {"results": []}}])
    assert answer and "知识库" in answer and "不能直接判断" in answer
