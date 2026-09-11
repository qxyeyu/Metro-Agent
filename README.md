# 地铁乘客智能服务 Agent

一个面向杭州地铁乘客服务场景的单 Agent 技术演示，覆盖 LLM API、Prompt Engineering、RAG、Tool Calling、FastAPI、Streamlit 和 pytest。

## 项目简介

用户可以自然语言咨询乘客规则/服务、站点结构化信息和基础路线；复杂问题会连续调用路线、站点与知识工具并汇总回答。项目为个人 AI 应用实践，知识资料来自公开信息或明确标记的 DEMO，仅用于技术演示。

## 快速启动

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python scripts/ingest_knowledge.py
uvicorn app.api.main:app --reload
```

API: `POST /api/chat`，健康检查: `GET /health`。前端另开终端运行 `streamlit run frontend/streamlit_app.py`。

Windows 下也可以双击 `start_project.bat`：它会在首次缺少索引时从 `data/raw/` 构建知识库，并在两个独立终端启动 API 与 Streamlit。


模型调用分为两步：先由已配置的模型进行原生 tool calling，选择 `knowledge_search`、`station_query` 或 `route_query`；工具返回结果后，再由同一模型生成最终回答。Streamlit 前端按 token 流式显示，API 另提供 `POST /api/chat/stream` SSE 接口。

延迟优化建议：演示环境可把 `LLM_MODEL` 和 `LLM_PLANNER_MODEL` 都设为服务端支持的 Flash 模型；
模型名称必须以当前 MaaS/OpenAI-compatible 端点实际支持的列表为准。

## 知识库与评估

将经过核验的 Markdown 放入 `data/raw/`，按 metadata 规范填写后运行 ingestion。`python -m evaluation.evaluator` 运行 100 条数据的工具选择、参数、检索和任务成功率评估；未运行前不声称准确率。

每次新增、删除或修改 `data/raw/*.md` 后，运行 `rebuild_knowledge.bat`（或 `python scripts/ingest_knowledge.py`）重新切分、生成 embedding 并覆盖 Chroma 索引。只放入 Markdown 而不运行该步骤，`knowledge_search` 不会检索到新内容。

更新官网快照（需要网络）可运行 `python scripts/fetch_official_knowledge.py`，它会保存官方文章、线网描述、261 条站点快照及其来源 metadata；完成后再运行 ingestion。

