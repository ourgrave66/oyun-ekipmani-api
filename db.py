import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path


DEFAULT_DB_PATH = "ekipmanlar.db"


@contextmanager
def get_db_connection(db_path=None):
    """Yield a SQLite connection and close it when the operation finishes."""
    path = db_path or os.environ.get("DB_PATH") or DEFAULT_DB_PATH
    with closing(sqlite3.connect(path)) as connection:
        connection.row_factory = sqlite3.Row
        yield connection


def init_db(db_path=None):
    """Create the database schema if it does not already exist."""
    schema_path = Path(__file__).with_name("schema.sql")
    schema = schema_path.read_text(encoding="utf-8")

    with get_db_connection(db_path) as connection:
        connection.executescript(schema)
        connection.commit()
