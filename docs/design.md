# Design

The first phase is intentionally a single Agent. Mock/static data is explicitly labelled and never presented as official or real-time. The LLM factory isolates provider configuration; ingestion preserves source metadata. A later phase may swap the lexical local store for Chroma embeddings without changing the tool contract.
