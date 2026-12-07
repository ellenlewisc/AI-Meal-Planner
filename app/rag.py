from dataclasses import dataclass

import ollama

from app.config import settings
from app.store import get_collection

# nomic-embed-text is trained with these task prefixes; using them noticeably improves retrieval.
DOCUMENT_PREFIX = "search_document: "
QUERY_PREFIX = "search_query: "

SYSTEM_PROMPT = """You are a helpful meal-planning assistant.
Answer ONLY from the recipes provided in the context. If none of them fit, say so plainly.
When you mention a recipe, cite it by its id in square brackets, e.g. [chickpea-curry].
Keep answers short and practical."""

llm = ollama.Client(host=settings.ollama_host)


@dataclass
class Hit:
    id: str
    title: str
    document: str
    score: float


def embed(texts: list[str]) -> list[list[float]]:
    return llm.embed(model=settings.embed_model, input=texts).embeddings


def retrieve(question: str, k: int) -> list[Hit]:
    result = get_collection().query(
        query_embeddings=embed([QUERY_PREFIX + question]),
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    # Chroma returns one result list per query embedding; we sent one query, so take index 0.
    return [
        Hit(id=id_, title=meta["title"], document=doc, score=round(1 - distance, 3))
        for id_, doc, meta, distance in zip(
            result["ids"][0], result["documents"][0], result["metadatas"][0], result["distances"][0]
        )
    ]


def build_prompt(question: str, hits: list[Hit]) -> str:
    context = "\n\n---\n\n".join(f"[{hit.id}]\n{hit.document}" for hit in hits)
    return f"Context recipes:\n\n{context}\n\nQuestion: {question}"


def answer(question: str, k: int) -> tuple[str, list[Hit]]:
    hits = retrieve(question, k)
    if not hits:
        return "I don't have any recipes loaded yet. Run the ingest script first.", []

    response = llm.chat(
        model=settings.chat_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(question, hits)},
        ],
        options={"temperature": 0.2},
    )
    return response.message.content, hits
