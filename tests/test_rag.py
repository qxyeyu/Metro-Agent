from app.rag.chunker import split_text
from app.rag.ingest import ingest
from app.rag.retriever import retrieve
def test_chunker_validation():
    assert len(split_text("abcdef",3,1)) >= 2
def test_ingest_and_retrieve(tmp_path):
    n=ingest("data/raw"); assert n > 0; assert retrieve("老人 无障碍")
