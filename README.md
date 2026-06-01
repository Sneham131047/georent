# GeoRent

Hyperlocal rent estimation with geo-enriched listing pipelines and CatBoost.

## Stack
- **Scraping:** httpx, BeautifulSoup, FastAPI mock source
- **Pipeline:** bronze/silver Parquet, data quality checks
- **ML:** See `requirements.txt`

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Optional mock API (port 8002)
uvicorn mock_server.listings_server:app --port 8002

python -m georent.run
streamlit run dashboard/app.py
```

Metrics and models are written under `data/metrics/` and `data/models/`.

## License
MIT
