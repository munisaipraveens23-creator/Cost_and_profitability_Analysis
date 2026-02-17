import pandas as pd


def extract_discount(discount_str):
    """Parse discount strings like '10%', '50 off Promo' into a numeric value."""
    if pd.isna(discount_str):
        return 0.0
    if "off" in str(discount_str):
        return float(str(discount_str).split(" ")[0])
    if "%" in str(discount_str):
        return float(str(discount_str).split("%")[0])
    return 0.0


def compute_discount_amount(row):
    """Convert discount percentage to absolute INR amount."""
    pct = row["Discount Percentage"]
    if pct > 1:
        return row["Order Value"] * pct / 100
    return pct


def print_metrics(metrics: dict):
    print("\n--- Aggregate Metrics ---")
    for k, v in metrics.items():
        print(f"  {k:<20}: {v:,.2f}" if isinstance(v, float) else f"  {k:<20}: {v:,}")
    print()


def delivery_time_minutes(row) -> float:
    """Return delivery duration in minutes from datetime columns."""
    delta = row["Delivery Date and Time"] - row["Order Date and Time"]
    return delta.total_seconds() / 60


def commission_rate(row) -> float:
    """Commission as a percentage of order value."""
    if row["Order Value"] == 0:
        return 0.0
    return row["Commission Fee"] / row["Order Value"] * 100


def effective_discount_rate(row) -> float:
    """Discount amount as a percentage of order value."""
    if row["Order Value"] == 0:
        return 0.0
    return row["Discount Amount"] / row["Order Value"] * 100
