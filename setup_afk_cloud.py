import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
import time
from dotenv import find_dotenv, load_dotenv
import requests
from requests.adapters import HTTPAdapter

from db import get_db_connection

load_dotenv(find_dotenv(usecwd=True), override=True)

CLIENT_ID = os.getenv("BNET_CLIENT_ID", "")
CLIENT_SECRET = os.getenv("BNET_CLIENT_SECRET", "")
REGION = os.getenv("WOW_REGION", "us").lower()
RULESET_ID = int(os.getenv("WOW_RULESET_ID", "2"))
LOCALE = os.getenv("WOW_LOCALE", "en_US")
POLL_INTERVAL_SECONDS = int(os.getenv("POLL_INTERVAL_SECONDS", "900"))
DB_PATH = os.getenv("MARKET_DB_PATH", r"D:\Project\AhStock\forever_market.db")
OUTPUT_DIR = r"D:\Project\AhStock\ah_snapshots"
SAVE_JSON = os.getenv("SAVE_JSON", "0") == "1"
ITEM_SYNC_BATCH_LIMIT = int(os.getenv("ITEM_SYNC_BATCH_LIMIT", "200"))

TARGET_HOUSE_IDS = {
    int(x.strip())
    for x in os.getenv("WOW_HOUSE_IDS", "").split(",")
    if x.strip()
}

HOUSE_LABELS = {
    110: "PvP - Alliance",
    111: "Normal - Alliance",
    112: "Hardcore - Alliance",
    113: "PvP - Horde",
    114: "Normal - Horde",
    115: "Hardcore - Horde",
    116: "PvP - Blackwater",
    117: "Normal - Blackwater",
    118: "Hardcore - Blackwater",
    119: "RP - Alliance",
    120: "RP - Horde",
    121: "RP - Blackwater",
    123: "RP-PvP - Alliance",
    124: "RP-PvP - Horde",
    125: "RP-PvP - Blackwater",
}

_DB_INITIALIZED = False


