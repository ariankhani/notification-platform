
import asyncio
import os
import sys
from logging.config import fileConfig
from os.path import abspath, dirname

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlmodel import SQLModel

from alembic import context

sys.path.insert(0, dirname(dirname(abspath(__file__))))

# Modular models
# Legacy models
from app.models import (
    delivery,  # noqa: E402, F401
    user,  # noqa: E402, F401
)
from app.modules.events import models as event_models  # noqa: E402, F401
from app.modules.notifications import models as notification_models  # noqa: E402, F401
from app.modules.roles import models as role_models  # noqa: E402, F401

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = SQLModel.metadata

# Prevent migrations with missing model registrations.
expected_tables = {
    "users",
    "roles",
    "user_roles",
    "events",
    "notifications",
    "notification_rules",
    "delivery_attempts",
}

missing_tables = expected_tables - set(target_metadata.tables)

if missing_tables:
    raise RuntimeError(
        f"Missing database models: {sorted(missing_tables)}"
    )


def get_url() -> str:
    url = os.getenv("DATABASE_URL")

    if not url:
        raise ValueError("DATABASE_URL is not configured")

    return url


def do_run_migrations(connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    configuration = config.get_section(config.config_ini_section) or {}
    configuration["sqlalchemy.url"] = get_url()

    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    try:
        async with connectable.connect() as connection:
            await connection.run_sync(do_run_migrations)
    finally:
        await connectable.dispose()


def run_migrations_offline() -> None:
    context.configure(
        url=get_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
