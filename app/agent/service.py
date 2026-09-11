from app.agent.graph import build_graph, MetroAgentGraph
from app.core.config import get_settings
class AgentService:
    def __init__(self):
        settings = get_settings()
        self.engine = MetroAgentGraph(max_iterations=settings.max_agent_iterations)
        self.graph=build_graph(self.engine.llm, max_iterations=settings.max_agent_iterations)
    def chat(self,message:str,session_id=None)->dict:
        payload={"question":message} if hasattr(self.graph, "get_graph") else message
        state=self.graph.invoke(payload); sources=[]
        for item in state["tool_results"]:
            result=item.get("result",{}); hits=result.get("results",[]) if isinstance(result,dict) else []
            sources.extend({k:h.get(k) for k in ("title","source","category","relevance")} for h in hits)
        latency=next((e["latency_ms"] for e in reversed(state["events"]) if e.get("type")=="final"),0)
        return {"answer":state.get("answer",""),"sources":sources,"tool_calls":state["tool_calls"],"events":state["events"],"error":state.get("error"),"latency_ms":latency,"session_id":session_id}
    def stream_chat(self, message: str, session_id=None):
        """Yield token events followed by the same metadata returned by chat()."""
        tokens = []
        final_state = None
        for event in self.engine.stream(message):
            if event["type"] == "status":
                yield event
            elif event["type"] == "token":
                tokens.append(event["content"])
                yield {"type": "token", "content": event["content"]}
            else:
                final_state = event["state"]
        state = final_state or {"tool_results": [], "tool_calls": [], "events": [], "error": "stream failed"}
        state["answer"] = "".join(tokens)
        sources=[]
        for item in state.get("tool_results", []):
            result=item.get("result",{}); hits=result.get("results",[]) if isinstance(result,dict) else []
            sources.extend({k:h.get(k) for k in ("title","source","category","relevance")} for h in hits)
        latency=next((e["latency_ms"] for e in reversed(state.get("events",[])) if e.get("type") in ("final", "tools_complete")),0)
        yield {"type":"done","result":{"answer":state["answer"],"sources":sources,"tool_calls":state.get("tool_calls",[]),"events":state.get("events",[]),"error":state.get("error"),"latency_ms":latency,"session_id":session_id}}
