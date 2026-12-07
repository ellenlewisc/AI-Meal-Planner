"""Load recipes from a JSON file, embed them with Ollama and upsert them into Chroma."""

import argparse
import json
from itertools import batched
from pathlib import Path

from app.rag import DOCUMENT_PREFIX, embed
from app.recipes import Recipe, to_document, to_metadata
from app.store import get_collection


def load_recipes(path: Path) -> list[Recipe]:
    return [Recipe(**item) for item in json.loads(path.read_text(encoding="utf-8"))]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=Path("data/recipes/sample_recipes.json"))
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()

    recipes = load_recipes(args.file)
    collection = get_collection()

    for batch in batched(recipes, args.batch_size):
        documents = [to_document(recipe) for recipe in batch]
        collection.upsert(
            ids=[recipe.id for recipe in batch],
            documents=documents,
            embeddings=embed([DOCUMENT_PREFIX + doc for doc in documents]),
            metadatas=[to_metadata(recipe) for recipe in batch],
        )
        print(f"Upserted {len(batch)} recipes")

    print(f"Done. Collection '{collection.name}' now holds {collection.count()} recipes.")


if __name__ == "__main__":
    main()
