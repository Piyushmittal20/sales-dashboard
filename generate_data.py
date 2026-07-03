"""
generate_data.py
-----------------
Creates two sample CSV files inside the /data folder so the dashboard
has something to load the first time you run it:

    data/sales_data.csv      -> transactional sales records
    data/customer_reviews.csv -> customer text reviews (for sentiment analysis)

Run this once before starting the Streamlit app:
    python generate_data.py
"""

import random
from datetime import datetime, timedelta
import pandas as pd

random.seed(42)

# ----------------------------------------------------------------------
# 1. SALES DATA
# ----------------------------------------------------------------------
products = ["Wireless Earbuds", "Smart Watch", "Yoga Mat", "Protein Powder",
            "Running Shoes", "Blender", "Office Chair", "Desk Lamp",
            "Backpack", "Water Bottle"]

categories = {
    "Wireless Earbuds": "Electronics", "Smart Watch": "Electronics",
    "Yoga Mat": "Fitness", "Protein Powder": "Fitness",
    "Running Shoes": "Fitness", "Blender": "Home & Kitchen",
    "Office Chair": "Furniture", "Desk Lamp": "Furniture",
    "Backpack": "Accessories", "Water Bottle": "Accessories"
}

regions = ["North", "South", "East", "West", "Central"]
channels = ["Online", "Retail Store", "Marketplace"]

start_date = datetime(2025, 1, 1)
rows = []
for i in range(1500):
    product = random.choice(products)
    date = start_date + timedelta(days=random.randint(0, 545))  # ~18 months
    quantity = random.randint(1, 8)
    unit_price = round(random.uniform(15, 250), 2)
    discount_pct = random.choice([0, 0, 0, 5, 10, 15, 20])
    revenue = round(quantity * unit_price * (1 - discount_pct / 100), 2)
    rows.append({
        "order_id": f"ORD{10000 + i}",
        "date": date.strftime("%Y-%m-%d"),
        "product": product,
        "category": categories[product],
        "region": random.choice(regions),
        "sales_channel": random.choice(channels),
        "quantity": quantity,
        "unit_price": unit_price,
        "discount_pct": discount_pct,
        "revenue": revenue,
    })

sales_df = pd.DataFrame(rows)
sales_df.to_csv("data/sales_data.csv", index=False)
print(f"sales_data.csv written with {len(sales_df)} rows")

# ----------------------------------------------------------------------
# 2. CUSTOMER REVIEWS (free text -> sentiment analysis target)
# ----------------------------------------------------------------------
positive_templates = [
    "Absolutely love the {p}, works perfectly and arrived early!",
    "Great quality {p}, exceeded my expectations.",
    "The {p} is fantastic value for money, highly recommend.",
    "Super happy with this {p}, will buy again.",
    "Excellent build quality on the {p}, five stars.",
]
neutral_templates = [
    "The {p} is okay, does the job but nothing special.",
    "Average {p}, similar to other brands I've tried.",
    "The {p} works as described, no complaints or praise.",
    "It's a decent {p} for the price, meets expectations.",
]
negative_templates = [
    "Very disappointed with the {p}, broke within a week.",
    "The {p} arrived damaged and customer service was slow.",
    "Not worth the money, the {p} feels cheap and flimsy.",
    "Terrible experience, the {p} stopped working after two days.",
    "Would not recommend this {p}, poor quality control.",
]

review_rows = []
for i in range(600):
    product = random.choice(products)
    sentiment_bucket = random.choices(
        ["pos", "neu", "neg"], weights=[0.5, 0.25, 0.25]
    )[0]
    template = random.choice(
        positive_templates if sentiment_bucket == "pos"
        else neutral_templates if sentiment_bucket == "neu"
        else negative_templates
    )
    date = start_date + timedelta(days=random.randint(0, 545))
    review_rows.append({
        "review_id": f"REV{5000 + i}",
        "date": date.strftime("%Y-%m-%d"),
        "product": product,
        "region": random.choice(regions),
        "review_text": template.format(p=product),
        "rating": {"pos": random.choice([4, 5]),
                    "neu": 3,
                    "neg": random.choice([1, 2])}[sentiment_bucket],
    })

reviews_df = pd.DataFrame(review_rows)
reviews_df.to_csv("data/customer_reviews.csv", index=False)
print(f"customer_reviews.csv written with {len(reviews_df)} rows")

print("\nDone! You can now run: streamlit run app.py")
