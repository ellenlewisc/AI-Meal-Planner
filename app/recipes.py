from pydantic import BaseModel


class Recipe(BaseModel):
    id: str
    title: str
    servings: int
    minutes: int
    tags: list[str] = []
    ingredients: list[str]
    steps: list[str]


def to_document(recipe: Recipe) -> str:
    ingredients = "\n".join(f"- {item}" for item in recipe.ingredients)
    steps = "\n".join(f"{n}. {step}" for n, step in enumerate(recipe.steps, start=1))
    return (
        f"{recipe.title}\n"
        f"Serves {recipe.servings}, ready in {recipe.minutes} minutes. Tags: {', '.join(recipe.tags)}\n\n"
        f"Ingredients:\n{ingredients}\n\n"
        f"Steps:\n{steps}"
    )


def to_metadata(recipe: Recipe) -> dict[str, str | int]:
    # Chroma metadata values must be scalars, so the tag list is stored as one string.
    return {
        "title": recipe.title,
        "servings": recipe.servings,
        "minutes": recipe.minutes,
        "tags": ", ".join(recipe.tags),
    }
