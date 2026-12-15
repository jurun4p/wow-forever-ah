import os
from dotenv import load_dotenv
from db import get_db_connection

load_dotenv()

INDEX_STATEMENTS = [
    """
    CREATE INDEX IF NOT EXISTS idx_poll_runs_scope_ts
      ON poll_runs (region, ruleset_id, observed_ts DESC, id DESC)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_snapshots_poll_house
      ON market_snapshots (poll_id, house_id)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_snapshots_scope_house_ts
      ON market_snapshots (region, ruleset_id, house_id, observed_ts)
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_snapshots_item_house_ts
      ON market_snapshots (item_id, house_id, observed_ts)
    """,
]


def main() -> None:
    if not os.getenv("TURSO_DATABASE_URL"):
        print("Warning: TURSO_DATABASE_URL not set; targeting local SQLite fallback.")
    conn = get_db_connection()
    try:
        for stmt in INDEX_STATEMENTS:
            conn.execute(stmt)
            print("Applied:", " ".join(stmt.split()))
        conn.commit()
    finally:
        conn.close()
    print("All indexes ready.")


if __name__ == "__main__":
    main()