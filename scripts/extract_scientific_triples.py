# scripts/extract_scientific_triples.py
"""
Standalone script to extract triples for all chunks using the RE extractor.
Outputs JSON files to data/triples/<doc>_chunkX_triples.json
"""

import jsonlines
import json
from pathlib import Path
from app.core.re_extractor import extract_triples
from app.core.triple_canonicalizer import canonicalize_triple
TRIP_DIR = Path("data/triples")
TRIP_DIR.mkdir(parents=True, exist_ok=True)
CHUNKS_FILE = Path("data/chunks/chunks.jsonl")

def run():
    with jsonlines.open(CHUNKS_FILE) as reader:
        for obj in reader:
            doc = obj["doc_id"]
            idx = obj["chunk_index"]
            text = obj["page_content"]
            triples = extract_triples(text)
            canons = [canonicalize_triple(t) for t in triples]
            out = TRIP_DIR / f"{doc}_chunk{idx}_triples.json"
            out.write_text(json.dumps({"doc_id":doc,"chunk_index":idx,"triples":canons}, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"[OK] {doc} chunk {idx} → {len(canons)} triples")

if __name__ == "__main__":
    run()
