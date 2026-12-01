# 📡 Telecom Customer Churn Analysis

**Why are subscribers leaving, and who should the retention team call first?**

This project analyses 5,000 mobile subscribers to find what drives churn. It then builds a churn-risk model that produces a ranked call list for the retention team. It's based on the kind of KPI reporting I did in telecom operations at Ufone and e& (PTCL/Ufone Group).

> The dataset is **synthetic**. It was generated with realistic churn behaviour so that no real customer data is exposed. See `src/generate_data.py`.

## Key results

| KPI | Value |
|---|---|
| Customers analysed | 5,000 |
| Overall churn rate | **24.3%** |
| Monthly revenue lost to churn | **PKR 1.78M** |
| Model ROC-AUC | 0.75 |

## 📊 Power BI dashboard

![Power BI dashboard](powerbi/telecom_dashboard.png)

An interactive Power BI report with KPI cards, churn by contract, tenure, region and risk band, and slicers. It connects directly to the CSV in this repo. The `.pbix` file, DAX measures and build notes are in [`powerbi/`](powerbi/).

## Insights

1. **Contract type is the biggest lever.** Prepaid churns at **30.1%**, compared with **8.1%** on 12-month postpaid contracts. Moving prepaid users to contracts is the highest-value retention play.
2. **The first year is the danger zone.** Churn is **42.7%** in months 0–6 and falls to **11.8%** after 4 years. Onboarding campaigns should focus on new subscribers.
3. **Support calls are an early-warning signal.** Customers with 4+ support calls in 90 days churn at **39.3%**, compared with **17.2%** for customers with none.
4. **Bundles reduce churn by about 10 points** (27.7% without a bundle, 18.0% with one).
5. **Network quality matters.** A higher call-drop rate is one of the strongest positive churn drivers in the model.

![Churn by contract](images/churn_by_contract.png)
![Churn by tenure](images/churn_by_tenure.png)
![Churn by support calls](images/churn_by_support_calls.png)
![Churn drivers](images/churn_drivers.png)

## Recommendations

- Offer prepaid users with tenure under 12 months a discounted move to a 12-month contract.
- Flag any customer with 3+ support calls for a proactive retention call.
- Push data and voice bundles at the point of sale.
- Share call-drop hotspots with the network team. In this data, Peshawar and Quetta have the highest churn.

## Deliverable: retention target list

`data/retention_target_list.csv` lists the **250 active customers with the highest predicted churn risk**, ready to hand to the retention team.

## Project structure

```
├── data/
│   ├── telecom_customers.csv        # synthetic dataset (5,000 rows)
│   ├── churn_by_region.csv          # summary table
│   └── retention_target_list.csv    # model output: who to call
├── images/                          # charts used in this README
├── powerbi/                         # Power BI dashboard (.pbix), dataset, DAX, screenshot
└── src/
    ├── generate_data.py             # builds the dataset
    └── analysis.py                  # KPIs, churn drivers, logistic regression model
```

## How to run

```bash
pip install pandas numpy matplotlib scikit-learn
python src/generate_data.py
python src/analysis.py
```

## Tools

Python · pandas · NumPy · Matplotlib · scikit-learn (logistic regression) · Power BI (DAX)

---
👤 **Urwah Altaf**, Data Analyst · [LinkedIn](https://www.linkedin.com/in/urwah-altaf)
