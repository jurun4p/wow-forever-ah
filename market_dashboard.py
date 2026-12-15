import json
import os
import threading
import time
from pathlib import Path
from typing import Any, Callable, Optional

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

from db import get_db_connection

DB_PATH = os.getenv("MARKET_DB_PATH", r"D:\Project\AhStock\forever_market.db")
DEFAULT_REGION = os.getenv("WOW_REGION", "us").lower()
STATIC_DIR = Path(__file__).parent / "static"

CACHE_TTL_SECONDS = int(os.getenv("MARKET_CACHE_TTL", "60"))
MAX_CACHE_ENTRIES = 512

HOUSE_META = {
    0: {"ruleset": "Legacy", "faction": "Combined", "order": 99},
    110: {"ruleset": "PvP", "faction": "Alliance", "order": 1},
    113: {"ruleset": "PvP", "faction": "Horde", "order": 1},
    116: {"ruleset": "PvP", "faction": "Blackwater", "order": 1},
    111: {"ruleset": "Normal", "faction": "Alliance", "order": 2},
    114: {"ruleset": "Normal", "faction": "Horde", "order": 2},
    117: {"ruleset": "Normal", "faction": "Blackwater", "order": 2},
    119: {"ruleset": "RP", "faction": "Alliance", "order": 3},
    120: {"ruleset": "RP", "faction": "Horde", "order": 3},
    121: {"ruleset": "RP", "faction": "Blackwater", "order": 3},
    123: {"ruleset": "RP-PvP", "faction": "Alliance", "order": 4},
    124: {"ruleset": "RP-PvP", "faction": "Horde", "order": 4},
    125: {"ruleset": "RP-PvP", "faction": "Blackwater", "order": 4},
    112: {"ruleset": "Hardcore", "faction": "Alliance", "order": 5},
    115: {"ruleset": "Hardcore", "faction": "Horde", "order": 5},
    118: {"ruleset": "Hardcore", "faction": "Blackwater", "order": 5},
}

BLACKWATER_HOUSE_IDS = {116, 117, 118, 121, 125}

app = FastAPI(title="WoW: Forever Server & Faction AH Terminal")
if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

_state_lock = threading.Lock()
_schema_initialized = False
_response_cache: dict[tuple[Any, ...], tuple[float, Any]] = {}
_scope_version_cache: dict[tuple[str, int], tuple[float, int]] = {}


def _ensure_schema_and_indexes(conn) -> None:
    global _schema_initialized
    if _schema_initialized:
        return
    with _state_lock:
        if _schema_initialized:
            return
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

            CREATE INDEX IF NOT EXISTS idx_snapshots_region_house_ts
                ON market_snapshots (region, house_id, observed_ts);

            CREATE INDEX IF NOT EXISTS idx_snapshots_region_house_item_ts
                ON market_snapshots (region, house_id, item_id, observed_ts);

            CREATE INDEX IF NOT EXISTS idx_snapshots_poll_house
                ON market_snapshots (poll_id, house_id);

            CREATE INDEX IF NOT EXISTS idx_poll_runs_region_ts
                ON poll_runs (region, observed_ts DESC);
            """
        )
        cols = {r[1] for r in conn.execute("PRAGMA table_info(market_snapshots)").fetchall()}
        if "house_id" not in cols:
            conn.execute("ALTER TABLE market_snapshots ADD COLUMN house_id INTEGER NOT NULL DEFAULT 0;")
        _schema_initialized = True


def get_conn():
    conn = get_db_connection()
    _ensure_schema_and_indexes(conn)
    return conn


def get_scope_version(region: str, house_id: int) -> int:
    """Returns latest observed_ts for (region, house_id), cached briefly to avoid extra round-trips."""
    reg = region.lower()
    now = time.monotonic()
    key = (reg, house_id)
    with _state_lock:
        cached = _scope_version_cache.get(key)
        if cached and cached[0] > now:
            return cached[1]

    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT COALESCE(MAX(observed_ts), 0) AS max_ts
            FROM market_snapshots
            WHERE region = ? AND house_id = ?
            """,
            (reg, house_id),
        ).fetchone()
        max_ts = int(row["max_ts"] if row and row["max_ts"] is not None else 0)

    with _state_lock:
        _scope_version_cache[key] = (now + 15.0, max_ts)
    return max_ts


