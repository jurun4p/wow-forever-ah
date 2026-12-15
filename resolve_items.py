import os
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

CLIENT_ID = os.getenv("BNET_CLIENT_ID", "602eaacde33e4e219f9d45c0597e89e2")
CLIENT_SECRET = os.getenv("BNET_CLIENT_SECRET", "A6pkm2lZ5S6B2T45T7zapQTPGG68Dodn")
REGION = os.getenv("WOW_REGION", "us").lower()
LOCALE = os.getenv("WOW_LOCALE", "en_US")
DB_PATH = os.getenv("MARKET_DB_PATH", "forever_market.db")
MAX_WORKERS = int(os.getenv("ITEM_FETCH_WORKERS", "12"))


def get_access_token(client_id: str, client_secret: str) -> str:
    resp = requests.post(
        "https://oauth.battle.net/token",
        data={"grant_type": "client_credentials"},
        auth=(client_id, client_secret),
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def fetch_item_name(session: requests.Session, item_id: int, region: str, locale: str, token: str) -> tuple[int, str | None]:
    url = f"https://{region}.api.blizzard.com/data/wow/item/{item_id}"
    params = {"namespace": f"static-forever-{region}", "locale": locale}
    headers = {"Authorization": f"Bearer {token}", "Accept-Encoding": "gzip"}

    for attempt in range(3):
        try:
            resp = session.get(url, headers=headers, params=params, timeout=20)
            if resp.status_code == 200:
                data = resp.json()
                name = data.get("name")
                # Handle localized dict responses if locale isn't specified
                if isinstance(name, dict):
                    name = name.get(locale) or next(iter(name.values()), None)
                return item_id, name
            if resp.status_code == 404:
                return item_id, f"Unknown Item #{item_id}"
            if resp.status_code == 429:
                time.sleep(1.0 * (attempt + 1))
                continue
        except requests.RequestException:
            time.sleep(0.5 * (attempt + 1))
    return item_id, None


def backfill_item_names() -> None:
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS item_metadata (
            item_id INTEGER PRIMARY KEY,
            name TEXT,
            updated_ts INTEGER
        );
        """
    )

    missing_rows = conn.execute(
        """
        SELECT DISTINCT s.item_id
        FROM market_snapshots s
        LEFT JOIN item_metadata m ON m.item_id = s.item_id
        WHERE m.item_id IS NULL OR m.name IS NULL
        ORDER BY s.item_id ASC
        """
    ).fetchall()

    missing_ids = [r[0] for r in missing_rows]
    if not missing_ids:
        print("All items in market_snapshots already have cached names.")
        conn.close()
        return

    print(f"Resolving {len(missing_ids)} item names from static-forever-{REGION}...")
    token = get_access_token(CLIENT_ID, CLIENT_SECRET)
    now_ts = int(time.time())
    resolved_batch: list[tuple[int, str, int]] = []
    total_saved = 0

    with requests.Session() as session:
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
            futures = {
                pool.submit(fetch_item_name, session, item_id, REGION, LOCALE, token): item_id
                for item_id in missing_ids
            }

            for idx, future in enumerate(as_completed(futures), start=1):
                item_id, name = future.result()
                if name:
                    resolved_batch.append((item_id, name, now_ts))

                if len(resolved_batch) >= 200:
                    conn.executemany(
                        """
                        INSERT INTO item_metadata (item_id, name, updated_ts)
                        VALUES (?, ?, ?)
                        ON CONFLICT(item_id) DO UPDATE SET
                            name = excluded.name,
                            updated_ts = excluded.updated_ts
                        """,
                        resolved_batch,
                    )
                    conn.commit()
                    total_saved += len(resolved_batch)
                    resolved_batch.clear()
                    print(f"Progress: {idx}/{len(missing_ids)} checked ({total_saved} cached)...")

    if resolved_batch:
        conn.executemany(
            """
            INSERT INTO item_metadata (item_id, name, updated_ts)
            VALUES (?, ?, ?)
            ON CONFLICT(item_id) DO UPDATE SET
                name = excluded.name,
                updated_ts = excluded.updated_ts
            """,
            resolved_batch,
        )
        conn.commit()
        total_saved += len(resolved_batch)

    conn.close()
    print(f"Done! Cached {total_saved} item names in {DB_PATH}.")


if __name__ == "__main__":
    backfill_item_names()