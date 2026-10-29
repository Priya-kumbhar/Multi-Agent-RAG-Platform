import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker  # fixed: was sesssionmaker (3 s's)

load_dotenv()

# --- Config from .env ---
POSTGRES_USER = os.getenv("POSTGRES_USER", "rag_user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")   # fixed: was OSTGRES_PORT (missing P)
POSTGRES_DB = os.getenv("POSTGRES_DB", "rag_platform")

# --- Build connection URL ---
# fixed: DB_URL was used before being defined
DB_URL = (
    f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
    f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)

engine = create_engine(DB_URL)
SessionLocal = sessionmaker(bind=engine)


def get_db():
    """FastAPI dependency that yields one database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def test_connection() -> None:
    """Verify that the database is reachable. Call this manually to debug."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("Database connected ✅")
    except Exception as e:
        print(f"Database connection failed: {e}")
        print("👉 Make sure PostgreSQL is running (Docker not installed yet — skip for now)")
