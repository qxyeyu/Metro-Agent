from typing import Any
from app.rag.retriever import retrieve
NAME="knowledge_search"
DESCRIPTION="查询地铁乘客服务、票务、安全、无障碍等知识。规则/服务问题使用；不负责路线或实时状态。返回内容、来源和相关度。"
def knowledge_search(query: str, top_k: int=4, relevance_threshold: float|None=None, category: str|None=None)->dict[str,Any]:
    if not isinstance(query,str) or not query.strip(): return {"results":[],"error":"query 不能为空"}
    hits=retrieve(query,top_k,relevance_threshold,{"category":category} if category else None)
    return {"results":[{"content":h["content"],"source":h["metadata"].get("source"),"title":h["metadata"].get("title"),"category":h["metadata"].get("category"),"relevance":h["score"]} for h in hits],"message":"未检索到足够可信的知识" if not hits else "ok"}
