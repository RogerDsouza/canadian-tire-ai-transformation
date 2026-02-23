import pandas as pd
import numpy as np

# Base case numbers from previous model
annual_revenue = 2_800_000_000
gross_margin = 0.33

one_time_build = 420_000
annual_run = 260_000
change_mgmt = 110_000

ops_savings_y3 = 112603
support_savings_y3 = 56303

# Retention uplift scenarios
scenarios = {
    "Conservative (0.05%)": 0.0005,
    "Base (0.25%)": 0.0025,
    "Aggressive (0.50%)": 0.0050
}

results = []

for name, retention in scenarios.items():
    gp_uplift = annual_revenue * retention * gross_margin
    annual_benefit = gp_uplift + ops_savings_y3 + support_savings_y3

    total_investment = one_time_build + change_mgmt + (annual_run * 3)
    cumulative_benefit = annual_benefit * 3

    roi = (cumulative_benefit - total_investment) / total_investment

    payback_years = total_investment / annual_benefit
    payback_months = payback_years * 12

    results.append({
        "Scenario": name,
        "Annual Benefit (CAD)": round(annual_benefit, 0),
        "3-Year Cumulative Benefit (CAD)": round(cumulative_benefit, 0),
        "Total Investment (CAD)": total_investment,
        "ROI %": round(roi * 100, 1),
        "Payback (Months)": round(payback_months, 1)
    })

df = pd.DataFrame(results)

print("\n=== Scenario + ROI Analysis ===\n")
print(df)

df.to_csv("outputs/scenario_roi_analysis.csv", index=False)