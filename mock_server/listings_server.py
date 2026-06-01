"""Mock real-estate listings API for GeoRent (run: uvicorn mock_sources.listings_server:app --port 8002)."""

from __future__ import annotations

import random
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="Mock Listings Portal")

ZIPS = ["10001", "10002", "11201", "94103", "94107", "60601", "60614"]
PROPERTY_TYPES = ["apartment", "condo", "townhouse"]


def _listing(i: int) -> dict:
    beds = random.choice([1, 1, 2, 2, 3])
    baths = beds if random.random() > 0.3 else max(1, beds - 1)
    sqft = random.randint(450, 2200)
    zip_code = random.choice(ZIPS)
    lat = 40.75 + random.uniform(-0.15, 0.15) if zip_code.startswith("10") or zip_code.startswith("11") else 37.77 + random.uniform(-0.1, 0.1)
    lon = -73.98 + random.uniform(-0.2, 0.2) if zip_code.startswith("10") or zip_code.startswith("11") else -122.42 + random.uniform(-0.15, 0.15)
    base_rent = 1800 + beds * 650 + (sqft / 10)
    if zip_code in ("10001", "94103"):
        base_rent *= 1.25
    return {
        "listing_id": f"L-{i:05d}",
        "rent": round(base_rent * random.uniform(0.92, 1.08), 2),
        "beds": beds,
        "baths": baths,
        "sqft": sqft,
        "property_type": random.choice(PROPERTY_TYPES),
        "zip_code": zip_code,
        "lat": round(lat, 6),
        "lon": round(lon, 6),
        "days_on_market": random.randint(1, 90),
        "scrape_ts": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/listings")
def api_listings(limit: int = 200, offset: int = 0):
    return [_listing(i) for i in range(offset + 1, offset + limit + 1)]


@app.get("/listings", response_class=HTMLResponse)
def listings_html():
    rows = api_listings(limit=40)
    tr = "".join(
        f"<article class='listing' data-id='{r['listing_id']}' data-rent='{r['rent']}' "
        f"data-beds='{r['beds']}' data-sqft='{r['sqft']}' data-zip='{r['zip_code']}' "
        f"data-lat='{r['lat']}' data-lon='{r['lon']}'><h2>{r['listing_id']}</h2>"
        f"<p>Rent: ${r['rent']}</p></article>"
        for r in rows
    )
    return f"<!DOCTYPE html><html><body><section id='listings'>{tr}</section></body></html>"
