# app/core/agent_orchestrator.py
"""
LangGraph-like agent orchestrator.
Implements:
 - retrieve (hybrid): embed query -> top-k chunks from chroma -> entity expansion via graph -> rerank
 - synthesize: call Gemini with assembled evidence
 - memory handling
"""

from app.core.embeddings import embed_texts
from app.core.vectorstore import query_chunks_by_embedding
from app.core.scispacy_ner import extract_entities
from app.core.graph_store import neighbors
from app.core.llm import synthesize_answer
from app.memory.memory_store import add_turn, read_memory
from app.utils.config import settings
import numpy as np

TOP_K = settings.TOP_K

def hybrid_retrieve(query: str, top_k=TOP_K):
    q_emb = embed_texts([query])[0]
    res = query_chunks_by_embedding(q_emb, top_k=top_k)
    ids = res["ids"][0]
    docs = res["documents"][0]
    metadatas = res["metadatas"][0] if "metadatas" in res else [{}]*len(ids)
    distances = res["distances"][0] if "distances" in res else [0]*len(ids)
    items = []
    for i,_id in enumerate(ids):
        sim = 1.0 - float(distances[i]) if distances else 1.0
        items.append({"id": _id, "text": docs[i], "meta": metadatas[i], "score": sim})
    # entity expansion
    ents = extract_entities(query)
    expanded = []
    for e in ents:
        nbs = neighbors(e["text"], hop=1)
        expanded.extend(nbs)
    # rerank by overlap with entities (simple)
    for it in items:
        overlap = 0
        for e in ents:
            if e["text"].lower() in it["text"].lower():
                overlap += 1
        it["final_score"] = 0.7*it["score"] + 0.3*(overlap/(1+len(ents)))
    items = sorted(items, key=lambda x: x["final_score"], reverse=True)
    return items, ents

def run_query(session_id: str, question: str):
    # 1. memory context
    mem = read_memory(session_id)
    # 2. retrieve evidence
    retrieved, query_entities = hybrid_retrieve(question)
    # 3. synthesize with Gemini (fallback local)
    answer = synthesize_answer(question, retrieved, triples=[])  # triples could be loaded too
    # 4. update memory
    add_turn(session_id, question, answer)
    return {"answer": answer, "evidence": retrieved[:settings.TOP_K], "memory": read_memory(session_id)}