def _build_session(pool_size: int = 16) -> requests.Session:
    session = requests.Session()
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def init_db(db_path: str = ""):
    global _DB_INITIALIZED
    conn = get_db_connection()

    if not _DB_INITIALIZED:
        conn.executescript(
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

        cols = {r[1] for r in conn.execute("PRAGMA table_info(market_snapshots)").fetchall()}
        if "house_id" not in cols:
            conn.execute("ALTER TABLE market_snapshots ADD COLUMN house_id INTEGER NOT NULL DEFAULT 0;")

        conn.executescript(
            """
            CREATE INDEX IF NOT EXISTS idx_snapshots_house_item_time
                ON market_snapshots (region, house_id, market_type, item_id, observed_ts);

            CREATE INDEX IF NOT EXISTS idx_snapshots_house_time
                ON market_snapshots (region, house_id, observed_ts);
            """
        )
        conn.commit()
        _DB_INITIALIZED = True

    return conn


def get_access_token(client_id: str, client_secret: str, session: requests.Session | None = None) -> str:
    client = session or requests
    resp = client.post(
        "https://oauth.battle.net/token",
        data={"grant_type": "client_credentials"},
        auth=(client_id, client_secret),
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def api_get(
    url: str,
    token: str,
    namespace: str,
    extra_params: dict | None = None,
    session: requests.Session | None = None,
) -> dict:
    client = session or requests
    params = {"namespace": namespace, "locale": LOCALE}
    if extra_params:
        params.update(extra_params)
    resp = client.get(
        url,
        headers={"Authorization": f"Bearer {token}", "Accept-Encoding": "gzip"},
        params=params,
        timeout=90,
    )
    resp.raise_for_status()
    return resp.json()


def aggregate_rows(rows_by_item: dict[int, list[tuple[int, int]]]) -> dict[int, dict]:
    aggregated = {}
    for item_id, pairs in rows_by_item.items():
        valid = [(p, q) for p, q in pairs if p and p > 0 and q and q > 0]
        if not valid:
            continue
        total_qty = sum(q for _, q in valid)
        min_price = min(p for p, _ in valid)
        total_value = sum(p * q for p, q in valid)
        vwap = total_value / total_qty if total_qty else 0.0
        aggregated[item_id] = {
            "item_id": item_id,
            "supply": total_qty,
            "listings": len(valid),
            "min_price_copper": min_price,
            "vwap_copper": round(vwap, 2),
        }
    return aggregated


def fetch_house_commodities(
    session: requests.Session,
    url: str,
    token: str,
    ns: str,
    rows_by_item: defaultdict[int, list[tuple[int, int]]],
) -> None:
    try:
        resp = session.get(
            url,
            headers={"Authorization": f"Bearer {token}", "Accept-Encoding": "gzip"},
            params={"namespace": ns, "locale": LOCALE},
            timeout=90,
        )
        if resp.status_code == 404:
            return
        resp.raise_for_status()
        comm_data = resp.json()
        entries = comm_data.get("auctions") or comm_data.get("commodities") or []
        for entry in entries:
            item_id = (entry.get("item") or {}).get("id") or entry.get("id")
            qty = entry.get("quantity", 1)
            price = entry.get("unit_price") or entry.get("buyout")
            if item_id and price:
                rows_by_item[int(item_id)].append((int(price), int(qty)))
    except requests.RequestException as exc:
        print(f"Warning: failed commodities fetch for {url}: {exc}")


def fetch_forever_market(region: str, ruleset_id: int, token: str, session: requests.Session | None = None) -> dict:
    host = f"https://{region}.api.blizzard.com"
    ns = f"dynamic-forever-{region}"
    now_dt = datetime.now(timezone.utc)
    observed_at = now_dt.isoformat()
    observed_ts = int(now_dt.timestamp())

    owns_session = session is None
    active_session = session or _build_session(pool_size=8)

    try:
        index_url = f"{host}/data/wow/ruleset/{ruleset_id}/auctions/index"
        index_data = api_get(index_url, token, ns, session=active_session)
        houses = index_data.get("auctions", [])

        scanned_houses = []
        houses_data = {}

        for house in houses:
            house_id = house.get("id")
            if house_id is None or (TARGET_HOUSE_IDS and house_id not in TARGET_HOUSE_IDS):
                continue

            house_url = f"{host}/data/wow/ruleset/{ruleset_id}/auctions/{house_id}"
            house_data = api_get(house_url, token, ns, session=active_session)

            regular_rows_by_item = defaultdict(list)
            commodity_rows_by_item = defaultdict(list)

            for auc in house_data.get("auctions", []):
                item_id = (auc.get("item") or {}).get("id")
                qty = auc.get("quantity", 1)
                price = auc.get("buyout") or auc.get("unit_price")
                if item_id and price:
                    regular_rows_by_item[int(item_id)].append((int(price), int(qty)))

            commodities_href = (
                ((house_data.get("_links") or {}).get("commodities") or {}).get("href")
                or f"{host}/data/wow/ruleset/{ruleset_id}/auctions/{house_id}/commodities"
            )
            fetch_house_commodities(active_session, commodities_href, token, ns, commodity_rows_by_item)

            reg_agg = aggregate_rows(regular_rows_by_item)
            com_agg = aggregate_rows(commodity_rows_by_item)

            scanned_houses.append(
                {
                    "house_id": house_id,
                    "label": HOUSE_LABELS.get(house_id, f"House #{house_id}"),
                    "regular_items": len(reg_agg),
                    "commodity_items": len(com_agg),
                }
            )

            if reg_agg or com_agg:
                houses_data[house_id] = {
                    "regular_items": reg_agg,
                    "commodity_items": com_agg,
                }

        return {
            "region": region,
            "ruleset_id": ruleset_id,
            "observed_at": observed_at,
            "observed_ts": observed_ts,
            "houses": scanned_houses,
            "houses_data": houses_data,
        }
    finally:
        if owns_session:
            active_session.close()


def _load_prior_house_state(cur, region: str, house_id: int, observed_ts: int):
    """Loads the latest prior snapshot timestamp and per-(market_type, item_id) stats in 2 queries."""
    prev_poll_row = cur.execute(
        """
        SELECT MAX(observed_ts)
        FROM market_snapshots
        WHERE region = ? AND house_id = ? AND observed_ts < ?
        """,
        (region, house_id, observed_ts),
    ).fetchone()
    last_ts = prev_poll_row[0] if prev_poll_row else None
    if not last_ts:
        return None, {}

    prior_rows = cur.execute(
        """
        SELECT market_type, item_id, supply, listings, min_price_copper, vwap_copper
        FROM market_snapshots
        WHERE region = ? AND house_id = ? AND observed_ts = ?
        """,
        (region, house_id, last_ts),
    ).fetchall()

    prior_map: dict[tuple[str, int], tuple[int, int, int, float]] = {}
    for m_type, item_id, p_supply, p_listings, p_min, p_vwap in prior_rows:
        prior_map[(str(m_type), int(item_id))] = (
            int(p_supply),
            int(p_listings),
            int(p_min),
            float(p_vwap),
        )
    return int(last_ts), prior_map


def save_snapshot_to_db(conn, snapshot: dict) -> int:
    region = snapshot["region"]
    ruleset_id = snapshot["ruleset_id"]
    observed_ts = snapshot["observed_ts"]
    observed_at = snapshot["observed_at"]

    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO poll_runs (observed_at_utc, observed_ts, region, ruleset_id, houses_json)
        VALUES (?, ?, ?, ?, ?)
        """,
        (observed_at, observed_ts, region, ruleset_id, json.dumps(snapshot["houses"])),
    )
    poll_id = cur.lastrowid

    rows_to_insert = []
    sold_out_count = 0

    for house_id, h_payload in snapshot["houses_data"].items():
        last_ts, prior_map = _load_prior_house_state(cur, region, house_id, observed_ts)
        elapsed_hours = max((observed_ts - last_ts) / 3600.0, 1e-6) if last_ts else None

        for market_type, bucket_key in (("regular", "regular_items"), ("commodity", "commodity_items")):
            bucket = h_payload[bucket_key]
            for item_id, stats in bucket.items():
                curr_supply = stats["supply"]
                curr_listings = stats["listings"]
                curr_min = stats["min_price_copper"]
                curr_vwap = stats["vwap_copper"]

                prev = prior_map.get((market_type, item_id))
                if prev is not None and elapsed_hours is not None:
                    prev_supply, _prev_listings, _prev_min, prev_vwap = prev
                    supply_delta = curr_supply - prev_supply
                    price_delta_pct = (
                        round(((curr_vwap - prev_vwap) / prev_vwap) * 100.0, 2)
                        if prev_vwap > 0
                        else 0.0
                    )
                    cleared_qty = max(0, prev_supply - curr_supply)
                    demand_score = round(cleared_qty / elapsed_hours, 2) if supply_delta < 0 else 0.0
                else:
                    supply_delta = None
                    price_delta_pct = None
                    cleared_qty = None
                    demand_score = None

                rows_to_insert.append(
                    (
                        poll_id,
                        observed_ts,
                        region,
                        ruleset_id,
                        house_id,
                        item_id,
                        market_type,
                        curr_supply,
                        curr_listings,
                        curr_min,
                        curr_vwap,
                        price_delta_pct,
                        supply_delta,
                        cleared_qty,
                        demand_score,
                    )
                )

        if last_ts is not None and elapsed_hours is not None:
            for market_type, bucket_key in (("regular", "regular_items"), ("commodity", "commodity_items")):
                current_ids = set(h_payload[bucket_key].keys())
                for (p_market_type, p_item_id), (prev_supply, _p_list, _p_min, prev_vwap) in prior_map.items():
                    if p_market_type == market_type and prev_supply > 0 and p_item_id not in current_ids:
                        sold_out_count += 1
                        rows_to_insert.append(
                            (
                                poll_id,
                                observed_ts,
                                region,
                                ruleset_id,
                                house_id,
                                p_item_id,
                                market_type,
                                0,
                                0,
                                0,
                                prev_vwap,
                                0.0,
                                -prev_supply,
                                prev_supply,
                                round(prev_supply / elapsed_hours, 2),
                            )
                        )

    if rows_to_insert:
        cur.executemany(
            """
            INSERT INTO market_snapshots (
                poll_id, observed_ts, region, ruleset_id, house_id, item_id, market_type,
                supply, listings, min_price_copper, vwap_copper,
                price_delta_pct, supply_delta, estimated_cleared_qty, demand_score
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows_to_insert,
        )
    conn.commit()
    snapshot["_sold_out_count"] = sold_out_count
    return len(rows_to_insert)


def sync_missing_item_names(
    conn,
    region: str,
    token: str,
    batch_limit: int = ITEM_SYNC_BATCH_LIMIT,
    session: requests.Session | None = None,
) -> int:
    if batch_limit <= 0:
        return 0

    missing = [
        r[0]
        for r in conn.execute(
            """
            SELECT DISTINCT s.item_id
            FROM market_snapshots s
            LEFT JOIN item_metadata m ON m.item_id = s.item_id
            WHERE m.item_id IS NULL OR m.name IS NULL
            LIMIT ?
            """,
            (batch_limit,),
        ).fetchall()
    ]
    if not missing:
        return 0

    owns_session = session is None
    active_session = session or _build_session(pool_size=16)
    headers = {"Authorization": f"Bearer {token}", "Accept-Encoding": "gzip"}
    params = {"namespace": f"static-forever-{region}", "locale": LOCALE}

    def lookup(item_id: int) -> tuple[int, str | None]:
        url = f"https://{region}.api.blizzard.com/data/wow/item/{item_id}"
        try:
            r = active_session.get(url, headers=headers, params=params, timeout=15)
            if r.status_code == 200:
                name = r.json().get("name")
                if isinstance(name, dict):
                    return item_id, name.get(LOCALE) or name.get("en_US")
                return item_id, name
            if r.status_code == 404:
                return item_id, f"Unknown Item #{item_id}"
        except requests.RequestException:
            pass
        return item_id, None

    try:
        now_ts = int(time.time())
        with ThreadPoolExecutor(max_workers=12) as pool:
            results = [(iid, name, now_ts) for iid, name in pool.map(lookup, missing) if name]

        if results:
            conn.executemany(
                "INSERT OR REPLACE INTO item_metadata (item_id, name, updated_ts) VALUES (?, ?, ?)",
                results,
            )
            conn.commit()
        return len(results)
    finally:
        if owns_session:
            active_session.close()


def run_once() -> None:
    conn = init_db(DB_PATH)
    session = _build_session(pool_size=16)
    try:
        token = get_access_token(CLIENT_ID, CLIENT_SECRET, session=session)
        snapshot = fetch_forever_market(REGION, RULESET_ID, token, session=session)
        inserted_count = save_snapshot_to_db(conn, snapshot)
        newly_named = sync_missing_item_names(conn, REGION, token, session=session)
        sold_out_n = snapshot.get("_sold_out_count", 0)
        print(
            f"[{snapshot['observed_at']}] Stored {inserted_count} rows "
            f"({sold_out_n} sold-out) across {len(snapshot['houses_data'])} active servers "
            f"| Named {newly_named} new items"
        )
    finally:
        session.close()
        conn.close()


def run_loop() -> None:
    conn = init_db(DB_PATH)
    if SAVE_JSON:
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    session = _build_session(pool_size=16)
    token = get_access_token(CLIENT_ID, CLIENT_SECRET, session=session)
    token_obtained_at = time.monotonic()

    try:
        while True:
            if time.monotonic() - token_obtained_at > 82800:
                token = get_access_token(CLIENT_ID, CLIENT_SECRET, session=session)
                token_obtained_at = time.monotonic()

            try:
                snapshot = fetch_forever_market(REGION, RULESET_ID, token, session=session)
                inserted_count = save_snapshot_to_db(conn, snapshot)
                newly_named = sync_missing_item_names(conn, REGION, token, session=session)

                if SAVE_JSON:
                    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
                    os.makedirs(OUTPUT_DIR, exist_ok=True)
                    out_path = os.path.join(OUTPUT_DIR, f"market_{REGION}_r{RULESET_ID}_{stamp}.json")
                    with open(out_path, "w", encoding="utf-8") as f:
                        json.dump(snapshot, f, indent=2)

                sold_out_n = snapshot.get("_sold_out_count", 0)
                print(
                    f"[{snapshot['observed_at']}] Stored {inserted_count} rows "
                    f"({sold_out_n} sold-out) across {len(snapshot['houses_data'])} active servers "
                    f"| Named {newly_named} new items"
                )
            except requests.HTTPError as exc:
                status = exc.response.status_code if exc.response else "n/a"
                print(f"HTTP error during fetch: {exc} (status={status})")
                if exc.response is not None and exc.response.status_code == 401:
                    token = get_access_token(CLIENT_ID, CLIENT_SECRET, session=session)
                    token_obtained_at = time.monotonic()
            except Exception as exc:
                print(f"Unexpected error during fetch: {exc}")

            time.sleep(POLL_INTERVAL_SECONDS)
    except KeyboardInterrupt:
        print("\nStopping fetcher...")
    finally:
        session.close()
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true", help="Run a single fetch cycle and exit")
    args = parser.parse_args()
    if args.once:
        run_once()
    else:
        run_loop()