"""Generate a synthetic telecom customer dataset (5,000 subscribers).

The data is simulated so the project can be shared publicly without
exposing any real customer information. Churn probability is driven by
realistic factors: contract type, tenure, monthly charges, support calls
and network quality.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
N = 5000
OUT = Path(__file__).resolve().parents[1] / "data" / "telecom_customers.csv"


def main() -> None:
    regions = ["Islamabad", "Lahore", "Karachi", "Peshawar", "Quetta", "Multan"]
    contract = RNG.choice(["Prepaid", "Postpaid Monthly", "Postpaid 12-Month"], N, p=[0.55, 0.30, 0.15])
    plan = RNG.choice(["Basic", "Standard", "Premium"], N, p=[0.45, 0.38, 0.17])
    tenure = RNG.integers(1, 73, N)
    base = {"Basic": 800, "Standard": 1500, "Premium": 2800}
    monthly = np.array([base[p] for p in plan]) * RNG.normal(1, 0.12, N)
    data_gb = np.clip(RNG.gamma(2.2, 6, N) * np.where(plan == "Premium", 2.0, 1.0), 0.2, None)
    support_calls = RNG.poisson(1.3, N)
    drop_rate = np.clip(RNG.beta(2, 40, N) * 100, 0, 30)  # % of calls dropped
    has_bundle = RNG.random(N) < 0.35

    logit = (
        -1.4
        + np.select([contract == "Prepaid", contract == "Postpaid Monthly"], [0.9, 0.3], -1.0)
        - 0.035 * tenure
        + 0.00025 * (monthly - 1500)
        + 0.38 * support_calls
        + 0.11 * drop_rate
        - 0.6 * has_bundle
    )
    churn = RNG.random(N) < 1 / (1 + np.exp(-logit))

    df = pd.DataFrame(
        {
            "customer_id": [f"CUST{100000 + i}" for i in range(N)],
            "region": RNG.choice(regions, N, p=[0.14, 0.24, 0.30, 0.12, 0.08, 0.12]),
            "contract_type": contract,
            "plan": plan,
            "tenure_months": tenure,
            "monthly_charges_pkr": monthly.round(0),
            "data_usage_gb": data_gb.round(1),
            "support_calls_90d": support_calls,
            "call_drop_rate_pct": drop_rate.round(2),
            "has_bundle": has_bundle,
            "churned": churn,
        }
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Wrote {len(df):,} rows to {OUT}")


if __name__ == "__main__":
    main()
