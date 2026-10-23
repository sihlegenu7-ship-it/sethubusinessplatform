from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool, text

from alembic import context

from backend.config import get_settings
from backend.database import Base

settings = get_settings()

# Alembic's default version column is VARCHAR(32), but some revision ids here are longer.
# SQLite ignores the length; PostgreSQL enforces it, so the column is widened there.
VERSION_NUM_LENGTH = 128

config = context.config
# The config file parser treats "%" as interpolation, so escape it (e.g. URL-encoded passwords).
config.set_main_option("sqlalchemy.url", settings.database_url.replace("%", "%%"))

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def ensure_version_table_width(connection) -> None:
    """Create or widen alembic_version on PostgreSQL before Alembic records a revision."""
    if connection.dialect.name != "postgresql":
        return
    connection.execute(text(
        f"CREATE TABLE IF NOT EXISTS alembic_version (version_num VARCHAR({VERSION_NUM_LENGTH}) NOT NULL, "
        "CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num))"
    ))
    current_length = connection.execute(text(
        "SELECT character_maximum_length FROM information_schema.columns "
        "WHERE table_schema = current_schema() AND table_name = 'alembic_version' AND column_name = 'version_num'"
    )).scalar()
    # Only alter an existing narrower column, so normal starts take no table lock.
    if current_length is not None and current_length < VERSION_NUM_LENGTH:
        connection.execute(text(
            f"ALTER TABLE alembic_version ALTER COLUMN version_num TYPE VARCHAR({VERSION_NUM_LENGTH})"
        ))
    connection.commit()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        ensure_version_table_width(connection)
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
