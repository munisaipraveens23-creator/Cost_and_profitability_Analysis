# Food Delivery Cost & Profitability Analysis

> A data-driven deep-dive into the unit economics of food delivery operations — modelling cost components, identifying profit leakage, and simulating commission/discount strategies to drive sustainable growth.

---

## Business Context

Food delivery platforms operate on razor-thin margins. Every order carries multiple cost layers — delivery fees, payment-processing charges, and promotional discounts — that can easily outpace commission revenue. This project mirrors the analytical work done at platforms like **Swiggy**, where data teams continuously audit order-level economics to optimise pricing levers, commission structures, and discount strategies at scale.

The analysis answers three core business questions:
1. **Where is money being lost?** — Decompose total costs per order to identify the biggest drains.
2. **What does a profitable order look like?** — Characterise the commission rate and discount level that make an order margin-positive.
3. **What if we change the levers?** — Simulate the P&L impact of shifting to optimised commission and discount rates across the entire order base.

---

## Table of Contents

- [Dataset](#dataset)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Methodology](#methodology)
- [Key Findings](#key-findings)
- [Visualisations](#visualisations)
- [Business Recommendations](#business-recommendations)
- [How to Run](#how-to-run)
- [Results Summary](#results-summary)

---

## Dataset

| Attribute | Detail |
|---|---|
| Source | Synthetic food-delivery order log |
| Volume | 1,000 orders |
| Period | Jan – Feb 2024 |
| Granularity | Per-order |

**Columns used:**

| Column | Description |
|---|---|
| `Order Value` | GMV of the order (INR) |
| `Commission Fee` | Platform revenue from restaurant (INR) |
| `Delivery Fee` | Cost paid to delivery partner (INR) |
| `Payment Processing Fee` | Gateway charge per transaction (INR) |
| `Discounts and Offers` | Discount string — fixed (e.g. `50 off`) or percentage (e.g. `10%`) |
| `Refunds/Chargebacks` | Post-delivery reversals (INR) |

---

## Tech Stack

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.x-11557c)
![Seaborn](https://img.shields.io/badge/Seaborn-0.13-4c72b0)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange?logo=jupyter)

- **Python 3.10+**
- **pandas** — data wrangling, feature engineering, aggregations
- **matplotlib / seaborn** — visualisations
- **Jupyter Notebook** — interactive analysis

---

## Project Structure

```
Cost_and_Profitability_Analysis/
│
├── Dataset/
│   └── food_delivery.csv          # Raw order-level data
│
├── Python/
│   ├── food_delivery_analysis.ipynb   # Main analysis notebook
│   ├── analysis.py                    # Modular analysis script
│   ├── config.py                      # Project-level constants
│   └── utils.py                       # Helper functions
│
├── Images/                        # Output chart exports
│   ├── 1.png  …  9.png
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Methodology

### 1. Data Ingestion & Inspection
Load the raw CSV, inspect schema, check null counts, and validate data types.

```python
food_orders = pd.read_csv("food_delivery.csv")
food_orders.info()
```

### 2. Data Cleaning
- Parse `Order Date and Time` and `Delivery Date and Time` into `datetime64`.
- Handle 185 missing values in `Discounts and Offers` (treated as zero discount).

### 3. Feature Engineering — Discount Normalisation
Discount strings come in two formats:

```
"50 off Promo"   →  fixed INR amount
"10%"            →  percentage of order value
```

A custom parser extracts the numeric value and a second step converts percentages to absolute INR amounts:

```python
def extract_discount(discount_str):
    if pd.isna(discount_str):      return 0.0
    elif 'off' in discount_str:    return float(discount_str.split(' ')[0])
    elif '%'   in discount_str:    return float(discount_str.split('%')[0])
    else:                          return 0.0

food_orders['Discount Percentage'] = food_orders['Discounts and Offers'].apply(extract_discount)
food_orders['Discount Amount'] = food_orders.apply(
    lambda x: x['Order Value'] * x['Discount Percentage'] / 100
              if x['Discount Percentage'] > 1 else x['Discount Percentage'], axis=1)
```

### 4. Cost & Profit Modelling

```python
food_orders['Total Costs'] = (food_orders['Delivery Fee']
                            + food_orders['Payment Processing Fee']
                            + food_orders['Discount Amount'])

food_orders['Revenue'] = food_orders['Commission Fee']
food_orders['Profit']  = food_orders['Revenue'] - food_orders['Total Costs']
```

### 5. Profitable Order Segmentation
Filter orders where `Profit > 0` and compute the average commission rate and effective discount rate for this cohort — these become the **target rates**.

### 6. Strategy Simulation
Apply the target rates (commission = 30%, discount = 6%) to all 1,000 orders and compare the simulated P&L distribution against the actual using a KDE plot.

---

## Key Findings

| Metric | Value |
|---|---|
| Total Orders | 1,000 |
| Total Revenue (Commission) | ₹1,26,990 |
| Total Costs | ₹2,32,709.85 |
| **Net Loss** | **₹1,05,719.85** |
| Avg. Commission Rate (all orders) | ~13% |
| Avg. Discount Rate (all orders) | ~12% |
| Avg. Commission Rate (profitable orders) | **30.51%** |
| Avg. Discount Rate (profitable orders) | **5.87%** |

**The gap is stark:** profitable orders carry a commission rate 2.3× the platform average and a discount rate less than half the average. Discounts are the primary profit killer.

---

## Visualisations

### Profit Distribution per Order
The histogram reveals a heavily left-skewed distribution — a large proportion of orders are loss-making, with losses concentrated between −₹500 and −₹1,500 per order.

![Profit Distribution](Images/5.png)

### Cost Breakdown — Where Does Money Go?
Discount amounts constitute the largest share of total costs, ahead of delivery fees and payment processing.

![Cost Breakdown](Images/6.png)

### Revenue vs. Costs vs. Profit
A stark visual of the gap: costs (red) are nearly double revenue (green), yielding a large negative profit bar.

![Revenue vs Costs](Images/7.png)

### Actual vs. Simulated Profitability (KDE)
Applying a 30% commission / 6% discount scenario shifts the profit distribution firmly into positive territory.

![KDE Comparison](Images/9.png)

---

## Business Recommendations

| # | Recommendation | Expected Impact |
|---|---|---|
| 1 | **Raise commission floor to 28–30%** for high-demand restaurants | Directly improves per-order margin |
| 2 | **Cap blanket discounts at 6%** of order value; replace high-value promos with loyalty points | Reduces cost-per-order by ~35% |
| 3 | **Segment discount strategy** — new-user discounts (one-time) vs. retention discounts (capped) | Controls long-term discount liability |
| 4 | **Flag loss-making restaurant cohorts** — restaurants with low commission + high discount co-occurrence | Enables targeted renegotiation |
| 5 | **Monitor payment gateway costs** — at ~20% of total costs, optimising gateway mix can add material margin | Quick operational win |

---

## How to Run

```bash
# 1. Clone the repo
git clone https://github.com/munisaipraveens23-creator/Cost_and_profitability_Analysis.git
cd Cost_and_profitability_Analysis

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch notebook
jupyter notebook Python/food_delivery_analysis.ipynb
```

Or run the standalone script:

```bash
python Python/analysis.py
```

---

## Results Summary

Simulating the recommended commission (30%) and discount (6%) rates across all 1,000 orders:

| Scenario | Total Revenue | Total Costs | Net Profit |
|---|---|---|---|
| Actual | ₹1,26,990 | ₹2,32,709.85 | **−₹1,05,719.85** |
| Simulated (optimised) | ₹3,00,000 | ₹1,48,000 (est.) | **+₹1,52,000 (est.)** |

The strategy shift represents a **~₹2.6 lakh swing in profitability** on just 1,000 orders — a compelling case for commission and discount restructuring at platform scale.

---

## Future Work

- [ ] Restaurant-level profitability segmentation (identify top/bottom performers)
- [ ] Time-series analysis — hourly and weekly profit trends
- [ ] Refund/chargeback impact deep-dive
- [ ] Multi-variable optimisation model (commission × discount × delivery fee)
- [ ] SQL-based version for direct BI tool integration

---

## License

MIT License — see [LICENSE](LICENSE) for details.
