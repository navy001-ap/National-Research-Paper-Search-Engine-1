import os
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./research.db")
ELASTICSEARCH_URL = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
INDEX_NAME = "research-papers"
VECTOR_SIZE = 768
