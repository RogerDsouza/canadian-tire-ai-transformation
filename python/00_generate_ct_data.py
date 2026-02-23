from __future__ import annotations
import os
import numpy as np
import pandas as pd
from faker import Faker

"""
Synthetic dataset modeled for a Canadian Tire-like retailer (illustrative only).
No real / internal Canadian Tire data is used.

Entities:
- customers
- orders (retail purchases, store + online)
- payments (reconciliation noise: missing refs, mismatches, manual entry)
- reconciliation_events (minutes spent by Ops/Finance teams)
- support_tickets (CX friction -> churn risk signal)
"""

fake = Faker("en_CA")
rng = np.random.default_rng(42)

OUT_DIR = "data"
os.makedirs(OUT_DIR, exist_ok=True)

# Scale (keep manageable for your laptop; you can increase later)
N_CUSTOMERS = 12000
N_ORDERS = 85000
N_PAYMENTS = 88000

# ---- Customers ----
customers = pd.DataFrame({
    "customer_id": np.arange(1, N_CUSTOMERS + 1),
    "join_date": pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 730, size=N_CUSTOMERS), unit="D"),
    "region": rng.choice(["BC", "ON", "AB", "QC", "MB", "NS"], size=N_CUSTOMERS, p=[0.22, 0.36, 0.15, 0.12, 0.07, 0.08]),
    "segment": rng.choice(["Value", "Core", "Premium", "SMB"], size=N_CUSTOMERS, p=[0.35, 0.45, 0.15, 0.05]),
    "triangle_member": (rng.random(N_CUSTOMERS) < 0.62).astype(int),
})

# baseline churn risk differs by segment
segment_churn = {"Value": 0.24, "Core": 0.15, "Premium": 0.08, "SMB": 0.11}
customers["base_churn_prob"] = customers["segment"].map(segment_churn)

# ---- Orders ----
order_dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, size=N_ORDERS), unit="D")
order_customer_ids = rng.integers(1, N_CUSTOMERS + 1, size=N_ORDERS)

channel = rng.choice(["InStore", "Online"], size=N_ORDERS, p=[0.72, 0.28])
product_category = rng.choice(
    ["Automotive", "Tools", "Home", "Seasonal", "Outdoor", "Sports"],
    size=N_ORDERS,
    p=[0.22, 0.18, 0.20, 0.15, 0.15, 0.10]
)
store_region = rng.choice(["BC", "ON", "AB", "QC"], size=N_ORDERS, p=[0.25, 0.40, 0.20, 0.15])

# Category drives basket size (Automotive generally higher)
cat_amount = {
    "Automotive": (4.05, 0.55),
    "Tools": (3.75, 0.55),
    "Home": (3.60, 0.50),
    "Seasonal": (3.85, 0.60),
    "Outdoor": (3.70, 0.55),
    "Sports": (3.50, 0.50),
}

amounts = []
for c in product_category:
    mu, sigma = cat_amount[c]
    amounts.append(rng.lognormal(mu, sigma))
order_amount = np.round(np.array(amounts), 2)

orders = pd.DataFrame({
    "order_id": np.arange(1, N_ORDERS + 1),
    "customer_id": order_customer_ids,
    "order_date": order_dates,
    "store_region": store_region,
    "channel": channel,
    "product_category": product_category,
    "order_amount": order_amount,
})

# ---- Payments (introduce “process waste” noise) ----
payment_order_ids = rng.choice(orders["order_id"], size=N_PAYMENTS, replace=True)

payment_method = rng.choice(
    ["CT_Mastercard", "Visa", "Interac", "ApplePay"],
    size=N_PAYMENTS,
    p=[0.35, 0.35, 0.20, 0.10]
)

provider = rng.choice(["Moneris", "Stripe", "Adyen"], size=N_PAYMENTS, p=[0.45, 0.35, 0.20])

order_amount_map = orders.set_index("order_id")["order_amount"].to_dict()
base_amounts = np.array([order_amount_map.get(int(oid), float(rng.lognormal(3.7, 0.55))) for oid in payment_order_ids])

# mismatches ~6%
mismatch_mask = rng.random(N_PAYMENTS) < 0.06
base_amounts[mismatch_mask] = np.round(base_amounts[mismatch_mask] * rng.uniform(0.85, 1.15, mismatch_mask.sum()), 2)

# missing order reference ~2%
missing_ref_mask = rng.random(N_PAYMENTS) < 0.02
payment_order_ids = payment_order_ids.astype("float")
payment_order_ids[missing_ref_mask] = np.nan

# manual entry flags ~12%
manual_entry = (rng.random(N_PAYMENTS) < 0.12).astype(int)

payments = pd.DataFrame({
    "payment_id": np.arange(1, N_PAYMENTS + 1),
    "order_id": payment_order_ids,
    "payment_date": pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, size=N_PAYMENTS), unit="D"),
    "payment_amount": np.round(base_amounts, 2),
    "payment_method": payment_method,
    "provider": provider,
    "manual_entry_flag": manual_entry,
})

# ---- Reconciliation events (rework minutes) ----
recon_rows = []
event_id = 1

sample = payments.sample(52000, random_state=42)
for _, p in sample.iterrows():
    # manual entry => more likely reconciliation rework
    base_p = 0.18 + 0.18 * int(p["manual_entry_flag"])
    k = rng.integers(0, 4) if rng.random() < base_p else 0
    for _ in range(k):
        recon_rows.append({
            "recon_event_id": event_id,
            "payment_id": int(p["payment_id"]),
            "event_type": rng.choice(["Mismatch", "MissingRef", "DuplicateSuspected", "Chargeback"]),
            "handled_by": rng.choice(["OpsTeam", "FinanceTeam", "StoreTeam"], p=[0.50, 0.35, 0.15]),
            "minutes_spent": int(rng.integers(6, 45)),
        })
        event_id += 1

recon = pd.DataFrame(recon_rows)

# ---- Support tickets (CX friction) ----
tickets_n = 24000
tickets = pd.DataFrame({
    "ticket_id": np.arange(1, tickets_n + 1),
    "customer_id": rng.integers(1, N_CUSTOMERS + 1, size=tickets_n),
    "created_date": pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 365, size=tickets_n), unit="D"),
    "category": rng.choice(["Refund", "Delivery", "Payment", "Account", "Product", "Warranty"], size=tickets_n,
                           p=[0.20, 0.22, 0.20, 0.15, 0.13, 0.10]),
    "first_contact_resolution": (rng.random(tickets_n) < 0.62).astype(int),
    "handle_minutes": rng.integers(4, 38, size=tickets_n),
})

# ---- Save CSVs ----
customers.to_csv(f"{OUT_DIR}/customers.csv", index=False)
orders.to_csv(f"{OUT_DIR}/orders.csv", index=False)
payments.to_csv(f"{OUT_DIR}/payments.csv", index=False)
recon.to_csv(f"{OUT_DIR}/reconciliation_events.csv", index=False)
tickets.to_csv(f"{OUT_DIR}/support_tickets.csv", index=False)

print("✅ Generated Canadian Tire-like synthetic dataset in /data")
print("Files: customers.csv, orders.csv, payments.csv, reconciliation_events.csv, support_tickets.csv")