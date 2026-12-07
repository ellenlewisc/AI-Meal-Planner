# AI Meal Planner

Ask it what to cook and it answers from a recipe collection, telling you which recipes it used.

> **"What's a high-protein dinner?"**
> Try the Teriyaki Tempeh Rice Bowl [teriyaki-tempeh-bowl]. The tempeh and edamame make it filling...

I'm building this to learn more about AI eng, so the core is written in plain Python rather than with a framework.

## How it works

1. Each recipe is turned into an **embedding**, a list of numbers that captures what it's about, and saved in a vector database.
2. When you ask a question, your question gets turned into an embedding too.
3. The database finds the recipes closest in meaning to your question.
4. Those recipes go to a local AI model along with your question, and it writes an answer using only them.

This pattern is **RAG** (retrieval-augmented generation).

## Built with

- **Python** and **FastAPI** for the API
- **Ollama** to run the AI models locally (Llama 3.2 for answers, nomic-embed-text for embeddings)
- **Chroma** as the vector database
- **Docker Compose** to run it all with one command

## Run it

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running.

```bash
docker compose up -d
```

The first time, this downloads the AI models (about 2.5 GB). Watch the download with the command below, and press Ctrl+C once both models say `success`:

```bash
docker compose logs -f ollama-pull
```

Load the recipes:

```bash
docker compose run --rm api python -m scripts.ingest
```

Then open **http://localhost:8000/docs**, pick `POST /ask`, click **Try it out** and ask a question.

On a regular laptop, answers can take 20 seconds or so because the model runs on the CPU.

## What you can call

| Endpoint | What it does |
|---|---|
| `POST /ask` | Ask a question and get an answer, plus the recipes it used |
| `GET /recipes/search?q=...` | Show which recipes match, without asking the AI |
| `GET /health` | Check everything is running |

## The recipes

There are 10 sample vegan recipes in `data/recipes/sample_recipes.json`. To use your own, put a JSON file in the same format somewhere under `data/` and run:

```bash
docker compose run --rm api python -m scripts.ingest --file data/your_recipes.json
```

## Working on the code

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (on Mac/Linux: source .venv/bin/activate)
pip install -r requirements-dev.txt
pytest
```

The tests don't need Docker running.

## What's next

- [ ] A weekly meal plan with a shopping list
- [ ] Filtering by tags and cooking time ("vegan dinners under 30 minutes")
- [ ] Combining it with my bank data to plan meals on a budget
- [ ] A simple web UI
- [ ] A set of test questions to measure how good the answers are
