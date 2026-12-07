from fastapi.testclient import TestClient

from app import rag
from app.main import app
from app.rag import Hit, build_prompt

client = TestClient(app)
HIT = Hit(id="chickpea-curry", title="Weeknight Chickpea Curry", document="...", score=0.82)


def test_prompt_labels_each_recipe_with_its_id():
    prompt = build_prompt("what's quick?", [HIT])
    assert "[chickpea-curry]" in prompt
    assert prompt.endswith("Question: what's quick?")


def test_search_returns_sources(monkeypatch):
    monkeypatch.setattr(rag, "retrieve", lambda q, k: [HIT])
    response = client.get("/recipes/search", params={"q": "chickpeas"})
    assert response.status_code == 200
    assert response.json() == [{"id": "chickpea-curry", "title": "Weeknight Chickpea Curry", "score": 0.82}]


def test_ask_returns_answer_and_sources(monkeypatch):
    monkeypatch.setattr(rag, "answer", lambda q, k: ("Try the curry [chickpea-curry].", [HIT]))
    response = client.post("/ask", json={"question": "something vegan?"})
    assert response.status_code == 200
    body = response.json()
    assert body["answer"].startswith("Try the curry")
    assert body["sources"][0]["id"] == "chickpea-curry"


def test_ask_rejects_out_of_range_k():
    response = client.post("/ask", json={"question": "anything", "k": 50})
    assert response.status_code == 422
