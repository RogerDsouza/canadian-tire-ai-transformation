import os
import sqlite3
import pandas as pd

DB_PATH = "data/ct_ops.db"
OUT_DIR = "outputs"
os.makedirs(OUT_DIR, exist_ok=True)

def run_sql_file(conn, path: str):
    with open(path, "r", encoding="utf-8") as f:
        sql = f.read()
    statements = [s.strip() for s in sql.split(";") if s.strip()]
    dfs = []
    for stmt in statements:
        df = pd.read_sql_query(stmt, conn)
        dfs.append(df)
    return dfs

with sqlite3.connect(DB_PATH) as conn:
    waste_results = run_sql_file(conn, "sql/01_process_waste.sql")
    churn_results = run_sql_file(conn, "sql/02_churn_segments.sql")

print("\n=== PROCESS WASTE RESULTS ===\n")
for df in waste_results:
    print(df.head(), "\n")

print("\n=== CHURN SEGMENTATION RESULTS ===\n")
print(churn_results[0].head(15))