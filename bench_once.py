import time
import forever_ah_fetcher as f

t0 = time.perf_counter()
conn = f.init_db(f.DB_PATH)
print(f"1. init_db: {time.perf_counter() - t0:.2f}s", flush=True)

t1 = time.perf_counter()
tok = f.get_access_token(f.CLIENT_ID, f.CLIENT_SECRET)
print(f"2. oauth: {time.perf_counter() - t1:.2f}s", flush=True)

t2 = time.perf_counter()
snap = f.fetch_forever_market(f.REGION, f.RULESET_ID, tok)
print(f"3. blizzard_ah_fetch: {time.perf_counter() - t2:.2f}s houses={len(snap['houses_data'])}", flush=True)

t3 = time.perf_counter()
n = f.save_snapshot_to_db(conn, snap)
print(f"4. turso_save: {time.perf_counter() - t3:.2f}s rows={n}", flush=True)

t4 = time.perf_counter()
named = f.sync_missing_item_names(conn, f.REGION, tok, batch_limit=50)
print(f"5. item_name_sync: {time.perf_counter() - t4:.2f}s named={named}", flush=True)

conn.close()