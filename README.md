# Festiva Planner AI

AI-powered event planning assistant with a FastAPI backend, budget optimization, RAG knowledge retrieval, and multi-agent orchestration.

## What It Does

- Generates event timelines, task checklists, and next steps.
- Predicts budget allocation with the trained regression model in `models/budget_model.pkl`.
- Adjusts budget allocation based on preferences such as food, decor, photography, or premium venue.
- Retrieves event planning knowledge from `rag/knowledge`.
- Recommends vendors from `data/vendors_dataset.csv`.
- Supports structured JSON input and natural text input such as `Wedding in Bangalore, budget 10L`.

## Agents

- `PlannerAgent`: builds the timeline, checklist, vendor categories, and next steps.
- `ResearchAgent`: retrieves event knowledge through RAG.
- `BudgetAgent`: predicts and preference-adjusts budget allocation.
- `VendorRecommender`: ranks vendors by city match, budget fit, rating, and preferences.

## Run Locally

```bash
pip install -r requirements.txt
python -m uvicorn main:app --reload
```

API docs:

```text
http://127.0.0.1:8000/docs
```

Web app:

```text
http://127.0.0.1:8000/app
```

## Example Request

```bash
curl -X POST http://127.0.0.1:8000/plan/from-text ^
  -H "Content-Type: application/json" ^
  -d "{\"description\":\"Wedding in Bangalore, budget 10L with premium food, floral decor, and cinematic photography\"}"
```

## Main Endpoints

- `POST /plan`: structured event planning request.
- `POST /plan/from-text`: natural-language event planning request.
- `POST /budget`: budget allocation only.
- `POST /vendors`: vendor recommendations only.
- `POST /knowledge`: RAG answer from the event knowledge base.

## Optional RAG Index

The app works without FAISS by using lexical retrieval over the text files in `rag/knowledge`. To build the vector index:

```bash
python rag/ingest.py
```

## Tests

```bash
python -m unittest discover -s tests
```

## Docker

```bash
docker compose up --build
```