def cached_query(
    namespace: str,
    version_key: tuple[Any, ...],
    params_key: tuple[Any, ...],
    loader: Callable[[], Any],
    ttl_seconds: int = CACHE_TTL_SECONDS,
) -> Any:
    """Caches serialized response data in memory keyed by data version + query parameters."""
    now = time.monotonic()
    cache_key = (namespace, version_key, params_key)

    with _state_lock:
        entry = _response_cache.get(cache_key)
        if entry and entry[0] > now:
            return entry[1]

    payload = loader()

    with _state_lock:
        _response_cache[cache_key] = (now + ttl_seconds, payload)
        if len(_response_cache) > MAX_CACHE_ENTRIES:
            expired = [k for k, (exp, _) in _response_cache.items() if exp <= now]
            for k in expired:
                _response_cache.pop(k, None)
            while len(_response_cache) > MAX_CACHE_ENTRIES:
                oldest_key = next(iter(_response_cache))
                _response_cache.pop(oldest_key, None)

    return payload


@app.get("/api/servers")
def list_servers(region: str = DEFAULT_REGION):
    reg = region.lower()
    ver = get_scope_version(reg, 114) or get_scope_version(reg, 0)

    def _load():
        result = []
        with get_conn() as conn:
            poll_rows = conn.execute(
                """
                SELECT observed_ts, houses_json
                FROM poll_runs
                WHERE region = ?
                ORDER BY observed_ts DESC
                LIMIT 25
                """,
                (reg,),
            ).fetchall()

            houses_seen: dict[int, int] = {}
            for pr in poll_rows:
                ts = int(pr["observed_ts"] or 0)
                raw_json = pr["houses_json"]
                if not raw_json:
                    continue
                try:
                    parsed = json.loads(raw_json)
                except Exception:
                    continue
                if isinstance(parsed, dict):
                    for k in parsed.keys():
                        try:
                            hid = int(k)
                            if hid not in houses_seen:
                                houses_seen[hid] = ts
                        except (ValueError, TypeError):
                            pass
                elif isinstance(parsed, list):
                    for item in parsed:
                        if isinstance(item, dict) and "house_id" in item:
                            hid = int(item["house_id"])
                            if hid not in houses_seen:
                                houses_seen[hid] = ts
                        else:
                            try:
                                hid = int(item)
                                if hid not in houses_seen:
                                    houses_seen[hid] = ts
                            except (ValueError, TypeError):
                                pass

            if houses_seen:
                for hid, last_ts in houses_seen.items():
                    meta = HOUSE_META.get(
                        hid, {"ruleset": f"House #{hid}", "faction": "Unknown", "order": 50}
                    )
                    result.append(
                        {
                            "house_id": hid,
                            "ruleset": meta["ruleset"],
                            "faction": meta["faction"],
                            "order": meta["order"],
                            "ah_cut_pct": 15 if hid in BLACKWATER_HOUSE_IDS else 5,
                            "label": f"{meta['ruleset']} · {meta['faction']}",
                            "distinct_items": 0,
                            "last_seen_ts": last_ts,
                        }
                    )
            else:
                rows = conn.execute(
                    """
                    SELECT
                        house_id,
                        COUNT(DISTINCT item_id) AS distinct_items,
                        MAX(observed_ts) AS last_seen_ts
                    FROM market_snapshots
                    WHERE region = ?
                    GROUP BY house_id
                    ORDER BY house_id ASC
                    """,
                    (reg,),
                ).fetchall()
                for r in rows:
                    hid = int(r["house_id"])
                    meta = HOUSE_META.get(
                        hid, {"ruleset": f"House #{hid}", "faction": "Unknown", "order": 50}
                    )
                    result.append(
                        {
                            "house_id": hid,
                            "ruleset": meta["ruleset"],
                            "faction": meta["faction"],
                            "order": meta["order"],
                            "ah_cut_pct": 15 if hid in BLACKWATER_HOUSE_IDS else 5,
                            "label": f"{meta['ruleset']} · {meta['faction']}",
                            "distinct_items": r["distinct_items"],
                            "last_seen_ts": r["last_seen_ts"],
                        }
                    )

        result.sort(
            key=lambda x: (x["order"], {"Horde": 1, "Alliance": 2, "Blackwater": 3}.get(x["faction"], 9))
        )
        return result

    data = cached_query("servers", (reg, ver), (), _load)
    return JSONResponse(data)


