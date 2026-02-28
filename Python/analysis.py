"""
Food Delivery Cost & Profitability Analysis
Standalone script — mirrors the Jupyter notebook logic.

Run:
    cd Python
    python analysis.py
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from config import (DATA_PATH, RECOMMENDED_COMMISSION_PCT,
                    RECOMMENDED_DISCOUNT_PCT, CHART_COLORS, FIGURE_DPI,
                    HIGH_VALUE_ORDER_THRESHOLD, LOSS_THRESHOLD,
                    SIMULATION_SCENARIOS)
from utils import (extract_discount, compute_discount_amount, print_metrics,
                   delivery_time_minutes, commission_rate, effective_discount_rate)


# ------------------------------------------------------------------
# 1. Load data
# ------------------------------------------------------------------
def load_data(path: str = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["Order Date and Time"]    = pd.to_datetime(df["Order Date and Time"])
    df["Delivery Date and Time"] = pd.to_datetime(df["Delivery Date and Time"])
    return df


# ------------------------------------------------------------------
# 2. Feature engineering
# ------------------------------------------------------------------
def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Discount Percentage"] = df["Discounts and Offers"].apply(extract_discount)
    df["Discount Amount"]     = df.apply(compute_discount_amount, axis=1)
    df["Total Costs"]         = (df["Delivery Fee"]
                                 + df["Payment Processing Fee"]
                                 + df["Discount Amount"])
    df["Revenue"]              = df["Commission Fee"]
    df["Profit"]               = df["Revenue"] - df["Total Costs"]
    df["Delivery Duration"]    = df.apply(delivery_time_minutes, axis=1)
    df["Commission Rate"]      = df.apply(commission_rate, axis=1)
    df["Eff. Discount Rate"]   = df.apply(effective_discount_rate, axis=1)
    df["Is High Value"]        = df["Order Value"] >= HIGH_VALUE_ORDER_THRESHOLD
    df["Is Deep Loss"]         = df["Profit"] <= LOSS_THRESHOLD
    return df


# ------------------------------------------------------------------
# 3. Aggregate metrics
# ------------------------------------------------------------------
def aggregate_metrics(df: pd.DataFrame) -> dict:
    return {
        "Total Orders"      : df.shape[0],
        "Total Revenue"     : float(df["Revenue"].sum()),
        "Total Costs"       : float(df["Total Costs"].sum()),
        "Net Profit"        : float(df["Profit"].sum()),
        "Avg Order Value"   : float(df["Order Value"].mean()),
        "Profitable Orders" : int((df["Profit"] > 0).sum()),
        "Loss-making Orders": int((df["Profit"] <= 0).sum()),
        "Deep Loss Orders"  : int(df["Is Deep Loss"].sum()),
    }


# ------------------------------------------------------------------
# 4. Profitable-order analysis
# ------------------------------------------------------------------
def analyse_profitable_orders(df: pd.DataFrame) -> tuple[float, float]:
    profitable = df[df["Profit"] > 0].copy()
    profitable["Commission Pct"]       = profitable["Commission Fee"] / profitable["Order Value"] * 100
    profitable["Eff. Discount Pct"]    = profitable["Discount Amount"] / profitable["Order Value"] * 100
    avg_comm    = profitable["Commission Pct"].mean()
    avg_disc    = profitable["Eff. Discount Pct"].mean()
    print(f"Profitable orders → avg commission: {avg_comm:.2f}%  |  avg discount: {avg_disc:.2f}%")
    print(f"Sample size: {len(profitable)} orders ({len(profitable)/len(df)*100:.1f}% of total)")
    return avg_comm, avg_disc


def payment_method_breakdown(df: pd.DataFrame) -> pd.DataFrame:
    return (df.groupby("Payment Method")
              .agg(Orders=("Order ID", "count"),
                   Avg_Profit=("Profit", "mean"),
                   Total_Revenue=("Revenue", "sum"))
              .sort_values("Avg_Profit", ascending=False))


def commission_discount_correlation(df: pd.DataFrame):
    """Print Pearson correlation between commission/discount rates and profit."""
    corr_comm = df["Commission Rate"].corr(df["Profit"])
    corr_disc = df["Eff. Discount Rate"].corr(df["Profit"])
    print(f"\nCorrelation with Profit:")
    print(f"  Commission Rate   : {corr_comm:+.4f}")
    print(f"  Eff. Discount Rate: {corr_disc:+.4f}")


# ------------------------------------------------------------------
# 5. Strategy simulation
# ------------------------------------------------------------------
def simulate_strategy(df: pd.DataFrame,
                      commission_pct: float = RECOMMENDED_COMMISSION_PCT,
                      discount_pct: float   = RECOMMENDED_DISCOUNT_PCT) -> pd.DataFrame:
    df = df.copy()
    df["Sim Commission"]  = df["Order Value"] * commission_pct / 100
    df["Sim Discount"]    = df["Order Value"] * discount_pct   / 100
    df["Sim Total Costs"] = df["Delivery Fee"] + df["Payment Processing Fee"] + df["Sim Discount"]
    df["Sim Profit"]      = df["Sim Commission"] - df["Sim Total Costs"]
    sim_net = df["Sim Profit"].sum()
    act_net = df["Profit"].sum()
    print(f"Simulation result → net profit swing: ₹{sim_net - act_net:,.2f}  "
          f"(actual: ₹{act_net:,.2f}  →  simulated: ₹{sim_net:,.2f})")
    return df


# ------------------------------------------------------------------
# 6. Visualisations
# ------------------------------------------------------------------
def plot_commission_vs_profit(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(df["Commission Rate"], df["Profit"], alpha=0.4, s=15, color="steelblue")
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("Commission Rate vs. Profit per Order")
    ax.set_xlabel("Commission Rate (%)")
    ax.set_ylabel("Profit (INR)")
    plt.tight_layout()
    plt.savefig("../Images/commission_vs_profit.png", dpi=FIGURE_DPI)
    plt.show()


def plot_order_value_vs_profit(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 6))
    colors = df["Profit"].apply(lambda p: CHART_COLORS["revenue"] if p > 0 else CHART_COLORS["costs"])
    ax.scatter(df["Order Value"], df["Profit"], c=colors, alpha=0.4, s=15)
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("Order Value vs. Profit")
    ax.set_xlabel("Order Value (INR)")
    ax.set_ylabel("Profit (INR)")
    plt.tight_layout()
    plt.savefig("../Images/order_value_vs_profit.png", dpi=FIGURE_DPI)
    plt.show()


def plot_profit_distribution(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.hist(df["Profit"], bins=50, color="skyblue", edgecolor="black")
    ax.axvline(df["Profit"].mean(), color="red", linestyle="--", linewidth=1, label="Mean")
    ax.set_title("Profit Distribution per Order")
    ax.set_xlabel("Profit (INR)")
    ax.set_ylabel("Number of Orders")
    ax.legend()
    plt.tight_layout()
    plt.savefig("../Images/profit_dist.png", dpi=FIGURE_DPI)
    plt.show()


def plot_cost_breakdown(df: pd.DataFrame):
    breakdown = df[["Delivery Fee", "Payment Processing Fee", "Discount Amount"]].sum()
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(breakdown, labels=breakdown.index, autopct="%1.1f%%",
           startangle=140, colors=["tomato", "gold", "lightblue"])
    ax.set_title("Cost Breakdown")
    plt.tight_layout()
    plt.savefig("../Images/cost_breakdown.png", dpi=FIGURE_DPI)
    plt.show()


def plot_revenue_vs_costs(total_revenue: float, total_costs: float, total_profit: float):
    labels = ["Total Revenue", "Total Costs", "Net Profit"]
    values = [total_revenue, total_costs, total_profit]
    colors = [CHART_COLORS["revenue"], CHART_COLORS["costs"], CHART_COLORS["profit"]]
    fig, ax = plt.subplots(figsize=(8, 6))
    ax.bar(labels, values, color=colors)
    ax.set_title("Revenue vs. Costs vs. Profit")
    ax.set_ylabel("Amount (INR)")
    plt.tight_layout()
    plt.savefig("../Images/rev_cost_profit.png", dpi=FIGURE_DPI)
    plt.show()


def plot_discount_vs_profit(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(df["Discount Amount"], df["Profit"], alpha=0.4, s=15, color="coral")
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("Discount Amount vs. Profit per Order")
    ax.set_xlabel("Discount Amount (INR)")
    ax.set_ylabel("Profit (INR)")
    plt.tight_layout()
    plt.savefig("../Images/discount_vs_profit.png", dpi=FIGURE_DPI)
    plt.show()


def plot_profitability_comparison(df: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(14, 7))
    sns.kdeplot(df["Profit"],     label="Actual",    fill=True, alpha=0.5, ax=ax)
    sns.kdeplot(df["Sim Profit"], label="Simulated", fill=True, alpha=0.5, ax=ax)
    act_mean = df["Profit"].mean()
    sim_mean = df["Sim Profit"].mean()
    ax.axvline(act_mean, color="steelblue", linestyle="--", linewidth=1,
               label=f"Actual mean: ₹{act_mean:.0f}")
    ax.axvline(sim_mean, color="darkorange", linestyle="--", linewidth=1,
               label=f"Simulated mean: ₹{sim_mean:.0f}")
    ax.set_title("Actual vs. Simulated Profitability (KDE)")
    ax.set_xlabel("Profit (INR)")
    ax.set_ylabel("Density")
    ax.legend()
    plt.tight_layout()
    plt.savefig("../Images/profitability_comparison.png", dpi=FIGURE_DPI)
    plt.show()


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------
if __name__ == "__main__":
    df = load_data()
    df = engineer_features(df)

    metrics = aggregate_metrics(df)
    print_metrics(metrics)

    print("\n--- Payment Method Breakdown ---")
    print(payment_method_breakdown(df).to_string())

    commission_discount_correlation(df)
    analyse_profitable_orders(df)

    print("\n--- Scenario Sweep ---")
    for s in SIMULATION_SCENARIOS:
        df_s = simulate_strategy(df.copy(), s["commission"], s["discount"])
        print(f"  {s['label']:<15} commission={s['commission']}%  discount={s['discount']}%  "
              f"net=₹{df_s['Sim Profit'].sum():,.0f}")

    df = simulate_strategy(df)

    plot_commission_vs_profit(df)
    plot_order_value_vs_profit(df)
    plot_profit_distribution(df)
    plot_cost_breakdown(df)
    plot_discount_vs_profit(df)
    plot_revenue_vs_costs(metrics["Total Revenue"], metrics["Total Costs"], metrics["Net Profit"])
    plot_profitability_comparison(df)
