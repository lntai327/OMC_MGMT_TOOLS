import asyncio
import logging
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import settings
from app.core.database import db_manager, sys_db_manager
from app.models.base import Base, SysBase
import app.models  # Ensure all model declarations are loaded into metadata
from app.core.seed import seed_default_admin

logger = logging.getLogger("init_db")


async def _ensure_postgres_database_exists(db_url: str, label: str) -> bool:
    """Attempts to create a missing PostgreSQL database via the maintenance 'postgres' DB."""
    url = make_url(db_url)
    if "postgresql" not in url.drivername or not url.database:
        return False

    target_db = url.database.replace('"', '""')
    admin_url = url.set(database="postgres")
    admin_engine = create_async_engine(admin_url, isolation_level="AUTOCOMMIT")
    try:
        async with admin_engine.connect() as conn:
            exists = await conn.scalar(
                text("SELECT 1 FROM pg_database WHERE datname = :name"),
                {"name": url.database},
            )
            if not exists:
                logger.info(f"Database '{url.database}' ({label}) does not exist. Creating it...")
                await conn.execute(text(f'CREATE DATABASE "{target_db}"'))
                logger.info(f"Database '{url.database}' created successfully.")
            return True
    except Exception as create_exc:
        logger.warning(f"Could not auto-create database '{url.database}' ({label}): {create_exc}")
        return False
    finally:
        await admin_engine.dispose()


async def _init_database(manager, metadata, label: str, max_retries: int, retry_delay: int) -> None:
    """Connects to a database with retries and creates any missing tables in `metadata`."""
    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Connecting to {label} database (attempt {attempt}/{max_retries})...")
            async with manager.engine.begin() as conn:
                await conn.execute(text("SELECT 1"))

                logger.info(f"Checking and creating missing tables in {label} database...")
                await conn.run_sync(metadata.create_all)

            logger.info(f"{label} database schema checked/created successfully.")
            return
        except (OSError, Exception) as exc:
            if "does not exist" in str(exc) and await _ensure_postgres_database_exists(manager.db_url, label):
                continue
            if attempt == max_retries:
                logger.error(f"Failed to connect to {label} database after {max_retries} attempts: {exc}")
                raise
            logger.warning(
                f"{label} database not ready yet (attempt {attempt}/{max_retries}): {exc}. Retrying in {retry_delay}s..."
            )
            await asyncio.sleep(retry_delay)


async def init_db(max_retries: int = 10, retry_delay: int = 2) -> None:
    """
    Ensures database connectivity for both main and system ('sys') databases,
    automatically creates all missing tables defined in SQLAlchemy models,
    and seeds the initial default admin.
    Existing tables and columns will NOT be modified or dropped.
    """
    await _init_database(db_manager, Base.metadata, "main", max_retries, retry_delay)
    await _init_database(sys_db_manager, SysBase.metadata, "sys", max_retries, retry_delay)

    # Seed default admin user
    await seed_default_admin()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(init_db())
