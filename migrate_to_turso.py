import os
import sqlite3
import time
import libsql

LOCAL_DB = r"D:\Project\AhStock\forever_market.db"
TURSO_URL = "libsql://forever-market-jurun4p.aws-us-east-1.turso.io"
TURSO_TOKEN = os.getenv("TURSO_AUTH_TOKEN") or input("Paste new TURSO_AUTH_TOKEN: ").strip()

# SQLite allows up to 999 or 32,766 bound parameters per query depending on version.
# 50 rows * 16 columns = 800 parameters per query (safe for all SQLite/libsql builds).
SNAP_BATCH = 50
ITEM_BATCH = 250
POLL_BATCH = 100


def bulk_insert(remote, table: str, cols: list[str], rows: list[tuple], batch_size: int, mode: str = "IGNORE") -> None:
    if not rows:
        return
    col_str = ", ".join(cols)
    single_placeholder = "(" + ", ".join(["?"] * len(cols)) + ")"
    total = len(rows)

    for i in range(0, total, batch_size):
        chunk = rows[i : i + batch_size]
        placeholders = ", ".join([single_placeholder] * len(chunk))
        flat_params = [val for row in chunk for val in row]
        sql = f"INSERT OR {mode} INTO {table} ({col_str}) VALUES {placeholders}"
        remote.execute(sql, flat_params)
        print(f"  {table}: {min(i + batch_size, total)}/{total}", flush=True)


def migrate() -> None:
    t0 = time.time()
    print("Opening local DB and connecting to Turso...", flush=True)
    local = sqlite3.connect(LOCAL_DB)
    remote = libsql.connect(database=TURSO_URL, auth_token=TURSO_TOKEN, isolation_level=None)

    print("Creating tables on Turso...", flush=True)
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
    print(f"Uploading {len(items)} item_metadata rows...", flush=True)
    bulk_insert(remote, "item_metadata", ["item_id", "name", "updated_ts"], items, ITEM_BATCH, mode="REPLACE")

    polls = local.execute(
        "SELECT id, observed_at_utc, observed_ts, region, ruleset_id, houses_json FROM poll_runs"
    ).fetchall()
    print(f"Uploading {len(polls)} poll_runs rows...", flush=True)
    bulk_insert(
        remote,
        "poll_runs",
        ["id", "observed_at_utc", "observed_ts", "region", "ruleset_id", "houses_json"],
        polls,
        POLL_BATCH,
        mode="IGNORE",
    )

    snaps = local.execute(
        """SELECT id, poll_id, observed_ts, region, ruleset_id, house_id, item_id, market_type,
                  supply, listings, min_price_copper, vwap_copper, price_delta_pct,
                  supply_delta, estimated_cleared_qty, demand_score
           FROM market_snapshots"""
    ).fetchall()
    print(f"Uploading {len(snaps)} market_snapshots rows...", flush=True)
    bulk_insert(
        remote,
        "market_snapshots",
        [
            "id", "poll_id", "observed_ts", "region", "ruleset_id", "house_id", "item_id",
            "market_type", "supply", "listings", "min_price_copper", "vwap_copper",
            "price_delta_pct", "supply_delta", "estimated_cleared_qty", "demand_score",
        ],
        snaps,
        SNAP_BATCH,
        mode="IGNORE",
    )

    local.close()
    remote.close()
    print(f"Migration complete in {time.time() - t0:.1f}s!", flush=True)


if __name__ == "__main__":
    migrate()