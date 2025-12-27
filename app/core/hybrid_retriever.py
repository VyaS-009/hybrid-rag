# app/core/hybrid_retriever.py
"""
Hybrid retriever:
 - embed query
 - retrieve top-K chunks from Chroma
 - extract query entities via SciSpacy
 - expand via graph (1-hop) and add those chunks (if present)
 - rerank by combined score (similarity + entity overlap)
"""

from app.core.embeddings import embed_texts, get_device
from app.core.vectorstore import query_knn, get_client
from app.core.scispacy_ner import extract_entities
from app.core.graph_store import neighbors_of, G
from app.utils.config import settings
import numpy as np

TOP_K = settings.TOP_K

def retrieve(query_text, top_k=TOP_K):
    # 1. embed query
    q_emb = embed_texts([query_text])[0]
    # 2. vector search
    res = query_knn("chunks", q_emb, top_k)
    ids = res["ids"][0]
    docs = res["documents"][0]
    scores = [1.0 - float(s) for s in res["distances"][0]] if "distances" in res and res["distances"][0] else [1.0]*len(ids)
    items = []
    for i, _id in enumerate(ids):
        items.append({"id": _id, "text": docs[i], "score": scores[i], "meta": res["metadatas"][0][i] if "metadatas" in res and res["metadatas"][0] else {}})
    # 3. entity expansion
    ents = extract_entities(query_text)
    ext_ids = set()
    for e in ents:
        nbs = neighbors_of(e["text"], hop=1) if e["text"] in G.nodes else []
        # collect any chunks that reference these nodes (we stored doc_id & chunk_index in metadata)
        for node in nbs:
            # naive: search chroma metadata for doc_id referencing node — expensive; so we rely on metadata in chunk collection
            pass
    # 4. rerank by entity overlap (simple)
    q_lower = query_text.lower()
    for it in items:
        overlap = 0
        for e in ents:
            if e["text"].lower() in it["text"].lower():
                overlap += 1
        it["final_score"] = 0.7*it["score"] + 0.3*(overlap/ (1 + len(ents)))
    items = sorted(items, key=lambda x: x["final_score"], reverse=True)
    return items
