from __future__ import annotations
import time
from app.agent.state import AgentState
from app.llm.factory import create_llm
from app.tools.knowledge_search import knowledge_search
from app.tools.station_query import station_query
from app.tools.route_query import route_query
TOOL_REGISTRY={"knowledge_search":knowledge_search,"station_query":station_query,"route_query":route_query}
class MetroAgentGraph:
    def __init__(self,llm=None,max_iterations=4): self.llm=llm or create_llm(); self.max_iterations=max_iterations
    def run_tools(self, question: str) -> AgentState:
        state:AgentState={"question":question,"tool_calls":[],"tool_results":[],"events":[],"iterations":0,"error":None}; started=time.perf_counter()
        try:
            for call in self.llm.plan(question)[:self.max_iterations]:
                state["iterations"]+=1; name=call.get("name"); args=call.get("arguments",{}); event={"type":"tool_call","tool":name,"arguments":args}; state["tool_calls"].append({"tool":name,"arguments":args})
                if name not in TOOL_REGISTRY: event["error"]="unknown tool"; state["events"].append(event); continue
                item = None
                for attempt in range(2):
                    try:
                        result=TOOL_REGISTRY[name](**args); item={"tool":name,"result":result,"attempt":attempt+1}
                        if isinstance(result,dict) and result.get("error"): item["error"]=result["error"]; event["error"]=result["error"]
                        else: event["result"]=result
                        break
                    except Exception as exc:
                        if attempt == 0:
                            state["events"].append({"type":"tool_retry","tool":name,"arguments":args})
                            continue
                        item={"tool":name,"result":{},"error":str(exc),"attempt":attempt+1}; event["error"]=str(exc)
                state["tool_results"].append(item); state["events"].append(event)
        except Exception as exc: state["error"]=str(exc); state["answer"]="抱歉，当前服务暂时不可用，请稍后重试。"
        state["events"].append({"type":"tools_complete","latency_ms":round((time.perf_counter()-started)*1000,2)}); return state
    def invoke(self,question:str)->AgentState:
        state = self.run_tools(question)
        started=time.perf_counter()
        if state.get("error"):
            state["answer"] = state.get("answer", "抱歉，当前服务暂时不可用，请稍后重试。")
        else:
            state["answer"] = self.llm.answer(question,state["tool_results"])
        state["events"].append({"type":"final","latency_ms":round((time.perf_counter()-started)*1000,2)}); return state
    def stream(self, question: str):
        """Yield answer tokens and a final state without running tools twice."""
        yield {"type": "status", "content": "正在思考并查询相关信息…"}
        state = self.run_tools(question)
        answer_parts = []
        if not state.get("error") and state.get("tool_calls"):
            yield {"type": "status", "content": "已完成信息查询，正在整理回答…"}
        if state.get("error"):
            answer = state.get("answer", "抱歉，当前服务暂时不可用，请稍后重试。")
            for char in answer:
                answer_parts.append(char)
                yield {"type": "token", "content": char}
        else:
            for token in self.llm.stream(question, state["tool_results"]):
                answer_parts.append(token)
                yield {"type": "token", "content": token}
        state["answer"] = "".join(answer_parts)
        yield {"type": "state", "state": state}
def build_graph(llm=None,max_iterations=4):
    """Build a LangGraph graph when installed, with a portable engine fallback."""
    engine = MetroAgentGraph(llm, max_iterations)
    try:
        from langgraph.graph import StateGraph, START, END
        workflow = StateGraph(AgentState)
        workflow.add_node("agent_loop", lambda state: engine.invoke(state["question"]))
        workflow.add_edge(START, "agent_loop")
        workflow.add_edge("agent_loop", END)
        return workflow.compile()
    except Exception:
        return engine
