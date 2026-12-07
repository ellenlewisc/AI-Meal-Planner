from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

from app import rag
from app.config import settings
from app.store import get_client

app = FastAPI(title="AI Meal Planner", version="0.1.0")


class Source(BaseModel):
    id: str
    title: str
    score: float


class AskRequest(BaseModel):
    question: str = Field(min_length=3, examples=["What can I make with chickpeas in under 30 minutes?"])
    k: int = Field(default=settings.top_k, ge=1, le=10)


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]


def _to_source(hit: rag.Hit) -> Source:
    return Source(id=hit.id, title=hit.title, score=hit.score)


@app.get("/health")
def health() -> dict[str, str]:
    status = {}
    try:
        get_client().heartbeat()
        status["chroma"] = "ok"
    except Exception as exc:
        status["chroma"] = f"error: {exc}"
    try:
        rag.llm.list()
        status["ollama"] = "ok"
    except Exception as exc:
        status["ollama"] = f"error: {exc}"
    return status


# Plain `def` (not `async def`): the ollama/chroma clients block, so FastAPI runs these in a thread pool.
@app.get("/recipes/search", response_model=list[Source])
def search(q: str = Query(min_length=2), k: int = Query(default=settings.top_k, ge=1, le=10)) -> list[Source]:
    return [_to_source(hit) for hit in rag.retrieve(q, k)]


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    text, hits = rag.answer(request.question, request.k)
    return AskResponse(answer=text, sources=[_to_source(hit) for hit in hits])
