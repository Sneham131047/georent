from __future__ import annotations

import numpy as np
import pandas as pd


def haversine_km(lat1, lon1, lat2, lon2) -> np.ndarray:
    r = 6371.0
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlamb = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlamb / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def synthesize_poi_layer() -> pd.DataFrame:
    """Mock OpenStreetMap-style POIs for demo (replace with Overpass API in production)."""
    return pd.DataFrame([
        {"poi_id": "cbd_nyc", "type": "cbd", "lat": 40.758, "lon": -73.985},
        {"poi_id": "cbd_sf", "type": "cbd", "lat": 37.787, "lon": -122.407},
        {"poi_id": "cbd_chi", "type": "cbd", "lat": 41.878, "lon": -87.630},
        {"poi_id": "park_1", "type": "park", "lat": 40.772, "lon": -73.971},
        {"poi_id": "park_2", "type": "park", "lat": 37.769, "lon": -122.486},
        {"poi_id": "transit_1", "type": "transit", "lat": 40.752, "lon": -73.977},
        {"poi_id": "transit_2", "type": "transit", "lat": 37.779, "lon": -122.419},
    ])


def enrich_with_geo_features(listings: pd.DataFrame) -> pd.DataFrame:
    df = listings.copy()
    pois = synthesize_poi_layer()

    df["dist_cbd_km"] = np.inf
    df["transit_within_1km"] = 0
    df["parks_within_1km"] = 0

    for _, poi in pois.iterrows():
        dist = haversine_km(df["lat"], df["lon"], poi["lat"], poi["lon"])
        if poi["type"] == "cbd":
            df["dist_cbd_km"] = np.minimum(df["dist_cbd_km"], dist)
        elif poi["type"] == "transit":
            df["transit_within_1km"] += (dist <= 1.0).astype(int)
        elif poi["type"] == "park":
            df["parks_within_1km"] += (dist <= 1.0).astype(int)

    df["rent_per_sqft"] = df["rent"] / df["sqft"].clip(lower=1)
    df["log_rent"] = np.log1p(df["rent"])
    return df
