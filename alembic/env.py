import asyncio
import os
import sys
from logging.config import fileConfig
from os.path import abspath, dirname

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlmodel import SQLModel

from alembic import context

# 1. Add the project root directory to the Python path.
# This allows Alembic to find the 'app' module.
sys.path.insert(0, dirname(dirname(abspath(__file__))))

# 2. EXPLICITLY IMPORT ALL MODELS THAT ALEMBIC MUST TRACK.
# Alembic only knows about tables that are registered in SQLModel.metadata.
# If a model is NOT imported here, Alembic will ignore it or try to drop it!

# Import modular models (New architecture)
from app.models.event import Event

# Import legacy/general models (Old architecture)
from app.models.user import User
from app.modules.notifications.models import Notification, NotificationRule
from app.modules.roles.models import Role, UserRole

# Note: We removed 'role' from app.models to avoid circular imports and clean up the old structure.

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 3. Set the target metadata. 
# SQLModel automatically collects all imported table definitions into this single object.
target_metadata = SQLModel.metadata


def get_url():
    """Get the database URL from environment variables."""
    return os.getenv("DATABASE_URL")


async def run_migrations_online() -> None:
    """Run migrations in 'online' mode (connected to a real database)."""
    url = get_url()
    if not url:
        raise ValueError("No DATABASE_URL found in environment variables")

    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = url

    # Create an async database engine
    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    # Run the synchronous migration function inside the async connection
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)


def do_run_migrations(connection):
    """Configure the migration context and run the migrations."""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,  # Detects changes in column types (e.g., String to JSONB)
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode (generates SQL script without connecting to DB)."""
    url = get_url()
    if not url:
        raise ValueError("No DATABASE_URL found in environment variables")

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


# Decide whether to run online or offline based on Alembic's context
if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())