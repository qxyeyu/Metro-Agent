from __future__ import annotations
from typing import Any
import json
from pathlib import Path
from collections.abc import Iterator

class MockLLM:
    """Deterministic local provider for tests and demos without an API key."""
    def plan(self, question: str) -> list[dict[str, Any]]:
        q = question.lower(); calls: list[dict[str, Any]] = []
        station = any(x in q for x in ("出入口", "几条线路", "线路", "无障碍设施", "站点信息", "服务设施"))
        knowledge = any(x in q for x in ("可以带", "携带", "儿童", "老人", "安全", "禁止", "无障碍", "注意事项", "票", "折叠自行车"))
        names = [x for x in ("杭州东站", "武林广场站", "凤起路站", "龙翔桥站", "火车东站") if x in question]
        try:
            official = json.loads(Path("data/official_stations.json").read_text(encoding="utf-8"))
            names += [x["station_name"] for x in official if x.get("station_name") and x["station_name"] in question]
        except (OSError, ValueError, KeyError):
            pass
        names = list(dict.fromkeys(names))
        route = len(names) >= 2 and any(x in q for x in ("怎么坐", "路线", "去", "到", "换乘"))
        if route and len(names) >= 2:
            calls.append({"name": "route_query", "arguments": {"origin": names[0], "destination": names[1], "preference": "fewest_transfers"}})
        if station and names:
            calls.append({"name": "station_query", "arguments": {"station_name": names[0]}})
        if knowledge:
            calls.append({"name": "knowledge_search", "arguments": {"query": question}})
        return calls
    def answer(self, question: str, results: list[dict[str, Any]]) -> str:
        if not results: return "我目前只支持杭州地铁乘客服务、站点信息和基础路线咨询。请补充具体站点或服务问题。"
        parts = []
        for r in results:
            if r.get("error"): parts.append(str(r["error"])); continue
            if r["tool"] == "route_query":
                d = r["result"]
                stops = list(d.get("stops", []))
                if stops and stops[0].rstrip("站") == d["origin"].rstrip("站"): stops = stops[1:]
                if stops and stops[-1].rstrip("站") == d["destination"].rstrip("站"): stops = stops[:-1]
                middle = (" -> " + " -> ".join(stops)) if stops else ""
                notice = d.get("data_notice", "static demo data")
                if notice == "static demo data": notice = "静态 DEMO（static demo data）"
                access = f"；{d['access_note']}" if d.get("access_note") else ""
                parts.append(f"推荐路线：{d['origin']}{middle} -> {d['destination']}（{d['transfers']} 次换乘）{access}。数据说明：{notice}，不代表实时运营状态。")
            elif r["tool"] == "station_query":
                d = r["result"]; parts.append(f"{d['station_name']}：线路 {', '.join(d['lines'])}；出入口 {', '.join(d['exits'])}；无障碍设施：{d['accessibility']}。")
            else:
                hits = r["result"].get("results", [])
                if hits:
                    refs = " ".join(h["content"] for h in hits[:2])
                    citations = "；".join(f"{h.get('title', '未命名')}（{h.get('source', '未知来源')}）" for h in hits[:2])
                    parts.append(f"知识库参考：{refs}\n来源：{citations}")
                else:
                    parts.append("未检索到足够可信的知识，暂时无法确认该规则。")
        return "\n\n".join(parts)

    def stream(self, question: str, results: list[dict[str, Any]]) -> Iterator[str]:
        """Keep the local demo responsive even when no remote model is configured."""
        answer = self.answer(question, results)
        for char in answer:
            yield char

