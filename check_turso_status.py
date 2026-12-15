import json
import os
from datetime import datetime, timezone
from dotenv import find_dotenv, load_dotenv
from db import get_db_connection

load_dotenv(find_dotenv(usecwd=True), override=True)


def _fmt_ts(ts: int | None) -> str:
    if not ts:
        return "n/a"
    dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
    return f"{dt.strftime('%Y-%m-%d %H:%M:%S UTC')} ({int(ts)})"


def main() -> None:
    if not os.getenv("TURSO_DATABASE_URL"):
        print("Warning: TURSO_DATABASE_URL is not set; using local SQLite fallback.")

    conn = get_db_connection()
    try:
        cur = conn.cursor()

        for table in ("poll_runs", "market_snapshots", "item_metadata"):
            row = cur.execute(f"SELECT COUNT(*) AS cnt FROM {table}").fetchone()
            cnt = int(row["cnt"] if row and row["cnt"] is not None else 0)
            print(f"{table}: {cnt:,} rows")

        print("\n--- Latest Poll Runs ---")
        polls = cur.execute(
            """
            SELECT id, region, ruleset_id, observed_ts, observed_at_utc, houses_json
            FROM poll_runs
            ORDER BY observed_ts DESC, id DESC
            LIMIT 5
            """
        ).fetchall()

        if not polls:
            print("No poll_runs found yet.")
        else:
            for p in polls:
                houses_raw = p["houses_json"] or "[]"
                try:
                    houses = json.loads(houses_raw)
                    house_count = len(houses) if isinstance(houses, (list, dict)) else 0
                except Exception:
                    house_count = 0
                print(
                    f"poll_id={p['id']} | region={p['region']} | ruleset={p['ruleset_id']} | "
                    f"houses={house_count} | time={_fmt_ts(p['observed_ts'])}"
                )

        print("\n--- Latest Snapshot Timestamp per House ---")
        latest_houses = cur.execute(
            """
            SELECT region, house_id, MAX(observed_ts) AS max_ts, COUNT(*) AS rows_at_latest
            FROM market_snapshots s1
            WHERE observed_ts = (
                SELECT MAX(s2.observed_ts)
                FROM market_snapshots s2
                WHERE s2.region = s1.region AND s2.house_id = s1.house_id
            )
            GROUP BY region, house_id
            ORDER BY region ASC, house_id ASC
            """
        ).fetchall()

        for h in latest_houses:
            print(
                f"region={h['region']} | house_id={h['house_id']} | "
                f"latest_rows={int(h['rows_at_latest']):,} | latest={_fmt_ts(h['max_ts'])}"
            )

        print("\n--- Indexes on market_snapshots & poll_runs ---")
        idx_rows = cur.execute(
            """
            SELECT name, tbl_name
            FROM sqlite_master
            WHERE type = 'index'
              AND tbl_name IN ('market_snapshots', 'poll_runs')
              AND name NOT LIKE 'sqlite_autoindex_%'
            ORDER BY tbl_name, name
            """
        ).fetchall()
        for idx in idx_rows:
            print(f"{idx['tbl_name']}: {idx['name']}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()