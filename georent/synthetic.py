from __future__ import annotations

import random

import pandas as pd


def generate_listings(n: int = 250) -> pd.DataFrame:
    random.seed(7)
    zips = ["10001", "10002", "94103", "60601"]
    rows = []
    for i in range(n):
        beds = random.choice([1, 2, 3])
        sqft = random.randint(500, 1800)
        zip_code = random.choice(zips)
        rent = 2000 + beds * 500 + sqft * 1.2 + random.uniform(-200, 200)
        rows.append({
            "listing_id": f"L-{i:05d}",
            "rent": round(rent, 2),
            "beds": beds,
            "baths": max(1, beds - random.randint(0, 1)),
            "sqft": sqft,
            "property_type": random.choice(["apartment", "condo"]),
            "zip_code": zip_code,
            "lat": 40.75 + random.uniform(-0.1, 0.1),
            "lon": -73.98 + random.uniform(-0.1, 0.1),
            "days_on_market": random.randint(1, 60),
        })
    return pd.DataFrame(rows)
