# app/memory/memory_store.py
from pathlib import Path
import json
from app.utils.config import settings

MEM_DIR = Path("data") / "memory"
MEM_DIR.mkdir(parents=True, exist_ok=True)

def mem_path(session_id: str):
    return MEM_DIR / f"{session_id}.json"

def add_turn(session_id: str, q: str, a: str):
    p = mem_path(session_id)
    data = []
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except:
            data = []
    data.append({"q": q, "a": a})
    data = data[-settings.MEMORY_MAX_TURNS:]
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def read_memory(session_id: str):
    p = mem_path(session_id)
    if not p.exists():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except:
        return []
