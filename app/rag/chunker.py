def split_text(text: str, chunk_size: int = 600, chunk_overlap: int = 80) -> list[str]:
    if chunk_size <= 0 or chunk_overlap < 0 or chunk_overlap >= chunk_size: raise ValueError("chunk_size must be positive and overlap smaller")
    text = " ".join(text.split()); chunks=[]; start=0
    while start < len(text):
        end=min(len(text), start+chunk_size); chunks.append(text[start:end])
        if end == len(text): break
        start=end-chunk_overlap
    return chunks
