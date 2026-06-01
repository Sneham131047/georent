from __future__ import annotations

import httpx
import pandas as pd
from bs4 import BeautifulSoup

from shared.config import MOCK_LISTINGS_URL


def scrape_listings_api(base_url: str = MOCK_LISTINGS_URL) -> pd.DataFrame:
    with httpx.Client(timeout=30.0) as client:
        resp = client.get(f"{base_url}/api/listings", params={"limit": 300})
        resp.raise_for_status()
    return pd.DataFrame(resp.json())


def scrape_listings_html(base_url: str = MOCK_LISTINGS_URL) -> pd.DataFrame:
    with httpx.Client(timeout=30.0) as client:
        resp = client.get(f"{base_url}/listings")
        resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "lxml")
    rows = []
    for art in soup.select("article.listing"):
        rows.append({
            "listing_id": art.get("data-id"),
            "rent": float(art.get("data-rent")),
            "beds": int(art.get("data-beds")),
            "sqft": int(art.get("data-sqft")),
            "zip_code": art.get("data-zip"),
            "lat": float(art.get("data-lat")),
            "lon": float(art.get("data-lon")),
        })
    return pd.DataFrame(rows)


def scrape_listings(base_url: str = MOCK_LISTINGS_URL) -> pd.DataFrame:
    try:
        return scrape_listings_api(base_url)
    except httpx.HTTPError:
        try:
            return scrape_listings_html(base_url)
        except httpx.HTTPError:
            from georent.synthetic import generate_listings
            return generate_listings()
