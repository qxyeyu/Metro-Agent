from pathlib import Path
from app.core.config import get_settings
from app.rag.vectorstore import LocalVectorStore, ChromaVectorStore
def get_store():
    s=get_settings()
    try: return ChromaVectorStore(Path("data/processed")/"chroma_store.json", s.rag_collection)
    except Exception: return LocalVectorStore(Path("data/processed")/"chroma_store.json",s.rag_collection)
def retrieve(query, top_k=None, threshold=None, metadata_filter=None):
    s=get_settings(); return get_store().search(query, top_k or s.rag_top_k, threshold if threshold is not None else s.rag_relevance_threshold, metadata_filter)
