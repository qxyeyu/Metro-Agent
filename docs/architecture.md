# Architecture

```mermaid
flowchart LR
 U[User] --> S[Streamlit]
 S --> F[FastAPI]
 F --> A[LangGraph-style Single Agent]
 A --> L[LLM Factory: Mock / OpenAI-compatible]
 A --> T1[knowledge_search]
 A --> T2[station_query]
 A --> T3[route_query]
 T1 --> R[RAG Retriever]
 R --> C[(ChromaDB / local fallback)]
 T2 --> D[(stations.json)]
 T3 --> Q[(routes.json)]
```

Agent loop is bounded by `MAX_AGENT_ITERATIONS`, records tool arguments/results and returns a safe fallback on errors.
