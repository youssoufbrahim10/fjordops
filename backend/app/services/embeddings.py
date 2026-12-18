"""Transformation du texte en vecteurs (embeddings) avec un modèle local.

Le modèle multilingue tourne sur le CPU, sans clé API ni coût :
les documents de l'entreprise ne quittent jamais le serveur pour cette étape.
"""
from functools import lru_cache

from ..config import get_settings


@lru_cache
def _model():
    from fastembed import TextEmbedding

    return TextEmbedding(model_name=get_settings().embedding_model)


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    return [vec.tolist() for vec in _model().embed(texts, batch_size=32)]


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
