DATA_PATH = "../Dataset/food_delivery.csv"

RECOMMENDED_COMMISSION_PCT = 30.0
RECOMMENDED_DISCOUNT_PCT   = 6.0

COST_COLUMNS    = ["Delivery Fee", "Payment Processing Fee", "Discount Amount"]
CHART_COLORS    = {"revenue": "green", "costs": "red", "profit": "steelblue"}
FIGURE_DPI      = 150

# Segmentation thresholds
HIGH_VALUE_ORDER_THRESHOLD = 1500   # INR
LOSS_THRESHOLD             = -500   # INR — orders worse than this flagged as deep-loss

# Simulation scenarios to sweep
SIMULATION_SCENARIOS = [
    {"commission": 25, "discount": 8,  "label": "Conservative"},
    {"commission": 30, "discount": 6,  "label": "Recommended"},
    {"commission": 35, "discount": 4,  "label": "Aggressive"},
]
