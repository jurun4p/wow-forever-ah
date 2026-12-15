import os
import sqlite3
import libsql

DB_PATH = os.getenv("MARKET_DB_PATH", "/tmp/forever_market.db")
TURSO_URL = os.getenv("TURSO_DATABASE_URL", "").strip()
TURSO_TOKEN = os.getenv("TURSO_AUTH_TOKEN", "").strip()


class _HybridRow:
    def __init__(self, cols, values):
        self._values = tuple(values)
        self._map = dict(zip(cols, self._values))

    def __getitem__(self, key):
        if isinstance(key, int):
            return self._values[key]
        return self._map[key]

    def keys(self):
        return self._map.keys()

    def __iter__(self):
        return iter(self._values)


class DictCursorWrapper:
    def __init__(self, cursor):
        self._cur = cursor

    def execute(self, sql: str, params=()):
        self._cur.execute(sql, tuple(params) if params else ())
        return self

    def executemany(self, sql: str, seq_of_params):
        self._cur.executemany(sql, [tuple(p) for p in seq_of_params])
        return self

    def executescript(self, sql: str):
        self._cur.executescript(sql)
        return self

    def _wrap_row(self, row):
        if row is None:
            return None
        if isinstance(row, sqlite3.Row) or not self._cur.description:
            return row
        cols = [d[0] for d in self._cur.description]
        return _HybridRow(cols, row)

    def fetchone(self):
        return self._wrap_row(self._cur.fetchone())

    def fetchall(self):
        rows = self._cur.fetchall()
        if not rows or isinstance(rows[0], sqlite3.Row) or not self._cur.description:
            return rows
        cols = [d[0] for d in self._cur.description]
        return [_HybridRow(cols, r) for r in rows]

    @property
    def lastrowid(self):
        return self._cur.lastrowid


class TursoConnWrapper:
    def __init__(self, raw_conn):
        self._conn = raw_conn

    def cursor(self):
        return DictCursorWrapper(self._conn.cursor())

    def execute(self, sql: str, params=()):
        return self.cursor().execute(sql, params)

    def executemany(self, sql: str, seq_of_params):
        return self.cursor().executemany(sql, seq_of_params)

    def executescript(self, sql: str):
        return self.cursor().executescript(sql)

    def commit(self):
        self._conn.commit()

    def close(self):
        self._conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self._conn.commit()
        self._conn.close()


def get_db_connection():
    if TURSO_URL:
        raw = libsql.connect(
            database=TURSO_URL,
            auth_token=TURSO_TOKEN,
            isolation_level=None,
        )
        return TursoConnWrapper(raw)

    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    return conn
