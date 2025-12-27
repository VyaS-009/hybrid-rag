# app/core/sci_splitter.py
from pathlib import Path
import re
import jsonlines

TXT_DIR = Path("data/txt")
CHUNKS_FILE = Path("data/chunks/chunks.jsonl")
CHUNKS_FILE.parent.mkdir(parents=True, exist_ok=True)

TARGET_WORDS = 250
MAX_WORDS = 600

def chunk_paragraphs(text):
    paras = [p.strip() for p in re.split(r"\n{2,}", text) if p.strip()]
    chunks = []
    current = ""
    for p in paras:
        if len((current + " " + p).split()) <= TARGET_WORDS or not current:
            current = (current + "\n\n" + p).strip() if current else p
        else:
            chunks.append(current)
            current = p
    if current:
        chunks.append(current)
    # split very large
    final = []
    for c in chunks:
        words = c.split()
        if len(words) > MAX_WORDS:
            sentences = re.split(r'(?<=[.!?]) +', c)
            cur = ""
            for s in sentences:
                if len((cur + " " + s).split()) <= TARGET_WORDS:
                    cur = (cur + " " + s).strip() if cur else s
                else:
                    final.append(cur)
                    cur = s
            if cur:
                final.append(cur)
        else:
            final.append(c)
    return final

def run():
    total = 0
    with jsonlines.open(CHUNKS_FILE, mode="w") as writer:
        for f in TXT_DIR.glob("*.txt"):
            doc_id = f.stem
            text = f.read_text(encoding="utf-8")
            chunks = chunk_paragraphs(text)
            for i,c in enumerate(chunks):
                writer.write({"doc_id": doc_id, "chunk_index": i, "page_content": c})
                total += 1
    print("Wrote", total, "chunks to", CHUNKS_FILE)

if __name__ == "__main__":
    run()
