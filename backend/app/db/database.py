"""
RegSentry — Database engine & session
Async SQLAlchemy setup for PostgreSQL (with Neon SSL support).
"""
import ssl as ssl_module

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


def _build_engine():
    """Build the async engine, handling Neon SSL requirements."""
    url = settings.DATABASE_URL

    # asyncpg does NOT support sslmode as a query param — strip it and pass SSL via connect_args
    connect_args = {}
    if "neon.tech" in url or "sslmode=require" in url:
        # Remove sslmode from URL since asyncpg doesn't understand it
        url = url.replace("?sslmode=require", "").replace("&sslmode=require", "")
        # Create SSL context for asyncpg
        ctx = ssl_module.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl_module.CERT_NONE
        connect_args["ssl"] = ctx

    return create_async_engine(
        url,
        echo=settings.DEBUG,
        connect_args=connect_args,
    )


engine = _build_engine()

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db():
    """Dependency that yields an async database session."""
    async with async_session() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Create all tables (for development). Use Alembic in production."""
    async with engine.begin() as conn:
        from app.db.models import (
            Tenant, User, Document, DocumentVersion, Change,
            ChangeDetail, Source, Recipient, AuditLog, Notification
        )
        await conn.run_sync(Base.metadata.create_all)
