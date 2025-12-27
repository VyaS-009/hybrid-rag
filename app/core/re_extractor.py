# app/core/re_extractor.py
from app.core.scispacy_ner import extract_entities
import re

PATTERNS = [
    (r"(?P<head>[\w\-\s]+) (?:is a|is an|are) (?:type of|kind of)? (?P<tail>[\w\-\s]+)", "IS_A"),
    (r"(?P<head>[\w\-\s]+) uses (?P<tail>[\w\-\s]+)", "USES"),
    (r"(?P<head>[\w\-\s]+) is based on (?P<tail>[\w\-\s]+)", "BASED_ON"),
    (r"(?P<head>[\w\-\s]+) improves (?P<tail>[\w\-\s]+)", "IMPROVES"),
    (r"(?P<head>[\w\-\s]+) outperforms (?P<tail>[\w\-\s]+)", "OUTPERFORMS"),
]

def find_relations(text: str):
    triples = []
    s = text.replace("\n", " ")
    for pat, rel in PATTERNS:
        for m in re.finditer(pat, s, flags=re.IGNORECASE):
            h = m.group("head").strip()
            t = m.group("tail").strip()
            triples.append({"head": h, "relation": rel, "tail": t, "confidence": 0.6})
    return triples

def extract_triples(text: str):
    ents = extract_entities(text)
    triples = find_relations(text)
    # simple normalization using entity matches
    for tr in triples:
        for e in ents:
            if e["text"].lower() in tr["head"].lower() or tr["head"].lower() in e["text"].lower():
                tr["head"] = e["text"]
            if e["text"].lower() in tr["tail"].lower() or tr["tail"].lower() in e["text"].lower():
                tr["tail"] = e["text"]
    return triples
