"""
PostgreSQL database connection using SQLAlchemy 2.0 async.

HOW THIS WORKS:
- We create an async engine (connection pool to PostgreSQL)
- We create a session factory that produces database sessions
- Each API request gets its own session via the `get_db` dependency
- Sessions are automatically closed when the request ends
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings

# Create the async engine — this is the connection pool
# echo=True prints all SQL queries to console (useful for debugging, disable in production)
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    pool_size=20,         # Max connections in the pool
    max_overflow=10,      # Extra connections allowed beyond pool_size
    pool_pre_ping=True,   # Test connections before using them
)

# Session factory — creates new database sessions
# expire_on_commit=False means we can still access object attributes after committing
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


# Base class for all our database models
# Every model (User, Endpoint, Capture) inherits from this
class Base(DeclarativeBase):
    pass


# Dependency — used in FastAPI route functions
# Usage: async def my_route(db: AsyncSession = Depends(get_db)):
async def get_db():
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
