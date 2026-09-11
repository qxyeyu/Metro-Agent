from __future__ import annotations
import json
from pathlib import Path
from typing import Any
class LocalVectorStore:
    """Portable persistence fallback; can be replaced by Chroma without changing retriever API."""
    def __init__(self, path: str | Path, collection: str = "metro_knowledge"):
        self.path=Path(path); self.collection=collection; self.records=[]
        if self.path.exists():
            try: self.records=json.loads(self.path.read_text(encoding="utf-8"))
            except (ValueError,OSError): self.records=[]
    def persist(self):
        self.path.parent.mkdir(parents=True, exist_ok=True); self.path.write_text(json.dumps(self.records,ensure_ascii=False,indent=2),encoding="utf-8")
    def add(self, content: str, metadata: dict[str,Any]): self.records.append({"content":content,"metadata":metadata})
    def search(self, query: str, top_k=4, threshold=0.12, metadata_filter=None):
        q=set(query.lower()); scored=[]
        for rec in self.records:
            if metadata_filter and any(rec["metadata"].get(k)!=v for k,v in metadata_filter.items()): continue
            words=set(rec["content"].lower()); score=len(q & words)/max(1,len(q))
            if score>=threshold: scored.append({**rec,"score":round(score,4)})
        return sorted(scored,key=lambda x:x["score"],reverse=True)[:top_k]

class HashEmbedding:
    """Offline deterministic embedding used when no remote embedding API is configured."""
    def _one(self, text: str):
        vector = [0.0] * 64
        for i, ch in enumerate(text.lower()): vector[ord(ch) % 64] += 1.0
        norm = sum(x*x for x in vector) ** 0.5 or 1.0
        return [x / norm for x in vector]
    def embed_documents(self, texts): return [self._one(x) for x in texts]
    def embed_query(self, text): return self._one(text)

class ChromaVectorStore:
    """ChromaDB persistence with a local deterministic embedding fallback."""
    def __init__(self, path: str | Path, collection: str = "metro_knowledge"):
        import chromadb
        self.client = chromadb.PersistentClient(path=str(Path(path).parent / "chroma"))
        self.collection = self.client.get_or_create_collection(collection)
        self.embedding = HashEmbedding()
    @property
    def records(self): return []
    @records.setter
    def records(self, value):
        if value == []:
            try:
                ids = self.collection.get().get("ids", [])
                if ids: self.collection.delete(ids=ids)
            except Exception: pass
    def persist(self): return None
    def add(self, content, metadata):
        import uuid
        self.collection.add(ids=[str(uuid.uuid4())], documents=[content], metadatas=[metadata], embeddings=[self.embedding.embed_query(content)])
    def search(self, query, top_k=4, threshold=0.12, metadata_filter=None):
        kwargs = {"query_embeddings": [self.embedding.embed_query(query)], "n_results": top_k}
        if metadata_filter: kwargs["where"] = metadata_filter
        out = self.collection.query(**kwargs); results=[]
        for doc, meta, dist in zip(out.get("documents", [[]])[0], out.get("metadatas", [[]])[0], out.get("distances", [[]])[0]):
            score = round(1.0 / (1.0 + float(dist)), 4)
            if score >= threshold: results.append({"content": doc, "metadata": meta, "score": score})
        return results
