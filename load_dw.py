from datetime import timedelta
import pandas as pd
from sqlalchemy import create_engine, event, text

SID = "2026201120"
DOM = "kitabxana"
DB_PATH = f"dw_{DOM}_{SID}.db"
DB_URL = f"sqlite:///{DB_PATH}"

def load_warehouse():
    engine = create_engine(DB_URL)

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()

    with open("schema.sql", "r", encoding="utf-8-sig") as f:
        ddl_sql = f.read()

    people_df = pd.read_csv(f"{DOM}_people_{SID}.csv")
    items_df = pd.read_csv(f"{DOM}_items_{SID}.csv")
    events_df = pd.read_csv(f"{DOM}_events_{SID}.csv")
    changes_df = pd.read_csv(f"{DOM}_changes_{SID}.csv")

    events_df["event_date_dt"] = pd.to_datetime(events_df["event_date"]).dt.date
    changes_df["changed_at_dt"] = pd.to_datetime(changes_df["changed_at"]).dt.date

    min_date = min(events_df["event_date_dt"].min(), changes_df["changed_at_dt"].min())
    max_date = max(events_df["event_date_dt"].max(), changes_df["changed_at_dt"].max())

    # dim_date yaratmaq
    all_dates = []
    cur = min_date
    while cur <= max_date:
        all_dates.append({
            "date_key": int(cur.strftime("%Y%m%d")),
            "full_date": cur.isoformat(),
            "year": int(cur.year),
            "month": int(cur.month),
            "day": int(cur.day)
        })
        cur += timedelta(days=1)
    dim_date_df = pd.DataFrame(all_dates)

    # dim_branch yaratmaq
    branches = sorted(
        set(people_df["branch"]).union(set(events_df["branch"])).union(set(changes_df["new_branch"]))
    )
    dim_branch_df = pd.DataFrame([
        {"branch_key": idx + 1, "branch_name": b} for idx, b in enumerate(branches)
    ])

    # dim_item yaratmaq
    dim_item_df = pd.DataFrame({
        "item_key": items_df["item_id"],
        "item_id": items_df["item_id"],
        "title": items_df["title"],
        "category": items_df["category"],
        "price": items_df["price"]
    })

    # dim_person — SCD Tip 2
    scd_rows = []
    person_key_counter = 1

    for _, p in people_df.sort_values("person_id").iterrows():
        pid = int(p["person_id"])
        p_changes = changes_df[changes_df["person_id"] == pid].sort_values("changed_at_dt")

        cur_branch = p["branch"]
        cur_plan = p["plan"]
        cur_start = min_date

        for _, ch in p_changes.iterrows():
            ch_date = ch["changed_at_dt"]
            if ch_date <= cur_start:
                cur_branch = ch["new_branch"]
                cur_plan = ch["new_plan"]
                continue

            scd_rows.append({
                "person_key": person_key_counter,
                "person_id": pid,
                "name": p["name"],
                "branch": cur_branch,
                "plan": cur_plan,
                "effective_from": cur_start.isoformat(),
                "effective_to": (ch_date - timedelta(days=1)).isoformat(),
                "is_current": 0
            })
            person_key_counter += 1
            cur_branch = ch["new_branch"]
            cur_plan = ch["new_plan"]
            cur_start = ch_date

        scd_rows.append({
            "person_key": person_key_counter,
            "person_id": pid,
            "name": p["name"],
            "branch": cur_branch,
            "plan": cur_plan,
            "effective_from": cur_start.isoformat(),
            "effective_to": None,
            "is_current": 1
        })
        person_key_counter += 1

    dim_person_df = pd.DataFrame(scd_rows)

    price_map = dict(zip(dim_item_df["item_id"], dim_item_df["price"]))
    branch_map = dict(zip(dim_branch_df["branch_name"], dim_branch_df["branch_key"]))

    person_lookup = {}
    for _, r in dim_person_df.iterrows():
        person_lookup.setdefault(int(r["person_id"]), []).append(r)

    def resolve_person_key(pid, ev_date):
        ev_iso = ev_date.isoformat()
        for r in person_lookup.get(int(pid), []):
            eff_from = r["effective_from"]
            eff_to = r["effective_to"]
            if eff_from <= ev_iso and (eff_to is None or ev_iso <= eff_to):
                return int(r["person_key"])
        return int(person_lookup[int(pid)][-1]["person_key"])

    fact_rows = []
    for _, ev in events_df.iterrows():
        ev_date = ev["event_date_dt"]
        qty = int(ev["quantity"])
        unit_price = float(price_map[int(ev["item_id"])])
        fact_rows.append({
            "event_id": int(ev["event_id"]),
            "person_key": resolve_person_key(ev["person_id"], ev_date),
            "item_key": int(ev["item_id"]),
            "branch_key": int(branch_map[ev["branch"]]),
            "date_key": int(ev_date.strftime("%Y%m%d")),
            "event_date": ev_date.isoformat(),
            "quantity": qty,
            "line_amount": round(qty * unit_price, 2)
        })
    fact_events_df = pd.DataFrame(fact_rows)

    with engine.begin() as conn:
        for stmt in [s.strip() for s in ddl_sql.split(";") if s.strip()]:
            conn.execute(text(stmt))

        conn.execute(text("DELETE FROM fact_events"))
        conn.execute(text("DELETE FROM dim_person"))
        conn.execute(text("DELETE FROM dim_item"))
        conn.execute(text("DELETE FROM dim_branch"))
        conn.execute(text("DELETE FROM dim_date"))

        conn.execute(
            text("INSERT INTO dim_date (date_key, full_date, year, month, day) VALUES (:date_key, :full_date, :year, :month, :day)"),
            dim_date_df.to_dict(orient="records")
        )
        conn.execute(
            text("INSERT INTO dim_branch (branch_key, branch_name) VALUES (:branch_key, :branch_name)"),
            dim_branch_df.to_dict(orient="records")
        )
        conn.execute(
            text("INSERT INTO dim_item (item_key, item_id, title, category, price) VALUES (:item_key, :item_id, :title, :category, :price)"),
            dim_item_df.to_dict(orient="records")
        )
        conn.execute(
            text("""
                INSERT INTO dim_person
                (person_key, person_id, name, branch, plan, effective_from, effective_to, is_current)
                VALUES (:person_key, :person_id, :name, :branch, :plan, :effective_from, :effective_to, :is_current)
            """),
            dim_person_df.to_dict(orient="records")
        )
        conn.execute(
            text("""
                INSERT INTO fact_events
                (event_id, person_key, item_key, branch_key, date_key, event_date, quantity, line_amount)
                VALUES (:event_id, :person_key, :item_key, :branch_key, :date_key, :event_date, :quantity, :line_amount)
            """),
            fact_events_df.to_dict(orient="records")
        )

        print("=== ROW COUNTS ===")
        for tbl in ["dim_date", "dim_branch", "dim_item", "dim_person", "fact_events"]:
            cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar()
            print(f"{tbl}: {cnt}")

if __name__ == "__main__":
    load_warehouse()

