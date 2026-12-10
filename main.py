from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from .config import CORS_ORIGINS
from .db import engine, Base, SessionLocal
from . import models
from .search import es, ensure_index, hybrid_search, index_paper
from .seed_data import DEMO_PAPERS

app = FastAPI(title="National Research Paper Search Engine", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    try:
        ensure_index()
    except Exception:
        # Search requests will report an Elasticsearch connection error if it remains unavailable.
        pass

@app.get("/api/health")
def health():
    try:
        es_ok = es.ping()
    except Exception:
        es_ok = False
    return {"status": "ok", "elasticsearch": bool(es_ok)}

@app.get("/api/search")
def search(q: str = Query(min_length=1), subject: str | None = None, year: int | None = None,
           institution: str | None = None, document_type: str | None = None, limit: int = 20):
    filters = {"subject": subject, "year": year, "institution": institution, "document_type": document_type}
    try:
        results = hybrid_search(q, filters, min(max(limit, 1), 100))
        with SessionLocal() as db:
            db.execute(text("INSERT INTO search_log (query, result_count) VALUES (:q, :n)"),
                       {"q": q, "n": len(results)})
            db.commit()
        return {"query": q, "count": len(results), "results": results}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Search service unavailable: {exc}")

@app.get("/api/papers/{paper_id}")
def paper_detail(paper_id: str):
    try:
        hit = es.get(index="research-papers", id=paper_id)
        return {"id": hit["_id"], **hit["_source"]}
    except Exception:
        raise HTTPException(status_code=404, detail="Paper not found")

@app.get("/api/papers/{paper_id}/similar")
def similar(paper_id: str, limit: int = 5):
    try:
        hit = es.get(index="research-papers", id=paper_id)
        source = hit["_source"]
        found = hybrid_search(source.get("title", ""), {}, min(max(limit + 1, 2), 20))
        return {"results": [p for p in found if p["id"] != paper_id][:limit]}
    except Exception:
        raise HTTPException(status_code=404, detail="Paper not found")

@app.get("/api/filters")
def filters():
    try:
        aggs = es.search(index="research-papers", size=0, aggs={
            "subjects": {"terms": {"field": "subject"}},
            "years": {"terms": {"field": "year"}},
            "institutions": {"terms": {"field": "institution"}},
            "types": {"terms": {"field": "document_type"}}
        })["aggregations"]
        return {k: [b["key"] for b in v["buckets"]] for k, v in aggs.items()}
    except Exception:
        return {"subjects": [], "years": [], "institutions": [], "types": []}

@app.post("/api/admin/ingest/{source_id}")
def ingest(source_id: int):
    # Demo ingestion endpoint. Connect a real OAI-PMH source adapter before production use.
    with SessionLocal() as db:
        source = db.get(models.SourceRepository, source_id)
        if not source:
            raise HTTPException(status_code=404, detail="Source not found")
        run = models.IngestionRun(source_id=source_id, status="completed", records_processed=0)
        db.add(run)
        db.commit()
        return {"run_id": run.id, "status": "completed", "records_processed": 0,
                "message": "No live harvester is configured yet."}

@app.get("/api/admin/sources")
def sources():
    with SessionLocal() as db:
        return [{"id": s.id, "name": s.name, "base_url": s.base_url, "status": s.status}
                for s in db.query(models.SourceRepository).all()]

@app.get("/api/admin/analytics")
def analytics():
    with SessionLocal() as db:
        rows = db.execute(text("SELECT query, COUNT(*) AS searches FROM search_log GROUP BY query ORDER BY searches DESC LIMIT 10")).mappings().all()
        return {"top_queries": [dict(r) for r in rows]}
