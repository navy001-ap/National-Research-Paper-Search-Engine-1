from elasticsearch import Elasticsearch
from .config import ELASTICSEARCH_URL, INDEX_NAME, VECTOR_SIZE

es = Elasticsearch(ELASTICSEARCH_URL)

def embed_text(text: str) -> list[float]:
    # Demo-only deterministic vector. Replace with a pinned SPECTER/SciBERT model.
    # This is not a meaningful semantic embedding and must not be used for evaluation.
    values = [0.0] * VECTOR_SIZE
    for i, byte in enumerate(text.lower().encode("utf-8")):
        values[(byte * 31 + i * 17) % VECTOR_SIZE] += 1.0
    norm = sum(x*x for x in values) ** 0.5 or 1.0
    return [x / norm for x in values]

def ensure_index():
    if not es.indices.exists(index=INDEX_NAME):
        es.indices.create(index=INDEX_NAME, mappings={
            "properties": {
                "title": {"type": "text"},
                "abstract": {"type": "text"},
                "authors": {"type": "keyword"},
                "subject": {"type": "keyword"},
                "institution": {"type": "keyword"},
                "document_type": {"type": "keyword"},
                "year": {"type": "integer"},
                "source": {"type": "keyword"},
                "embedding": {"type": "dense_vector", "dims": VECTOR_SIZE, "index": True, "similarity": "cosine"}
            }
        })

def index_paper(paper: dict):
    doc = {**paper, "embedding": embed_text(paper.get("title", "") + " " + paper.get("abstract", ""))}
    es.index(index=INDEX_NAME, id=paper["id"], document=doc, refresh=True)

def hybrid_search(query: str, filters: dict | None = None, limit: int = 20):
    ensure_index()
    filters = filters or {}
    must_filters = []
    for field in ("subject", "institution", "document_type", "year"):
        if filters.get(field) not in (None, ""):
            must_filters.append({"term": {field: filters[field]}})
    keyword = es.search(index=INDEX_NAME, size=limit, query={
        "bool": {"must": [{"multi_match": {"query": query, "fields": ["title^3", "abstract", "authors"]}}],
                 "filter": must_filters}
    })
    vector = es.search(index=INDEX_NAME, size=limit, knn={
        "field": "embedding", "query_vector": embed_text(query), "k": limit, "num_candidates": max(100, limit * 5),
        "filter": {"bool": {"filter": must_filters}}
    })
    # Reciprocal Rank Fusion: score(d) = sum(1 / (60 + rank)).
    scores, docs = {}, {}
    for response in (keyword, vector):
        for rank, hit in enumerate(response["hits"]["hits"], start=1):
            pid = hit["_id"]
            scores[pid] = scores.get(pid, 0.0) + 1.0 / (60 + rank)
            docs[pid] = hit["_source"]
    ordered = sorted(scores, key=scores.get, reverse=True)[:limit]
    return [{"id": pid, **docs[pid], "rrf_score": round(scores[pid], 6)} for pid in ordered]
