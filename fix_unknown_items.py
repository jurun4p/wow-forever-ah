import os
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

CLIENT_ID = os.getenv("BNET_CLIENT_ID", "602eaacde33e4e219f9d45c0597e89e2")
CLIENT_SECRET = os.getenv("BNET_CLIENT_SECRET", "A6pkm2lZ5S6B2T45T7zapQTPGG68Dodn")
REGION = os.getenv("WOW_REGION", "us").lower()
LOCALE = os.getenv("WOW_LOCALE", "en_US")
DB_PATH = os.getenv("MARKET_DB_PATH", "forever_market.db")


def get_access_token(client_id: str, client_secret: str) -> str:
    resp = requests.post(
        "https://oauth.battle.net/token",
        data={"grant_type": "client_credentials"},
        auth=(client_id, client_secret),
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def extract_name(payload: dict, locale: str) -> str | None:
    name = payload.get("name")
    if isinstance(name, dict):
        return name.get(locale) or name.get("en_US") or next(iter(name.values()), None)
    if isinstance(name, str) and name.strip():
        return name.strip()
    return None


def resolve_single_item(
    session: requests.Session,
    item_id: int,
    region: str,
    locale: str,
    token: str,
) -> tuple[int, str | None]:
    headers = {"Authorization": f"Bearer {token}", "Accept-Encoding": "gzip"}
    base = f"https://{region}.api.blizzard.com"

    # 1. Try direct item endpoint across static-forever and static-classic1x
    for ns in (f"static-forever-{region}", f"static-classic1x-{region}"):
        try:
            r = session.get(
                f"{base}/data/wow/item/{item_id}",
                headers=headers,
                params={"namespace": ns, "locale": locale},
                timeout=15,
            )
            if r.status_code == 200:
                name = extract_name(r.json(), locale)
                if name:
                    return item_id, name
        except requests.RequestException:
            pass

    # 2. Fallback: Item Search API (catches custom Forever items missing from direct /item/{id})
    for ns in (f"static-forever-{region}", f"static-classic1x-{region}"):
        try:
            r = session.get(
                f"{base}/data/wow/search/item",
                headers=headers,
                params={"namespace": ns, "id": item_id, "_pageSize": 1},
                timeout=15,
            )
            if r.status_code == 200:
                results = r.json().get("results", [])
                if results:
                    data = results[0].get("data", {})
                    name = extract_name(data, locale)
                    if name:
                        return item_id, name
        except requests.RequestException:
            pass

    return item_id, None


def repair_unknown_items() -> None:
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL;")

    rows = conn.execute(
        """
        SELECT DISTINCT s.item_id
        FROM market_snapshots s
        LEFT JOIN item_metadata m ON m.item_id = s.item_id
        WHERE m.item_id IS NULL
           OR m.name IS NULL
           OR m.name LIKE 'Unknown Item #%'
           OR m.name LIKE 'Classic Item #%'
        ORDER BY s.item_id ASC
        """
    ).fetchall()

    ids = [r[0] for r in rows]
    if not ids:
        print("No unknown items left to resolve.")
        conn.close()
        return

    print(f"Re-checking {len(ids)} unresolved items across static-forever, static-classic1x, and search API...")
    token = get_access_token(CLIENT_ID, CLIENT_SECRET)
    now_ts = int(time.time())
    updates: list[tuple[int, str, int]] = []
    still_missing = 0

    with requests.Session() as session:
        with ThreadPoolExecutor(max_workers=10) as pool:
            futures = {
                pool.submit(resolve_single_item, session, iid, REGION, LOCALE, token): iid
                for iid in ids
            }
            for idx, fut in enumerate(as_completed(futures), start=1):
                iid, name = fut.result()
                if name:
                    updates.append((iid, name, now_ts))
                else:
                    still_missing += 1

                if len(updates) >= 150:
                    conn.executemany(
                        """
                        INSERT INTO item_metadata (item_id, name, updated_ts)
                        VALUES (?, ?, ?)
                        ON CONFLICT(item_id) DO UPDATE SET
                            name = excluded.name,
                            updated_ts = excluded.updated_ts
                        """,
                        updates,
                    )
                    conn.commit()
                    updates.clear()
                    print(f"Checked {idx}/{len(ids)}...")

    if updates:
        conn.executemany(
            """
            INSERT INTO item_metadata (item_id, name, updated_ts)
            VALUES (?, ?, ?)
            ON CONFLICT(item_id) DO UPDATE SET
                name = excluded.name,
                updated_ts = excluded.updated_ts
            """,
            updates,
        )
        conn.commit()

    conn.close()
    print(f"Finished! Resolved {len(ids) - still_missing} items; {still_missing} custom IDs not exposed by Blizzard API.")


if __name__ == "__main__":
    repair_unknown_items()