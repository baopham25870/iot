from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.engine import Engine

from settings import get_settings

# ==================================================
# SETTINGS
# ==================================================

settings = get_settings()

# ==================================================
# SQLALCHEMY BASE
# ==================================================

class Base(DeclarativeBase):
    """
    Base class for all ORM models
    """
    pass


# ==================================================
# ENGINE
# ==================================================

engine: Engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DB_ECHO,
    pool_pre_ping=True,   # auto reconnect if DB drops
    pool_size=10,
    max_overflow=20,
)


# ==================================================
# SESSION
# ==================================================

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


# ==================================================
# DEPENDENCY
# ==================================================

def get_db():
    """
    FastAPI dependency
    Yields a SQLAlchemy session and ensures it is closed
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()