from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

def get_engine():
    engine_kwargs = {}
    
    # SQLite requires check_same_thread=False for FastAPI concurrency
    if settings.DB_ENGINE.lower() == "sqlite":
        engine_kwargs["connect_args"] = {"check_same_thread": False}
    else:
        # PostgreSQL pool settings
        engine_kwargs["pool_size"] = settings.DB_POOL_SIZE
        engine_kwargs["pool_pre_ping"] = settings.DB_POOL_PRE_PING
        engine_kwargs["pool_recycle"] = settings.DB_POOL_RECYCLE

    engine_kwargs["echo"] = settings.DB_ECHO

    # Convert aiosqlite or postgresql urls seamlessly if sync engine is requested
    # We are using a sync engine for now based on the legacy codebase, but can upgrade to async if needed
    url = settings.DATABASE_URL
    
    return create_engine(url, **engine_kwargs)

engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
