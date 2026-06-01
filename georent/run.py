"""Run GeoRent. Start mock server: uvicorn mock_sources.listings_server:app --port 8002"""

from georent.ml_train import train_rent_model
from georent.pipeline import run_pipeline
from georent.scrape import scrape_listings


def main() -> None:
    print("GeoRent: scraping listings...")
    raw = scrape_listings()
    silver = run_pipeline(raw)
    print(f"  Enriched rows: {len(silver)}")
    print("Training rent model (ZIP-held-out GroupKFold)...")
    metrics = train_rent_model(silver)
    print("  Metrics:", metrics)


if __name__ == "__main__":
    main()
