import sqlite3
import time

DB_PATH = "dw_kitabxana_2026201120.db"
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

def run_file(path, limit=10):
    print(f"\n================ {path} ================")
    with open(path, "r", encoding="utf-8-sig") as f:
        sql = f.read()
    # 05f faylında birdən çox ifadə var
    if "05f" in path:
        stmts = [s.strip() for s in sql.split(";") if s.strip() and not all(l.strip().startswith("--") for l in s.strip().splitlines())]
        for st in stmts:
            print("--- SQL ---")
            print(st)
            t0 = time.perf_counter()
            cur.execute(st)
            rows = cur.fetchall()
            dt = (time.perf_counter() - t0) * 1000
            if rows:
                for r in rows[:limit]:
                    print(r)
            print(f"Elapsed: {dt:.3f} ms")
        return

    t0 = time.perf_counter()
    cur.execute(sql)
    rows = cur.fetchall()
    dt = (time.perf_counter() - t0) * 1000
    cols = [d[0] for d in cur.description] if cur.description else []
    print("Columns:", cols)
    for r in rows[:limit]:
        print(r)
    print(f"Total rows: {len(rows)} | Elapsed: {dt:.3f} ms")

for fpath in [
    "queries/04_scd2_top_person.sql",
    "queries/05a_monthly_branch_cte.sql",
    "queries/05b_monthly_top3_items.sql",
    "queries/05c_branch_mom_growth_lag.sql",
    "queries/05d_unused_items_antijoin.sql",
    "queries/05e_branch_rev_scd2_vs_scd1.sql",
    "queries/05f_explain_before_after_index.sql",
]:
    run_file(fpath, limit=8)

conn.close()
