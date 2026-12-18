"""Configuration centralisée, lue depuis les variables d'environnement (.env)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Base de données
    database_url: str = "postgresql+psycopg://fjordai:fjordai@localhost:5432/fjordai"

    # Embeddings (modèle local multilingue, gratuit, excellent en français)
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    embedding_dim: int = 384

    # Découpage des documents
    chunk_size: int = 900        # caractères par morceau
    chunk_overlap: int = 150     # chevauchement entre morceaux
    top_k: int = 5               # nombre de passages envoyés à l'IA

    # Fournisseur d'IA : "anthropic" ou "openai" (compatible Ollama, LM Studio, etc.)
    llm_provider: str = "anthropic"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-haiku-5-5"
    openai_api_key: str = "ollama"
    openai_base_url: str = "http://localhost:11434/v1"
    openai_model: str = "llama3.1"

    # Sécurité / limites
    max_upload_mb: int = 20
    cors_origins: str = "http://localhost:5173,http://localhost:8080"


@lru_cache
def get_settings() -> Settings:
    return Settings()
