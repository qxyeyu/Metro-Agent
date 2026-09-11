import streamlit as st
from app.agent.service import AgentService
st.set_page_config(page_title="地铁乘客智能服务 Agent", page_icon="🚇", layout="centered")
st.title("地铁乘客智能服务 Agent")
st.caption("个人 AI 应用实践演示｜知识与路线数据均有明确来源或 DEMO 标记")
if "messages" not in st.session_state: st.session_state.messages=[]
for m in st.session_state.messages:
    with st.chat_message(m["role"]): st.markdown(m["content"])
question=st.chat_input("例如：我带老人从杭州东站去武林广场，怎么坐？")
if question:
    previous_messages = st.session_state.messages[-6:]
    st.session_state.messages.append({"role":"user","content":question})
    with st.chat_message("user"): st.markdown(question)
    service = AgentService()
    agent_question = question
    if previous_messages and "从" not in question and any(word in question for word in ("怎么走", "怎么坐", "路线", "去", "那里", "这个")):
        history_text = "\n".join(
            f"{'用户' if item['role'] == 'user' else '助手'}：{item['content']}"
            for item in previous_messages
        )
        agent_question = (
            f"最近对话历史：\n{history_text}\n"
            f"当前追问：{question}\n"
            "历史内容只用于指代消歧，不作为事实依据；事实仍必须调用工具核验。"
            "如果当前追问没有重新提供出发站，请在确实属于同一行程时沿用历史出发站；"
            "如果无法确定，请先向用户确认出发站。"
        )
    with st.chat_message("assistant"):
        answer_box = st.empty()
        answer_box.markdown("💭 正在思考并查询相关信息…")
        answer = ""
        result = None
        try:
            for event in service.stream_chat(agent_question):
                if event["type"] == "status":
                    answer_box.markdown(f"💭 {event['content']}")
                elif event["type"] == "token":
                    answer += event["content"]
                    answer_box.markdown(answer)
                elif event["type"] == "done":
                    result = event["result"]
        except Exception as exc:
            result = {"answer": "", "tool_calls": [], "sources": [], "latency_ms": 0, "error": str(exc)}
            answer_box.error(str(exc))
        with st.expander("工具调用与来源"):
            st.json({"tool_calls":result["tool_calls"],"sources":result["sources"],"latency_ms":result["latency_ms"],"error":result["error"]})
    st.session_state.messages.append({"role":"assistant","content":answer})
