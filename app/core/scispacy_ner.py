# app/core/scispacy_ner.py
import spacy
from typing import List, Dict

# recommended install:
# pip install scispacy
# pip install https://s3-us-west-2.amazonaws.com/ai2-s2-scispacy/releases/v0.5.1/en_core_sci_sm-0.5.1.tar.gz

MODEL = "en_core_sci_sm"
_nlp = None

def ensure_model():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load(MODEL)

def extract_entities(text: str):
    ensure_model()
    doc = _nlp(text)
    ents = []
    for ent in doc.ents:
        ents.append({"text": ent.text, "label": ent.label_, "start": ent.start_char, "end": ent.end_char})
    return ents
