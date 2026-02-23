import os
import sqlite3
import pandas as pd

DB_PATH = "data/ct_ops.db"
OUT_DIR = "outputs"
os.makedirs(OUT_DIR, exist_ok=True)

with sqlite3.connect(DB_PATH) as conn:
    payments = pd.read_sql_query("SELECT COUNT(*) AS n, SUM(manual_entry_flag) AS manual_n FROM payments", conn)
    missing_refs = pd.read_sql_query("SELECT COUNT(*) AS n FROM payments WHERE order_id IS NULL", conn)
    recon = pd.read_sql_query("SELECT SUM(minutes_spent) AS total_minutes FROM reconciliation_events", conn)
    tickets = pd.read_sql_query("SELECT COUNT(*) AS n, SUM(handle_minutes) AS total_minutes FROM support_tickets", conn)

n_payments = int(payments.loc[0, "n"])
manual_n = int(payments.loc[0, "manual_n"])
missing_n = int(missing_refs.loc[0, "n"])
recon_minutes = float(recon.loc[0, "total_minutes"] or 0.0)
ticket_minutes = float(tickets.loc[0, "total_minutes"] or 0.0)

# === Assumptions (Illustrative Canadian Tire regional unit) ===
cost_per_hour_ops = 42.0
cost_per_hour_support = 38.0

minutes_per_manual_payment = 6.5
minutes_per_missing_ref_case = 18.0

# AI impact assumptions
ai_reduction_manual_recon = 0.40
ai_reduction_missing_refs = 0.55
ai_reduction_recon_events = 0.30
ai_reduction_support_time = 0.18

annual_revenue = 2_800_000_000
gross_margin = 0.33
retention_uplift = 0.0025  # +0.25%

one_time_build = 420_000
annual_run = 260_000
change_mgmt = 110_000

ramp = {1: 0.60, 2: 0.85, 3: 1.00}

# === Baseline workload ===
baseline_manual_hours = (manual_n * minutes_per_manual_payment) / 60.0
baseline_missing_hours = (missing_n * minutes_per_missing_ref_case) / 60.0
baseline_recon_hours = recon_minutes / 60.0
baseline_support_hours = ticket_minutes / 60.0

baseline_ops_cost = (baseline_manual_hours + baseline_missing_hours + baseline_recon_hours) * cost_per_hour_ops
baseline_support_cost = baseline_support_hours * cost_per_hour_support

def year_row(y: int):
    r = ramp[y]

    ops_savings = (
        (baseline_manual_hours * ai_reduction_manual_recon) +
        (baseline_missing_hours * ai_reduction_missing_refs) +
        (baseline_recon_hours * ai_reduction_recon_events)
    ) * cost_per_hour_ops * r

    support_savings = (baseline_support_hours * ai_reduction_support_time) * cost_per_hour_support * r

    gp_uplift = (annual_revenue * retention_uplift * r) * gross_margin

    ai_cost = annual_run + (one_time_build + change_mgmt if y == 1 else 0)

    net_impact = ops_savings + support_savings + gp_uplift - ai_cost

    return {
        "year": y,
        "ops_savings_CAD": round(ops_savings, 0),
        "support_savings_CAD": round(support_savings, 0),
        "gross_profit_uplift_CAD": round(gp_uplift, 0),
        "ai_cost_CAD": round(ai_cost, 0),
        "net_impact_CAD": round(net_impact, 0),
    }

pnl = pd.DataFrame([year_row(1), year_row(2), year_row(3)])

context = pd.DataFrame([{
    "baseline_payments": n_payments,
    "baseline_manual_payments": manual_n,
    "baseline_missing_order_refs": missing_n,
    "baseline_recon_minutes": int(recon_minutes),
    "baseline_support_minutes": int(ticket_minutes),
    "baseline_ops_cost_est_CAD": round(baseline_ops_cost, 0),
    "baseline_support_cost_est_CAD": round(baseline_support_cost, 0),
}])

pnl.to_csv(os.path.join(OUT_DIR, "pnl_3yr_ai_impact.csv"), index=False)
context.to_csv(os.path.join(OUT_DIR, "baseline_context.csv"), index=False)

print("\n=== 3-Year AI Impact Model (CAD) ===\n")
print(pnl.to_string(index=False))

print("\n=== Baseline Operational Context ===\n")
print(context.to_string(index=False))

print("\nFiles saved in /outputs")