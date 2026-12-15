import logging

from alembic import context

import app.models  # noqa: F401  (loads every table)
from app.database.base import Base
from app.database.session import engine

logging.basicConfig()
logging.getLogger("alembic").setLevel(logging.INFO)

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
