import os
import sqlite3
import libsql

LOCAL_DB = r"D:\Project\AhStock\forever_market.db"
TURSO_URL = "libsql://forever-market-jurun4p.aws-us-east-1.turso.io"
TURSO_TOKEN = os.getenv("TURSO_AUTH_TOKEN") or input("Paste new TURSO_AUTH_TOKEN: ").strip()
BATCH_SIZE = 500


def migrate() -> None:
    local = sqlite3.connect(LOCAL_DB)
    remote = libsql.connect(database=TURSO_URL, auth_token=TURSO_TOKEN, isolation_level=None)

    remote.executescript(
        """
        CREATE TABLE IF NOT EXISTS poll_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            observed_at_utc TEXT NOT NULL,
            observed_ts INTEGER NOT NULL,
            region TEXT NOT NULL,
            ruleset_id INTEGER NOT NULL,
            houses_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS market_snapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            poll_id INTEGER NOT NULL REFERENCES poll_runs(id) ON DELETE CASCADE,
            observed_ts INTEGER NOT NULL,
            region TEXT NOT NULL,
            ruleset_id INTEGER NOT NULL,
            house_id INTEGER NOT NULL DEFAULT 0,
            item_id INTEGER NOT NULL,
            market_type TEXT NOT NULL CHECK (market_type IN ('regular', 'commodity')),
            supply INTEGER NOT NULL,
            listings INTEGER NOT NULL,
            min_price_copper INTEGER NOT NULL,
            vwap_copper REAL NOT NULL,
            price_delta_pct REAL,
            supply_delta INTEGER,
            estimated_cleared_qty INTEGER,
            demand_score REAL
        );
        CREATE TABLE IF NOT EXISTS item_metadata (
            item_id INTEGER PRIMARY KEY,
            name TEXT,
            updated_ts INTEGER
        );
        """
    )

    items = local.execute("SELECT item_id, name, updated_ts FROM item_metadata").fetchall()
    for i in range(0, len(items), BATCH_SIZE):
        remote.executemany(
            "INSERT OR REPLACE INTO item_metadata (item_id, name, updated_ts) VALUES (?, ?, ?)",
            items[i : i + BATCH_SIZE],
        )
    print(f"Migrated {len(items)} item_metadata rows.")

    polls = local.execute(
        "SELECT id, observed_at_utc, observed_ts, region, ruleset_id, houses_json FROM poll_runs"
    ).fetchall()
    for i in range(0, len(polls), BATCH_SIZE):
        remote.executemany(
            """INSERT OR IGNORE INTO poll_runs
               (id, observed_at_utc, observed_ts, region, ruleset_id, houses_json)
               VALUES (?, ?, ?, ?, ?, ?)""",
            polls[i : i + BATCH_SIZE],
        )
    print(f"Migrated {len(polls)} poll_runs rows.")

    snaps = local.execute(
        """SELECT id, poll_id, observed_ts, region, ruleset_id, house_id, item_id, market_type,
                  supply, listings, min_price_copper, vwap_copper, price_delta_pct,
                  supply_delta, estimated_cleared_qty, demand_score
           FROM market_snapshots"""
    ).fetchall()
    for i in range(0, len(snaps), BATCH_SIZE):
        remote.executemany(
            """INSERT OR IGNORE INTO market_snapshots
               (id, poll_id, observed_ts, region, ruleset_id, house_id, item_id, market_type,
                supply, listings, min_price_copper, vwap_copper, price_delta_pct,
                supply_delta, estimated_cleared_qty, demand_score)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            snaps[i : i + BATCH_SIZE],
        )
        print(f"  Snapshots: {min(i + BATCH_SIZE, len(snaps))}/{len(snaps)}")

    remote.commit()
    local.close()
    remote.close()
    print("Migration complete.")


if __name__ == "__main__":
    migrate()