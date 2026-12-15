import os
import shutil
import sqlite3
import time
from datetime import datetime

DB_PATH = os.getenv("MARKET_DB_PATH", r"D:\Project\AhStock\forever_market.db")
BACKUP_DIR = os.getenv("MARKET_BACKUP_DIR", r"D:\Project\AhStock\db_backups")


def backup_database(db_path: str, backup_dir: str) -> str:
    os.makedirs(backup_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(backup_dir, f"forever_market_pre_recompute_{stamp}.db")
    shutil.copy2(db_path, backup_path)
    return backup_path


def recompute_historical_demand(db_path: str) -> dict:
    conn = sqlite3.connect(db_path, timeout=60)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")

    old_sum = conn.execute(
        "SELECT ROUND(COALESCE(SUM(demand_score), 0), 2) FROM market_snapshots"
    ).fetchone()[0]

    # Fetch chronological snapshots per (region, house_id, market_type, item_id)
    rows = conn.execute(
        """
        SELECT
            id,
            region,
            house_id,
            market_type,
            item_id,
            observed_ts,
            supply,
            vwap_copper,
            price_delta_pct,
            supply_delta,
            estimated_cleared_qty,
            demand_score
        FROM market_snapshots
        ORDER BY region ASC, house_id ASC, market_type ASC, item_id ASC, observed_ts ASC, id ASC
        """
    ).fetchall()

    prev_state: dict[tuple, tuple[int, float, int]] = {}
    updates: list[tuple] = []
    updated_count = 0

    for (
        row_id,
        region,
        house_id,
        market_type,
        item_id,
        observed_ts,
        curr_supply,
        curr_vwap,
        old_price_delta_pct,
        old_supply_delta,
        old_cleared_qty,
        old_demand_score,
    ) in rows:
        key = (region, house_id, market_type, item_id)
        prev = prev_state.get(key)

        if prev is None:
            # First observed snapshot for this item/market/house has no prior baseline
            new_supply_delta = None
            new_price_delta_pct = None
            new_cleared_qty = None
            new_demand_score = None
        else:
            prev_supply, prev_vwap, prev_ts = prev
            new_supply_delta = curr_supply - prev_supply
            new_price_delta_pct = (
                round(((curr_vwap - prev_vwap) / prev_vwap) * 100.0, 2)
                if prev_vwap and prev_vwap > 0
                else 0.0
            )
            elapsed_hours = max((observed_ts - prev_ts) / 3600.0, 1e-6)
            new_cleared_qty = max(0, prev_supply - curr_supply)

            # Supply-drop-only demand score: count only real cleared units per hour
            new_demand_score = (
                round(new_cleared_qty / elapsed_hours, 2)
                if new_supply_delta < 0
                else 0.0
            )

        prev_state[key] = (curr_supply, curr_vwap, observed_ts)

        changed = (
            new_supply_delta != old_supply_delta
            or new_price_delta_pct != old_price_delta_pct
            or new_cleared_qty != old_cleared_qty
            or new_demand_score != old_demand_score
        )
        if changed:
            updated_count += 1
            updates.append(
                (
                    new_price_delta_pct,
                    new_supply_delta,
                    new_cleared_qty,
                    new_demand_score,
                    row_id,
                )
            )

    with conn:
        if updates:
            conn.executemany(
                """
                UPDATE market_snapshots
                SET
                    price_delta_pct = ?,
                    supply_delta = ?,
                    estimated_cleared_qty = ?,
                    demand_score = ?
                WHERE id = ?
                """,
                updates,
            )

    new_sum = conn.execute(
        "SELECT ROUND(COALESCE(SUM(demand_score), 0), 2) FROM market_snapshots"
    ).fetchone()[0]
    total_rows = conn.execute("SELECT COUNT(*) FROM market_snapshots").fetchone()[0]
    conn.close()

    return {
        "total_rows": total_rows,
        "updated_rows": updated_count,
        "old_demand_sum": old_sum,
        "new_demand_sum": new_sum,
    }


def main() -> None:
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found at {DB_PATH}")

    start = time.perf_counter()
    backup_path = backup_database(DB_PATH, BACKUP_DIR)
    stats = recompute_historical_demand(DB_PATH)
    elapsed = time.perf_counter() - start

    print(f"Backup saved to: {backup_path}")
    print(f"Total snapshot rows: {stats['total_rows']:,}")
    print(f"Updated rows:        {stats['updated_rows']:,}")
    print(f"Old total demand:    {stats['old_demand_sum']:,.2f}")
    print(f"New total demand:    {stats['new_demand_sum']:,.2f}")
    print(f"Completed in {elapsed:.2f}s")


if __name__ == "__main__":
    main()