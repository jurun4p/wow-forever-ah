from pathlib import Path

BASE_DIR = Path(r"D:\Project\AhStock")
WORKFLOW_DIR = BASE_DIR / ".github" / "workflows"

GITIGNORE = """.env
.venv/
__pycache__/
*.db
*.db-wal
*.db-shm
ah_snapshots/
db_backups/
deploy/
"""

REQUIREMENTS_TXT = """fastapi>=0.115.0
uvicorn[standard]>=0.30.0
requests>=2.32.0
python-dotenv>=1.0.1
libsql>=0.1.5
"""

DB_PY = """import os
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
"""

WORKFLOW_YML = """name: Fetch WoW Forever AH

on:
  schedule:
    - cron: '*/15 * * * *'
  workflow_dispatch:

concurrency:
  group: wow-forever-ah-fetch
  cancel-in-progress: false

jobs:
  fetch:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'
          cache: 'pip'

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt

      - name: Run single AH snapshot fetch
        env:
          BNET_CLIENT_ID: ${{ secrets.BNET_CLIENT_ID }}
          BNET_CLIENT_SECRET: ${{ secrets.BNET_CLIENT_SECRET }}
          TURSO_DATABASE_URL: ${{ secrets.TURSO_DATABASE_URL }}
          TURSO_AUTH_TOKEN: ${{ secrets.TURSO_AUTH_TOKEN }}
          WOW_REGION: ${{ vars.WOW_REGION || 'us' }}
          WOW_RULESET_ID: ${{ vars.WOW_RULESET_ID || '2' }}
          WOW_LOCALE: ${{ vars.WOW_LOCALE || 'en_US' }}
        run: python forever_ah_fetcher.py --once
"""

RENDER_YAML = """services:
  - type: web
    name: wow-forever-ah-dashboard
    runtime: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn market_dashboard:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.12.7
      - key: WOW_REGION
        value: us
      - key: TURSO_DATABASE_URL
        sync: false
      - key: TURSO_AUTH_TOKEN
        sync: false
"""


def patch_fetcher(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    if "import argparse" not in text:
        text = "import argparse\n" + text
    if "from db import get_db_connection" not in text:
        text = text.replace("import sqlite3\n", "from db import get_db_connection\n")

    old_init = """def init_db(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA foreign_keys=ON;")"""

    new_init = """def init_db(db_path: str = ""):
    conn = get_db_connection()"""

    if old_init in text:
        text = text.replace(old_init, new_init)

    if "def run_once(" not in text:
        old_loop = "def run_loop() -> None:"
        new_loop = """def run_once() -> None:
    conn = init_db(DB_PATH)
    try:
        token = get_access_token(CLIENT_ID, CLIENT_SECRET)
        snapshot = fetch_forever_market(REGION, RULESET_ID, token)
        inserted_count = save_snapshot_to_db(conn, snapshot)
        newly_named = sync_missing_item_names(conn, REGION, token)
        sold_out_n = snapshot.get("_sold_out_count", 0)
        print(
            f"[{snapshot['observed_at']}] Stored {inserted_count} rows "
            f"({sold_out_n} sold-out) across {len(snapshot['houses_data'])} active servers "
            f"| Named {newly_named} new items"
        )
    finally:
        conn.close()


def run_loop() -> None:"""
        text = text.replace(old_loop, new_loop)

    old_main = """if __name__ == "__main__":
    run_loop()"""
    new_main = """if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true", help="Run a single fetch cycle and exit")
    args = parser.parse_args()
    if args.once:
        run_once()
    else:
        run_loop()"""
    if old_main in text:
        text = text.replace(old_main, new_main)

    path.write_text(text, encoding="utf-8")


def patch_dashboard(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    if "from db import get_db_connection" not in text:
        text = text.replace("import sqlite3\n", "from db import get_db_connection\n")

    old_conn = """def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")"""

    new_conn = """def get_conn():
    conn = get_db_connection()"""

    if old_conn in text:
        text = text.replace(old_conn, new_conn)

    path.write_text(text, encoding="utf-8")


def main() -> None:
    WORKFLOW_DIR.mkdir(parents=True, exist_ok=True)
    (BASE_DIR / ".gitignore").write_text(GITIGNORE.strip() + "\n", encoding="utf-8")
    (BASE_DIR / "requirements.txt").write_text(REQUIREMENTS_TXT.strip() + "\n", encoding="utf-8")
    (BASE_DIR / "db.py").write_text(DB_PY.strip() + "\n", encoding="utf-8")
    (WORKFLOW_DIR / "fetch_ah.yml").write_text(WORKFLOW_YML.strip() + "\n", encoding="utf-8")
    (BASE_DIR / "render.yaml").write_text(RENDER_YAML.strip() + "\n", encoding="utf-8")

    fetcher_path = BASE_DIR / "forever_ah_fetcher.py"
    dashboard_path = BASE_DIR / "market_dashboard.py"
    if fetcher_path.exists():
        patch_fetcher(fetcher_path)
    if dashboard_path.exists():
        patch_dashboard(dashboard_path)

    print("AFK cloud setup complete:")
    print("  - db.py (Turso libsql + local SQLite fallback)")
    print("  - .github/workflows/fetch_ah.yml (15-min cron)")
    print("  - render.yaml + requirements.txt + .gitignore")
    print("  - Patched forever_ah_fetcher.py (--once) and market_dashboard.py")


if __name__ == "__main__":
    main()
    