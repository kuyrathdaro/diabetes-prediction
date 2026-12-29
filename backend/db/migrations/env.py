from alembic import context

from db.engine import engine
from db.tables import metadata


def run(connection):
    context.configure(connection=connection, target_metadata=metadata)
    with context.begin_transaction():
        context.run_migrations()


connection = context.config.attributes.get("connection")
if connection is not None:
    run(connection)
else:
    # Started from the alembic command.
    with engine().begin() as connection:
        run(connection)
