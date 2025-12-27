# app/core/langchain_ingest.py
"""
Ingestion chain using LangChain-like structure.
Steps:
 - parse TEI -> produce txt files
 - splitter -> produce chunks jsonl (data/chunks/chunks.jsonl)
 - extract triples per chunk, add to graph
 - embed chunks and add to Chroma
"""

import jsonlines
from app.core.grobid_parser import run as run_grobid_parser
from app.core.sci_splitter import run as run_splitter
from app.core.re_extractor import extract_triples
from app.core.triple_canonicalizer import canonicalize
from app.core.graph_store import add_triple, persist as persist_graph
from app.core.embeddings import embed_texts
from app.core.vectorstore import init_collections, add_chunk, persist as persist_chroma
from app.core.sci_splitter import CHUNKS_FILE

def run_full_ingest():
    run_grobid_parser()
    run_splitter()
    init_collections()
    count = 0
    batch_texts = []
    batch_ids = []
    batch_meta = []
    with jsonlines.open(CHUNKS_FILE) as reader:
        for obj in reader:
            doc_id = obj["doc_id"]
            idx = obj["chunk_index"]
            text = obj["page_content"]
            # triples
            triples = extract_triples(text)
            for t in triples:
                c = add_triple(t, doc_id, idx)
            # collect for embeddings
            batch_texts.append(text)
            batch_ids.append(f"{doc_id}__{idx}")
            batch_meta.append({"doc_id": doc_id, "chunk_index": idx})
            count += 1
            if len(batch_texts) >= 32:
                embs = embed_texts(batch_texts)
                for i, eid in enumerate(batch_ids):
                    add_chunk(eid, batch_texts[i], embs[i].tolist(), batch_meta[i])
                batch_texts = []
                batch_ids = []
                batch_meta = []
        # flush
        if batch_texts:
            embs = embed_texts(batch_texts)
            for i, eid in enumerate(batch_ids):
                add_chunk(eid, batch_texts[i], embs[i].tolist(), batch_meta[i])
    persist_chroma()
    persist_graph()
    print("Indexed", count, "chunks.")
