import json
from pathlib import Path

from app.recipes import Recipe, to_document, to_metadata

SAMPLE_FILE = Path(__file__).parent.parent / "data" / "recipes" / "sample_recipes.json"


def make_recipe() -> Recipe:
    return Recipe(
        id="toast",
        title="Toast",
        servings=1,
        minutes=3,
        tags=["breakfast", "quick"],
        ingredients=["1 slice bread", "butter"],
        steps=["Toast the bread.", "Spread butter."],
    )


def test_document_contains_everything_retrieval_needs():
    doc = to_document(make_recipe())
    assert doc.startswith("Toast")
    assert "- 1 slice bread" in doc
    assert "2. Spread butter." in doc
    assert "breakfast, quick" in doc


def test_metadata_values_are_scalars():
    meta = to_metadata(make_recipe())
    assert all(isinstance(value, (str, int, float, bool)) for value in meta.values())


def test_sample_data_parses_and_ids_are_unique():
    recipes = [Recipe(**item) for item in json.loads(SAMPLE_FILE.read_text(encoding="utf-8"))]
    assert len(recipes) >= 10
    assert len({r.id for r in recipes}) == len(recipes)
