"""Telecom churn analysis: KPIs, churn drivers, and a churn-risk model.

Run:  python src/generate_data.py && python src/analysis.py
Outputs: charts in images/, summary tables in data/, findings in the console.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, classification_report
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "telecom_customers.csv"
IMG = ROOT / "images"
IMG.mkdir(exist_ok=True)

BLUE, RED, GREY = "#2563eb", "#dc2626", "#6b7280"
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})


def churn_rate(df: pd.DataFrame, col: str) -> pd.DataFrame:
    out = df.groupby(col, observed=True).agg(customers=("customer_id", "count"), churn_rate=("churned", "mean"))
    out["churn_rate"] = (out["churn_rate"] * 100).round(1)
    return out


def bar(series: pd.Series, title: str, fname: str, xlabel: str = "") -> None:
    fig, ax = plt.subplots(figsize=(7, 4))
    bars = ax.bar(series.index.astype(str), series.values, color=BLUE)
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_ylabel("Churn rate (%)")
    ax.set_xlabel(xlabel)
    fig.tight_layout()
    fig.savefig(IMG / fname)
    plt.close(fig)


def main() -> None:
    df = pd.read_csv(DATA)

    # ---- KPIs ---------------------------------------------------------
    total = len(df)
    churned = df["churned"].sum()
    revenue_lost = df.loc[df["churned"], "monthly_charges_pkr"].sum()
    print("=== KPI SUMMARY ===")
    print(f"Customers:             {total:,}")
    print(f"Churn rate:            {churned / total:.1%}")
    print(f"Avg tenure (months):   {df['tenure_months'].mean():.1f}")
    print(f"Monthly revenue lost:  PKR {revenue_lost:,.0f}")

    # ---- Churn drivers -------------------------------------------------
    df["tenure_band"] = pd.cut(df["tenure_months"], [0, 6, 12, 24, 48, 72],
                               labels=["0-6", "7-12", "13-24", "25-48", "49-72"])
    df["support_band"] = pd.cut(df["support_calls_90d"], [-1, 0, 1, 2, 3, 100],
                                labels=["0", "1", "2", "3", "4+"])

    by_contract = churn_rate(df, "contract_type").sort_values("churn_rate", ascending=False)
    by_tenure = churn_rate(df, "tenure_band")
    by_support = churn_rate(df, "support_band")
    by_region = churn_rate(df, "region").sort_values("churn_rate", ascending=False)
    by_bundle = churn_rate(df, "has_bundle")

    for name, t in [("contract", by_contract), ("tenure", by_tenure), ("support calls", by_support),
                    ("region", by_region), ("bundle", by_bundle)]:
        print(f"\n--- Churn by {name} ---\n{t}")

    by_region.to_csv(ROOT / "data" / "churn_by_region.csv")

    bar(by_contract["churn_rate"], "Churn rate by contract type", "churn_by_contract.png")
    bar(by_tenure["churn_rate"], "Churn falls sharply after the first year", "churn_by_tenure.png", "Tenure (months)")
    bar(by_support["churn_rate"], "More support calls → higher churn", "churn_by_support_calls.png",
        "Support calls in last 90 days")

    # ---- Churn-risk model ----------------------------------------------
    features = pd.get_dummies(
        df[["contract_type", "plan", "tenure_months", "monthly_charges_pkr", "data_usage_gb",
            "support_calls_90d", "call_drop_rate_pct", "has_bundle"]],
        columns=["contract_type", "plan"], drop_first=True,
    ).astype(float)
    X_train, X_test, y_train, y_test = train_test_split(features, df["churned"], test_size=0.25,
                                                        random_state=42, stratify=df["churned"])
    means, stds = X_train.mean(), X_train.std()
    model = LogisticRegression(max_iter=1000).fit((X_train - means) / stds, y_train)
    proba = model.predict_proba((X_test - means) / stds)[:, 1]
    print(f"\n=== MODEL ===\nROC-AUC: {roc_auc_score(y_test, proba):.3f}")
    print(classification_report(y_test, proba > 0.5, digits=3))

    coefs = pd.Series(model.coef_[0], index=features.columns).sort_values()
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.barh(coefs.index, coefs.values, color=[RED if v > 0 else BLUE for v in coefs.values])
    ax.axvline(0, color=GREY, lw=0.8)
    ax.set_title("Churn drivers (standardised coefficients)", loc="left", fontweight="bold")
    ax.set_xlabel("← lowers churn      raises churn →")
    fig.tight_layout()
    fig.savefig(IMG / "churn_drivers.png")
    plt.close(fig)

    # Score all customers and export the high-risk retention list
    df["churn_risk"] = model.predict_proba((features - means) / stds)[:, 1].round(3)
    at_risk = df[~df["churned"]].sort_values("churn_risk", ascending=False).head(250)
    at_risk[["customer_id", "region", "contract_type", "plan", "tenure_months",
             "monthly_charges_pkr", "churn_risk"]].to_csv(ROOT / "data" / "retention_target_list.csv", index=False)
    print(f"Exported top {len(at_risk)} at-risk active customers to data/retention_target_list.csv")


if __name__ == "__main__":
    main()
