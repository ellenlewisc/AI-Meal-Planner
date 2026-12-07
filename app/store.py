import chromadb
from chromadb.api.models.Collection import Collection

from app.config import settings


def get_client() -> chromadb.HttpClient:
    return chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)


def get_collection() -> Collection:
    # We always pass our own Ollama embeddings, so Chroma's built-in embedder is disabled.
    return get_client().get_or_create_collection(
        name=settings.collection_name,
        embedding_function=None,
        configuration={"hnsw": {"space": "cosine"}},
    )
