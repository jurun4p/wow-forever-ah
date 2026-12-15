import sqlite3

conn = sqlite3.connect("forever_market.db")

thorium = conn.execute(
    """
    SELECT m.item_id, m.name, COUNT(s.id)
    FROM item_metadata m
    LEFT JOIN market_snapshots s ON s.item_id = m.item_id
    WHERE LOWER(m.name) LIKE '%thorium%'
    GROUP BY m.item_id, m.name
    """
).fetchall()
print("Existing Thorium matches:", thorium)

missing = [
    r[0]
    for r in conn.execute(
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
]

with open("missing_ids.lua", "w", encoding="utf-8") as f:
    f.write("ForeverMissingItemIDs = {\n")
    for iid in missing:
        f.write(f"    {iid},\n")
    f.write("}\n")

print(f"Exported {len(missing)} unresolved IDs to missing_ids.lua")
conn.close()