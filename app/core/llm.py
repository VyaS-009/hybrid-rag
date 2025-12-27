# app/core/llm.py
import os
from app.utils.config import settings
import google.generativeai as genai

API_KEY = os.getenv("GEMINI_API_KEY") or settings.GEMINI_API_KEY
USE_GEMINI = bool(API_KEY)
MODEL = settings.GEMINI_MODEL

if USE_GEMINI:
    genai.configure(api_key=API_KEY)

SYSTEM_PROMPT = "You are a concise scientific assistant. Use evidence chunks and mention citations as [doc#chunk]."

def synthesize_answer(question: str, retrieved_chunks: list, triples: list):
    if USE_GEMINI:
        prompt_parts = [SYSTEM_PROMPT, f"Question: {question}", "Evidence:"]
        for r in retrieved_chunks[:8]:
            meta = r.get("meta",{})
            doc = meta.get("doc_id","unknown")
            chunk_idx = meta.get("chunk_index",0)
            prompt_parts.append(f"[{doc}#{chunk_idx}] {r['text'][:600]}")
        if triples:
            prompt_parts.append("Triples:")
            for t in triples[:20]:
                prompt_parts.append(f"- {t['head']} --{t['relation']}--> {t['tail']}")
        prompt_parts.append("\nAnswer succinctly and include inline citations.")
        prompt = "\n\n".join(prompt_parts)
        model = genai.GenerativeModel(MODEL)
        resp = model.generate_content([prompt])
        return resp.text
    else:
        # local fallback simple assembly
        out = "Fallback answer: I could not call Gemini. Top evidence:\n\n"
        for r in retrieved_chunks[:3]:
            meta = r.get("meta",{})
            doc = meta.get("doc_id","unknown")
            idx = meta.get("chunk_index", 0)
            out += f"[{doc}#{idx}] {r['text'][:600]}\n\n"
        out += "\nInstall GEMINI_API_KEY to enable high-quality synthesis."
        return out
