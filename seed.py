from .db import Base, engine, SessionLocal
from . import models
from .search import ensure_index, index_paper
from .seed_data import DEMO_PAPERS

Base.metadata.create_all(bind=engine)
ensure_index()
with SessionLocal() as db:
    if not db.query(models.SourceRepository).first():
        db.add(models.SourceRepository(name="Demo Repository", base_url="https://example.org/oai", status="demo"))
        db.commit()
for paper in DEMO_PAPERS:
    index_paper(paper)
print(f"Indexed {len(DEMO_PAPERS)} demo papers.")
