# app/core/triple_canonicalizer.py
import re
from hashlib import md5

def normalize_text(t: str) -> str:
    t = t.strip()
    t = re.sub(r"\s+", " ", t)
    return t

def canonicalize(tr):
    head = normalize_text(tr.get("head",""))
    relation = normalize_text(tr.get("relation",""))
    tail = normalize_text(tr.get("tail",""))
    key = f"{head}|||{relation}|||{tail}"
    tid = md5(key.encode("utf-8")).hexdigest()
    return {"id": tid, "head": head, "relation": relation, "tail": tail, "confidence": tr.get("confidence", 0.5)}
