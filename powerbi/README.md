# Power BI Dashboard: Telecom Customer Churn

![Telecom churn dashboard](telecom_dashboard.png)

**File:** `telecom_churn_dashboard.pbix` (open in Power BI Desktop)
**Data source:** `telecom_churn_pbi.csv`, loaded straight from this repo's raw GitHub URL, so the report refreshes without local files.

## What's on the page

| Visual | Purpose |
|---|---|
| KPI cards | Total customers, churn rate, monthly revenue lost, high-risk active customers, average tenure |
| Churn rate by contract type | Shows that prepaid churns at about 4× the rate of 12-month contracts |
| Churn rate by tenure band | Shows the first-year danger zone |
| Customers by risk band (donut) | Low / Medium / High churn-risk segments from the Python model |
| Churn rate by region | Regional comparison |
| Slicers: plan, contract type | Interactive filtering of every visual |

## DAX measures

```DAX
Total Customers      = COUNTROWS(telecom_churn_pbi)
Churned Customers    = SUM(telecom_churn_pbi[churned_flag])
Churn Rate           = DIVIDE([Churned Customers], [Total Customers])
Monthly Revenue Lost = CALCULATE(SUM(telecom_churn_pbi[monthly_charges_pkr]),
                                 telecom_churn_pbi[churned_flag] = 1)
Avg Tenure Months    = AVERAGE(telecom_churn_pbi[tenure_months])
High Risk Active Customers =
    CALCULATE([Total Customers],
              telecom_churn_pbi[risk_band] = "High",
              telecom_churn_pbi[churned_flag] = 0)
```

## Data prep (Python → Power BI)

`telecom_churn_pbi.csv` is the customer table enriched in Python with:
- `tenure_band`: tenure bucketed into 0-6, 7-12, 13-24, 25-48 and 49-72 months
- `churn_risk_pct` and `risk_band`: logistic-regression churn probability, bucketed into Low (<20%), Medium (20–40%) and High (>40%)
- `churn_status` and `churned_flag`: label and 0/1 flag used by the measures
