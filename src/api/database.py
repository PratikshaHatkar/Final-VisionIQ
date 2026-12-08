import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from src.config import DATABASE_URL

# SQLite configuration for multithreaded FastAPI execution
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """
    FastAPI dependency yielding a clean database session per request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """
    Initializes all database tables and ensures schema migrations are applied.
    """
    import src.api.models  # Ensure models are registered with Base
    Base.metadata.create_all(bind=engine)

    # Automatic schema migration for existing SQLite databases
    if DATABASE_URL.startswith("sqlite"):
        try:
            with engine.connect() as conn:
                from sqlalchemy import text
                # Check videos columns
                video_cols = [row[1] for row in conn.execute(text("PRAGMA table_info(videos)")).fetchall()]
                if video_cols:
                    if "storage_provider" not in video_cols:
                        conn.execute(text("ALTER TABLE videos ADD COLUMN storage_provider VARCHAR(50) DEFAULT 'local'"))
                    if "r2_key" not in video_cols:
                        conn.execute(text("ALTER TABLE videos ADD COLUMN r2_key VARCHAR(500)"))
                    if "thumbnail_url" not in video_cols:
                        conn.execute(text("ALTER TABLE videos ADD COLUMN thumbnail_url VARCHAR(500)"))
                    if "thumbnail_public_id" not in video_cols:
                        conn.execute(text("ALTER TABLE videos ADD COLUMN thumbnail_public_id VARCHAR(255)"))

                # Check events columns
                event_cols = [row[1] for row in conn.execute(text("PRAGMA table_info(events)")).fetchall()]
                if event_cols:
                    if "storage_provider" not in event_cols:
                        conn.execute(text("ALTER TABLE events ADD COLUMN storage_provider VARCHAR(50) DEFAULT 'local'"))
                    if "cloudinary_public_id" not in event_cols:
                        conn.execute(text("ALTER TABLE events ADD COLUMN cloudinary_public_id VARCHAR(255)"))
                    if "cloudinary_url" not in event_cols:
                        conn.execute(text("ALTER TABLE events ADD COLUMN cloudinary_url VARCHAR(500)"))
                    if "clip_r2_key" not in event_cols:
                        conn.execute(text("ALTER TABLE events ADD COLUMN clip_r2_key VARCHAR(500)"))
                conn.commit()
        except Exception as e:
            print(f"[Database Warning] Auto-migration check: {e}")
