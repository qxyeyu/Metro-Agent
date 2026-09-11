from pathlib import Path
from typing import Any
import re
def load_documents(raw_dir: str | Path) -> list[dict[str, Any]]:
    docs = []
    for path in sorted(Path(raw_dir).glob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        text = path.read_text(encoding="utf-8")
        meta = {"title": path.stem, "source": str(path), "url": "", "retrieved_at": "", "category": "other"}
        for key in meta:
            m = re.search(rf"^{key}:\s*(.+)$", text, re.MULTILINE | re.IGNORECASE)
            if m: meta[key] = m.group(1).strip()
        body = re.sub(r"^\w+:.*$", "", text, flags=re.MULTILINE).strip()
        docs.append({"content": body, "metadata": meta})
    return docs