@app.get("/api/top-movers")
def top_movers(
    house_id: int = Query(default=114),
    region: str = DEFAULT_REGION,
    market_type: Optional[str] = Query(default=None, pattern="^(regular|commodity)$"),
    hours: int = Query(default=24, ge=1, le=720),
    include_sold_out: bool = Query(default=True),
    flips_only: bool = Query(default=False),
    min_flip_pct: float = Query(default=0.0, ge=-100.0, le=10000.0),
    sort_by: str = Query(
        default="demand",
        pattern="^(item|floor|vwap|flip_pct|window_pct|supply|demand|price_change|supply_drop)$",
    ),
    sort_dir: str = Query(default="desc", pattern="^(asc|desc)$"),
    search: str = Query(default=""),
    limit: int = Query(default=50, ge=1, le=250),
):
    reg = region.lower()
    max_ts = get_scope_version(reg, house_id)
    if not max_ts:
        return JSONResponse([])

    net_multiplier = 0.85 if house_id in BLACKWATER_HOUSE_IDS else 0.95
    params_key = (
        market_type or "",
        hours,
        include_sold_out,
        flips_only,
        min_flip_pct,
        sort_by,
        sort_dir.lower(),
        search.strip().lower(),
        limit,
    )

    def _load():
        cutoff_ts = max_ts - (hours * 3600)
        filters = ["s.region = ?", "s.house_id = ?", "s.observed_ts >= ?"]
        params: list[Any] = [reg, house_id, cutoff_ts]

        if market_type:
            filters.append("s.market_type = ?")
            params.append(market_type)

        where_clause = " AND ".join(filters)

        outer_conditions = []
        if search.strip():
            term = search.strip()
            if term.isdigit():
                outer_conditions.append("(c.item_id = ? OR LOWER(c.item_name) LIKE ?)")
                params.extend([int(term), f"%{term.lower()}%"])
            else:
                outer_conditions.append("LOWER(c.item_name) LIKE ?")
                params.append(f"%{term.lower()}%")

        if flips_only:
            outer_conditions.append("c.latest_supply > 0")
            outer_conditions.append("c.latest_min_copper > 0")
            outer_conditions.append("c.net_flip_profit_copper > 0")
            if min_flip_pct > 0:
                outer_conditions.append("c.flip_margin_pct >= ?")
                params.append(min_flip_pct)

        outer_where = f"WHERE {' AND '.join(outer_conditions)}" if outer_conditions else ""
        having_clause = (
            "" if (include_sold_out and not flips_only) else "HAVING MAX(CASE WHEN rn_desc = 1 THEN supply END) > 0"
        )

        direction = "ASC" if sort_dir.lower() == "asc" else "DESC"
        order_expr_map = {
            "item": f"LOWER(c.item_name) {direction}, c.item_id {direction}",
            "floor": f"c.latest_min_copper {direction}, c.total_demand_score DESC",
            "vwap": f"c.latest_vwap_copper {direction}, c.total_demand_score DESC",
            "flip_pct": f"c.flip_margin_pct {direction}, c.net_flip_profit_copper DESC",
            "window_pct": f"c.window_price_pct {direction}, c.total_demand_score DESC",
            "supply": f"c.latest_supply {direction}, c.total_demand_score DESC",
            "demand": f"c.total_demand_score {direction}, c.latest_vwap_copper DESC",
            "price_change": f"ABS(COALESCE(c.window_price_pct, 0)) {direction}, c.total_demand_score DESC",
            "supply_drop": f"c.net_supply_delta {direction}, c.total_demand_score DESC",
        }
        order_clause = order_expr_map[sort_by]

        sql = f"""
            WITH windowed AS (
                SELECT
                    s.*,
                    ROW_NUMBER() OVER (
                        PARTITION BY s.item_id, s.market_type
                        ORDER BY s.observed_ts DESC
                    ) AS rn_desc,
                    ROW_NUMBER() OVER (
                        PARTITION BY s.item_id, s.market_type
                        ORDER BY s.observed_ts ASC
                    ) AS rn_asc
                FROM market_snapshots s
                WHERE {where_clause}
            ),
            agg AS (
                SELECT
                    item_id,
                    market_type,
                    ROUND(SUM(COALESCE(demand_score, 0)), 2) AS total_demand_score,
                    SUM(COALESCE(estimated_cleared_qty, 0)) AS total_cleared_qty,
                    SUM(COALESCE(supply_delta, 0)) AS net_supply_delta,
                    MIN(min_price_copper) AS min_price_window,
                    MAX(vwap_copper) AS max_vwap_window,
                    MAX(CASE WHEN rn_desc = 1 THEN vwap_copper END) AS latest_vwap_copper,
                    MAX(CASE WHEN rn_desc = 1 THEN min_price_copper END) AS latest_min_copper,
                    MAX(CASE WHEN rn_desc = 1 THEN supply END) AS latest_supply,
                    MAX(CASE WHEN rn_desc = 1 THEN price_delta_pct END) AS latest_price_delta_pct,
                    MAX(CASE WHEN rn_asc = 1 THEN vwap_copper END) AS first_vwap_copper
                FROM windowed
                GROUP BY item_id, market_type
                {having_clause}
            ),
            calc AS (
                SELECT
                    a.*,
                    COALESCE(m.name, 'Item #' || a.item_id) AS item_name,
                    CASE
                        WHEN a.first_vwap_copper > 0
                        THEN ROUND(((a.latest_vwap_copper - a.first_vwap_copper) / a.first_vwap_copper) * 100.0, 2)
                        ELSE 0.0
                    END AS window_price_pct,
                    CASE
                        WHEN a.latest_supply > 0 AND a.latest_min_copper > 0 AND a.latest_vwap_copper > 0
                        THEN ROUND((a.latest_vwap_copper * {net_multiplier}) - a.latest_min_copper, 2)
                        ELSE 0.0
                    END AS net_flip_profit_copper,
                    CASE
                        WHEN a.latest_supply > 0 AND a.latest_min_copper > 0 AND a.latest_vwap_copper > 0
                        THEN ROUND((((a.latest_vwap_copper * {net_multiplier}) - a.latest_min_copper) / a.latest_min_copper) * 100.0, 2)
                        ELSE -100.0
                    END AS flip_margin_pct
                FROM agg a
                LEFT JOIN item_metadata m ON m.item_id = a.item_id
            )
            SELECT *
            FROM calc c
            {outer_where}
            ORDER BY {order_clause}
            LIMIT ?
        """
        params.append(limit)

        with get_conn() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    data = cached_query("top_movers", (reg, house_id, max_ts), params_key, _load)
    return JSONResponse(data)