class OpenAICompatibleLLM:
    TOOL_SCHEMAS = [
        {"type": "function", "function": {"name": "knowledge_search", "description": "查询杭州地铁票务、安全、无障碍和乘客服务规则。", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
        {"type": "function", "function": {"name": "station_query", "description": "查询已收录杭州地铁站点的线路、出入口、无障碍和服务设施。", "parameters": {"type": "object", "properties": {"station_name": {"type": "string"}}, "required": ["station_name"]}}},
        {"type": "function", "function": {"name": "route_query", "description": "查询杭州地铁基础路线；origin/destination 可以是站名，也可以是官方站点描述中提到的周边商场、学校等 POI，工具会尝试解析到关联车站。路线不是实时运营数据。", "parameters": {"type": "object", "properties": {"origin": {"type": "string"}, "destination": {"type": "string"}, "preference": {"type": "string", "enum": ["fewest_transfers", "shortest"]}}, "required": ["origin", "destination"]}}},
    ]

    def __init__(self, settings):
        try:
            from langchain_openai import ChatOpenAI
        except ImportError as exc:
            raise RuntimeError("使用 openai provider 需要安装 langchain-openai") from exc
        client_kwargs = {"api_key": settings.openai_api_key, "base_url": settings.openai_base_url, "temperature": 0}
        self.client = ChatOpenAI(model=settings.llm_model, **client_kwargs)
        planner_model = settings.llm_planner_model or settings.llm_model
        self.planner_client = self.client if planner_model == settings.llm_model else ChatOpenAI(model=planner_model, **client_kwargs)
    def plan(self, question: str):
        """Use the provider's native tool-calling interface to select tools."""
        response = self.planner_client.bind_tools(self.TOOL_SCHEMAS).invoke(
            "你是杭州地铁 Agent 的工具规划器。需要查询事实时调用工具；如果信息不足，先不要臆造参数。"
            "路线查询必须同时有明确起点和终点；只有一个站点时不要调用 route_query。"
            f"\n用户问题：{question}"
        )
        calls = []
        for call in getattr(response, "tool_calls", []) or []:
            name = call.get("name")
            args = call.get("args", {})
            if name in {"knowledge_search", "station_query", "route_query"}:
                calls.append({"name": name, "arguments": args})
        return calls
    @staticmethod
    def _grounding_fallback(results: list[dict[str, Any]]) -> str | None:
        """Prevent a model from turning an empty retrieval result into invented rules."""
        if not results:
            return None
        has_grounded_result = False
        for item in results:
            if item.get("error"):
                continue
            result = item.get("result", {})
            if item.get("tool") == "knowledge_search":
                if result.get("results"):
                    has_grounded_result = True
            elif isinstance(result, dict) and not result.get("error"):
                has_grounded_result = True
        if has_grounded_result:
            return None
        return (
            "我在当前杭州地铁官方知识库中没有检索到足以确认该问题的具体规则，"
            "因此不能直接判断补票条件、金额或线上办理流程。请到出站闸机旁客服中心咨询，"
            "并以杭州地铁官网和车站工作人员的最新处理为准。"
        )

    @staticmethod
    def _prompt(question: str, results: list[dict[str, Any]]) -> str:
        return (
            "你是杭州地铁乘客服务助手。请用中文回答用户问题。\n"
            "要求：回答事实规则时只能使用工具结果；如果工具结果为空或没有来源，必须明确说知识库未检索到，"
            "不能根据常识补写具体流程、金额、官方 App/小程序入口或‘通常需要’等未经来源支持的结论；"
            "不得编造实时运营信息；路线数据若标记为静态 DEMO，必须明确说明。\n"
            f"用户问题：{question}\n"
            f"工具结果（仅可据此确认事实）：{json.dumps(results, ensure_ascii=False)}"
        )

    def answer(self, question: str, results: list[dict[str, Any]]) -> str:
        fallback = self._grounding_fallback(results)
        if fallback:
            return fallback
        response = self.client.invoke(self._prompt(question, results))
        return response.content if isinstance(response.content, str) else str(response.content)

    def stream(self, question: str, results: list[dict[str, Any]]) -> Iterator[str]:
        fallback = self._grounding_fallback(results)
        if fallback:
            for char in fallback:
                yield char
            return
        for chunk in self.client.stream(self._prompt(question, results)):
            content = getattr(chunk, "content", "")
            if isinstance(content, str) and content:
                yield content

def create_llm(settings=None):
    from app.core.config import get_settings
    settings = settings or get_settings()
    provider = settings.llm_provider.lower()
    if provider in ("openai", "qwen", "dashscope") and settings.openai_api_key:
        return OpenAICompatibleLLM(settings)
    if provider in ("openai", "qwen", "dashscope") and not settings.openai_api_key:
        raise RuntimeError(
            f"LLM_PROVIDER={settings.llm_provider} 但未配置 OPENAI_API_KEY；"
            "请在项目根目录 .env 中填写 API Key，或将 LLM_PROVIDER 改为 mock。"
        )
    return MockLLM()
