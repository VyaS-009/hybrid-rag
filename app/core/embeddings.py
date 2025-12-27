# app/core/embeddings.py
from sentence_transformers import SentenceTransformer
import torch
from app.utils.config import settings

_model = None

def get_device():
    return "cuda" if torch.cuda.is_available() else "cpu"

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(settings.EMBEDDING_MODEL, device=get_device())
    return _model

def embed_texts(texts, batch_size=32):
    model = get_model()
    embs = model.encode(texts, batch_size=batch_size, show_progress_bar=False, convert_to_numpy=True)
    return embs