@app.get("/api/item/{item_id}/history")
def item_history(
    item_id: int,
    house_id: int = Query(default=114),
    region: str = DEFAULT_REGION,
    market_type: str = Query(default="regular", pattern="^(regular|commodity)$"),
    limit: int = Query(default=120, ge=1, le=1000),
):
    reg = region.lower()
    max_ts = get_scope_version(reg, house_id)
    meta_info = HOUSE_META.get(house_id, {"ruleset": f"House #{house_id}", "faction": "Unknown"})
    params_key = (item_id, market_type, limit)

    def _load():
        with get_conn() as conn:
            meta = conn.execute(
                "SELECT name FROM item_metadata WHERE item_id = ?", (item_id,)
            ).fetchone()
            rows = conn.execute(
                """
                SELECT
                    observed_ts,
                    datetime(observed_ts, 'unixepoch') AS utc_time,
                    min_price_copper,
                    vwap_copper,
                    price_delta_pct,
                    supply,
                    supply_delta,
                    listings,
                    estimated_cleared_qty,
                    demand_score
                FROM market_snapshots
                WHERE region = ?
                  AND house_id = ?
                  AND market_type = ?
                  AND item_id = ?
                ORDER BY observed_ts DESC
                LIMIT ?
                """,
                (reg, house_id, market_type, item_id, limit),
            ).fetchall()

        points = [dict(r) for r in reversed(rows)]
        return {
            "house_id": house_id,
            "ah_cut_pct": 15 if house_id in BLACKWATER_HOUSE_IDS else 5,
            "server_label": f"{meta_info['ruleset']} · {meta_info['faction']}",
            "item_id": item_id,
            "item_name": meta["name"] if meta and meta["name"] else f"Item #{item_id}",
            "market_type": market_type,
            "points": points,
        }

    data = cached_query("item_history", (reg, house_id, max_ts), params_key, _load)
    return JSONResponse(data)


