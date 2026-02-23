import os
import pandas as pd
from sqlalchemy import create_engine

DB_PATH = "data/ct_ops.db"
DATA_DIR = "data"

engine = create_engine(f"sqlite:///{DB_PATH}")

tables = {
    "customers": "customers.csv",
    "orders": "orders.csv",
    "payments": "payments.csv",
    "reconciliation_events": "reconciliation_events.csv",
    "support_tickets": "support_tickets.csv",
}

for table, fname in tables.items():
    path = os.path.join(DATA_DIR, fname)
    df = pd.read_csv(path)
    df.to_sql(table, engine, if_exists="replace", index=False)
    print(f"✅ Loaded {table}: {len(df):,} rows")

print(f"\n✅ SQLite DB ready: {DB_PATH}")