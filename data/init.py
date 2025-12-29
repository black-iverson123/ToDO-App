"""Initialize SQLite database"""


import os
from pathlib import Path
from sqlite3 import connect, Connection, Cursor, IntegrityError

conn: Connection | None = None
curs: Cursor | None = None

def get_db(name: str | None = None, reset: bool = False):
    """Connect to a database file"""
    global conn, curs

    if conn:
        if not reset:
            return
        try:
            conn.close()
        except Exception:
            pass
        conn = None
        curs = None

    if not name:
        name = os.getenv("TODO_DB")
        top_dir = Path(__file__).resolve().parents[1]
        db_dir = top_dir/"db"
        # create the db directory if it doesn't exist (prevents sqlite OperationalError)
        try:
            db_dir.mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
        db_name = "todo.db"
        db_path = str(db_dir/db_name)
        name = os.getenv('TODO_DB', db_path)
    conn = connect(name, check_same_thread=False)
    curs = conn.cursor()

get_db()