from pathlib import Path
from app.core.config import get_settings
from app.rag.loader import load_documents
from app.rag.chunker import split_text
from app.rag.vectorstore import LocalVectorStore, ChromaVectorStore
def ingest(raw_dir: str|Path="data/raw", reset=True):
    s=get_settings()
    try: store=ChromaVectorStore(Path("data/processed")/"chroma_store.json", s.rag_collection)
    except Exception: store=LocalVectorStore(Path("data/processed")/"chroma_store.json",s.rag_collection)
    if reset: store.records=[]
    count=0
    for doc in load_documents(raw_dir):
        for idx,chunk in enumerate(split_text(doc["content"],s.rag_chunk_size,s.rag_chunk_overlap)):
            store.add(chunk,{**doc["metadata"],"chunk_id":idx}); count+=1
    store.persist(); return count