@app.get("/api/item/{item_id}/cross-faction")
def item_cross_faction(
    item_id: int,
    ruleset: str = Query(default="Normal"),
    region: str = DEFAULT_REGION,
    market_type: Optional[str] = Query(default=None, pattern="^(regular|commodity)$"),
):
    reg = region.lower()
    ruleset_houses = [
        (hid, meta)
        for hid, meta in HOUSE_META.items()
        if meta["ruleset"].lower() == ruleset.lower() and hid != 0
    ]
    faction_order = {"Horde": 1, "Alliance": 2, "Blackwater": 3}
    ruleset_houses.sort(key=lambda x: faction_order.get(x[1]["faction"], 9))

    version_tuple = tuple((hid, get_scope_version(reg, hid)) for hid, _ in ruleset_houses)
    params_key = (item_id, ruleset.lower(), market_type or "")

    def _load():
        with get_conn() as conn:
            meta_row = conn.execute(
                "SELECT name FROM item_metadata WHERE item_id = ?", (item_id,)
            ).fetchone()
            item_name = meta_row["name"] if meta_row and meta_row["name"] else f"Item #{item_id}"

            houses_out = []
            for hid, meta in ruleset_houses:
                params: list[Any] = [reg, hid, item_id]
                m_filter = ""
                if market_type:
                    m_filter = "AND market_type = ?"
                    params.append(market_type)

                row = conn.execute(
                    f"""
                    SELECT
                        market_type,
                        observed_ts,
                        datetime(observed_ts, 'unixepoch', 'localtime') AS local_time,
                        supply,
                        listings,
                        min_price_copper,
                        vwap_copper,
                        demand_score
                    FROM market_snapshots
                    WHERE region = ?
                      AND house_id = ?
                      AND item_id = ?
                      {m_filter}
                    ORDER BY observed_ts DESC
                    LIMIT 1
                    """,
                    params,
                ).fetchone()

                ah_cut = 15 if hid in BLACKWATER_HOUSE_IDS else 5
                if row:
                    houses_out.append(
                        {
                            "house_id": hid,
                            "ruleset": meta["ruleset"],
                            "faction": meta["faction"],
                            "ah_cut_pct": ah_cut,
                            "has_data": True,
                            "market_type": row["market_type"],
                            "observed_ts": row["observed_ts"],
                            "local_time": row["local_time"],
                            "supply": row["supply"],
                            "listings": row["listings"],
                            "min_price_copper": row["min_price_copper"],
                            "vwap_copper": row["vwap_copper"],
                            "demand_score": row["demand_score"] or 0.0,
                        }
                    )
                else:
                    houses_out.append(
                        {
                            "house_id": hid,
                            "ruleset": meta["ruleset"],
                            "faction": meta["faction"],
                            "ah_cut_pct": ah_cut,
                            "has_data": False,
                            "market_type": market_type or "regular",
                            "observed_ts": None,
                            "local_time": None,
                            "supply": 0,
                            "listings": 0,
                            "min_price_copper": 0,
                            "vwap_copper": 0.0,
                            "demand_score": 0.0,
                        }
                    )

        active_buy = [
            h for h in houses_out if h["has_data"] and h["supply"] > 0 and h["min_price_copper"] > 0
        ]
        active_sell = [h for h in houses_out if h["has_data"] and h["vwap_copper"] > 0]

        best_buy = min(active_buy, key=lambda h: h["min_price_copper"]) if active_buy else None
        best_sell = (
            max(active_sell, key=lambda h: h["vwap_copper"] * (1.0 - h["ah_cut_pct"] / 100.0))
            if active_sell
            else None
        )

        arbitrage = None
        if best_buy and best_sell:
            sell_net_copper = best_sell["vwap_copper"] * (1.0 - best_sell["ah_cut_pct"] / 100.0)
            profit_copper = round(sell_net_copper - best_buy["min_price_copper"], 2)
            roi_pct = round((profit_copper / best_buy["min_price_copper"]) * 100.0, 2)
            arbitrage = {
                "buy_faction": best_buy["faction"],
                "buy_house_id": best_buy["house_id"],
                "buy_floor_copper": best_buy["min_price_copper"],
                "sell_faction": best_sell["faction"],
                "sell_house_id": best_sell["house_id"],
                "sell_vwap_copper": best_sell["vwap_copper"],
                "sell_cut_pct": best_sell["ah_cut_pct"],
                "net_profit_copper": profit_copper,
                "roi_pct": roi_pct,
            }

        return {
            "item_id": item_id,
            "item_name": item_name,
            "ruleset": ruleset,
            "houses": houses_out,
            "arbitrage": arbitrage,
        }

    data = cached_query("cross_faction", (reg, version_tuple), params_key, _load)
    return JSONResponse(data)


