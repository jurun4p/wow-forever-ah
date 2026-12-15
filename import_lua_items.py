import re
import sqlite3
import time

LUA_SAVEDVARS = r"D:\ProgramFiles\Game\World of Warcraft\_forever_\WTF\Account\994329815#1\SavedVariables\ForeverItemResolver.lua"
DB_PATH = r"D:\Project\AhStock\forever_market.db"

with open(LUA_SAVEDVARS, "r", encoding="utf-8") as f:
    text = f.read()

pairs_found = re.findall(r'\[(\d+)\]\s*=\s*"((?:[^"\\]|\\.)*)"', text)

conn = sqlite3.connect(DB_PATH)
now_ts = int(time.time())
rows = [(int(iid), name.replace('\\"', '"'), now_ts) for iid, name in pairs_found]

conn.executemany(
    """
    INSERT INTO item_metadata (item_id, name, updated_ts)
    VALUES (?, ?, ?)
    ON CONFLICT(item_id) DO UPDATE SET
        name = excluded.name,
        updated_ts = excluded.updated_ts
    """,
    rows,
)
conn.commit()
conn.close()

print(f"Imported {len(rows)} resolved item names into {DB_PATH}!")