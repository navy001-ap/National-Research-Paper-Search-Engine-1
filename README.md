# National Research Paper Search Engine

A prototype for discovering Indian research papers by meaning and keywords across public repository metadata.

## Features
- Hybrid search: Elasticsearch BM25 + dense-vector kNN, merged with Reciprocal Rank Fusion (RRF, k=60).
- Metadata filters: subject, year, institution and document type.
- Paper details and similar-paper endpoint.
- PostgreSQL metadata tables and ingestion-run tracking.
- FastAPI REST API and React/Vite interface.
- Docker Compose development environment.

> Prototype scope: this starter repository includes a working API/UI skeleton and a small demo dataset. Repository harvesting, model quality, coverage and performance must be validated before making production claims. It indexes metadata/abstracts only, not full text.

## Requirements
- Docker Desktop with Compose
- (Optional for local frontend development) Node.js 20+

## Run
```bash
docker compose up --build
```
- Frontend: http://localhost:5173
- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/api/health

On first startup, Elasticsearch and PostgreSQL start with the API. Load demo records:
```bash
docker compose exec api python -m app.seed
```

## Search API
`GET /api/search?q=machine+learning+in+agriculture&subject=Computer+Science&year=2024`

Other endpoints:
- `GET /api/papers/{id}`
- `GET /api/papers/{id}/similar`
- `GET /api/filters`
- `POST /api/admin/ingest/{source_id}`
- `GET /api/admin/sources`
- `GET /api/admin/analytics`
- `GET /api/health`

Admin endpoints are prototype-only and should be protected with authentication/authorization before deployment.

## Architecture
```text
React + Vite -> FastAPI -> Elasticsearch (BM25 + vector)
                         -> PostgreSQL (metadata, sources, runs, logs)
Public OAI-PMH repositories -> ingestion pipeline -> clean/dedupe/embed/index
```

## Embeddings
The API uses a deterministic demo vectorizer by default so the prototype runs without downloading a large model. Replace `app/search.py:embed_text()` with a pinned 768-dimensional SPECTER/SciBERT-compatible model before evaluating semantic relevance. Do not compare demo vectors as scientific results.

## Tests
```bash
docker compose exec api pytest
```

## Suggested next steps
1. Add verified repository endpoints and OAI-PMH harvesting with Sickle.
2. Replace demo embeddings with a selected research-paper embedding model.
3. Add admin authentication, rate limits, validation and audit logging.
4. Build a labelled relevance set and report Precision@10 against keyword-only search.
5. Measure latency on a documented corpus; the `<2 s` value is a target, not a measured result.