@app.get("/api/activity-schedule")
def activity_schedule(
    house_id: int = Query(default=114),
    region: str = DEFAULT_REGION,
    days: int = Query(default=30, ge=1, le=90),
    market_type: Optional[str] = Query(default=None, pattern="^(regular|commodity)$"),
    item_id: Optional[int] = Query(default=None),
):
    reg = region.lower()
    max_ts = get_scope_version(reg, house_id)
    if not max_ts:
        return JSONResponse({"days": days, "cells": [], "daily_summary": []})

    params_key = (days, market_type or "", item_id)

    def _load():
        cutoff_ts = max_ts - (days * 86400)
        filters = ["region = ?", "house_id = ?", "observed_ts >= ?"]
        params: list[Any] = [reg, house_id, cutoff_ts]

        if market_type:
            filters.append("market_type = ?")
            params.append(market_type)

        if item_id is not None:
            filters.append("item_id = ?")
            params.append(item_id)

        where_clause = " AND ".join(filters)

        sql = f"""
            WITH per_poll AS (
                SELECT
                    observed_ts,
                    ((CAST(strftime('%w', observed_ts, 'unixepoch', 'localtime') AS INTEGER) + 6) % 7) AS dow,
                    CAST(strftime('%H', observed_ts, 'unixepoch', 'localtime') AS INTEGER) AS hour_local,
                    SUM(COALESCE(demand_score, 0)) AS poll_demand,
                    SUM(COALESCE(estimated_cleared_qty, 0)) AS poll_cleared,
                    SUM(supply) AS poll_supply,
                    AVG(CASE WHEN supply > 0 AND min_price_copper > 0 THEN min_price_copper END) AS avg_floor,
                    AVG(CASE WHEN supply > 0 AND vwap_copper > 0 THEN vwap_copper END) AS avg_vwap
                FROM market_snapshots
                WHERE {where_clause}
                GROUP BY observed_ts
            )
            SELECT
                dow,
                hour_local,
                COUNT(*) AS sample_polls,
                ROUND(AVG(poll_demand), 2) AS avg_demand_hr,
                ROUND(AVG(poll_cleared), 1) AS avg_cleared_units,
                ROUND(AVG(poll_supply), 0) AS avg_supply,
                ROUND(AVG(avg_floor), 1) AS avg_floor_copper,
                ROUND(AVG(avg_vwap), 1) AS avg_vwap_copper
            FROM per_poll
            GROUP BY dow, hour_local
            ORDER BY dow ASC, hour_local ASC
        """
        with get_conn() as conn:
            rows = [dict(r) for r in conn.execute(sql, params).fetchall()]

        day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        by_day: dict[int, list[dict]] = {d: [] for d in range(7)}
        for r in rows:
            by_day[r["dow"]].append(r)

        daily_summary = []
        for dow in range(7):
            slots = by_day[dow]
            if not slots:
                daily_summary.append(
                    {
                        "dow": dow,
                        "day_name": day_names[dow],
                        "samples": 0,
                        "best_buy_hour": None,
                        "best_sell_hour": None,
                        "peak_demand_hr": 0.0,
                        "avg_vwap_copper": 0.0,
                        "avg_supply": 0,
                    }
                )
                continue

            priced_slots = [s for s in slots if (s["avg_floor_copper"] or 0) > 0]
            if priced_slots:
                buy_slot = min(
                    priced_slots,
                    key=lambda s: (
                        s["avg_floor_copper"],
                        s["avg_vwap_copper"] or 1e18,
                        -(s["avg_supply"] or 0),
                    ),
                )
            else:
                buy_slot = max(slots, key=lambda s: s["avg_supply"] or 0)

            sell_slot = max(
                slots,
                key=lambda s: (s["avg_demand_hr"] or 0.0, s["avg_vwap_copper"] or 0.0),
            )

            avg_vwap = sum((s["avg_vwap_copper"] or 0) for s in slots) / len(slots)
            avg_sup = int(round(sum((s["avg_supply"] or 0) for s in slots) / len(slots)))

            daily_summary.append(
                {
                    "dow": dow,
                    "day_name": day_names[dow],
                    "samples": sum(s["sample_polls"] for s in slots),
                    "best_buy_hour": buy_slot["hour_local"],
                    "best_buy_floor_copper": buy_slot["avg_floor_copper"],
                    "best_buy_supply": int(buy_slot["avg_supply"] or 0),
                    "best_sell_hour": sell_slot["hour_local"],
                    "best_sell_vwap_copper": sell_slot["avg_vwap_copper"],
                    "peak_demand_hr": sell_slot["avg_demand_hr"],
                    "avg_vwap_copper": round(avg_vwap, 1),
                    "avg_supply": avg_sup,
                }
            )

        return {
            "days": days,
            "item_id": item_id,
            "cells": rows,
            "daily_summary": daily_summary,
        }

    data = cached_query("activity_schedule", (reg, house_id, max_ts), params_key, _load)
    return JSONResponse(data)


@app.get("/", response_class=HTMLResponse)
def dashboard_ui():
    return FileResponse(STATIC_DIR / "index.html")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)