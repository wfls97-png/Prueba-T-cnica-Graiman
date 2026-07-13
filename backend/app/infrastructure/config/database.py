"""SQLAlchemy async engine / session wiring."""

from collections.abc import AsyncGenerator
from pathlib import Path

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.infrastructure.config.settings import settings


class Base(DeclarativeBase):
    pass


def _ensure_sqlite_directory(database_url: str) -> None:
    if "sqlite" not in database_url:
        return
    # sqlite+aiosqlite:///./data/supplier_risk.db
    prefix = "sqlite+aiosqlite:///"
    if database_url.startswith(prefix):
        db_path = Path(database_url.removeprefix(prefix))
        if not db_path.is_absolute():
            db_path = Path.cwd() / db_path
        db_path.parent.mkdir(parents=True, exist_ok=True)


_ensure_sqlite_directory(settings.database_url)

engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


async def init_database() -> None:
    # Import models so metadata is populated.
    from app.infrastructure.adapters.persistence import models  # noqa: F401
    from sqlalchemy import text

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Lightweight SQLite migration for existing local DBs.
        if "sqlite" in settings.database_url:
            result = await conn.execute(text("PRAGMA table_info(country_risk_consultations)"))
            columns = {row[1] for row in result.fetchall()}
            if "political_stability_year" not in columns:
                await conn.execute(
                    text(
                        "ALTER TABLE country_risk_consultations "
                        "ADD COLUMN political_stability_year VARCHAR(8)"
                    )
                )
