from __future__ import annotations

import pandas as pd

from georent.geo_enrich import enrich_with_geo_features
from shared.quality import assert_non_empty
from shared.storage import write_bronze, write_silver


def clean_listings(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["rent"] = pd.to_numeric(out["rent"], errors="coerce")
    out["sqft"] = pd.to_numeric(out["sqft"], errors="coerce")
    out["beds"] = pd.to_numeric(out["beds"], errors="coerce").astype(int)
    if "baths" not in out.columns:
        out["baths"] = out["beds"].clip(lower=1)
    out = out.dropna(subset=["rent", "sqft", "zip_code", "lat", "lon"])
    # IQR outlier clip on rent_per_sqft
    out["rent_per_sqft"] = out["rent"] / out["sqft"]
    q1, q3 = out["rent_per_sqft"].quantile([0.05, 0.95])
    out = out[(out["rent_per_sqft"] >= q1) & (out["rent_per_sqft"] <= q3)]
    return out.drop_duplicates(subset=["listing_id"])


def run_pipeline(raw: pd.DataFrame, project: str = "georent") -> pd.DataFrame:
    write_bronze(raw, project, "listings_api")
    cleaned = clean_listings(raw)
    enriched = enrich_with_geo_features(cleaned)
    assert_non_empty(enriched, "georent_silver")
    write_silver(enriched, project, "listings_enriched")
    return enriched
