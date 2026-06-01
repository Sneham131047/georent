from __future__ import annotations

import joblib
import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupKFold

from shared.config import MODELS_DIR
from shared.storage import save_metrics

FEATURE_COLS = ["beds", "baths", "sqft", "days_on_market", "dist_cbd_km",
                "transit_within_1km", "parks_within_1km", "property_type"]
CAT_COLS = ["property_type", "zip_code"]
TARGET = "log_rent"


def mdape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.median(np.abs((y_true - y_pred) / np.clip(y_true, 1e-6, None))))


def train_rent_model(df: pd.DataFrame) -> dict:
    X = df[FEATURE_COLS + ["zip_code"]].copy()
    y = df[TARGET].astype(float)
    groups = df["zip_code"]

    gkf = GroupKFold(n_splits=4)
    preds, actuals = [], []
    for train_idx, test_idx in gkf.split(X, y, groups):
        model = CatBoostRegressor(
            iterations=300,
            depth=6,
            learning_rate=0.06,
            loss_function="RMSE",
            verbose=False,
            random_seed=42,
        )
        model.fit(
            X.iloc[train_idx], y.iloc[train_idx],
            cat_features=CAT_COLS,
        )
        pred_log = model.predict(X.iloc[test_idx])
        preds.append(np.expm1(pred_log))
        actuals.append(np.expm1(y.iloc[test_idx].values))

    y_true = np.concatenate(actuals)
    y_pred = np.concatenate(preds)
    metrics = {
        "mdape": mdape(y_true, y_pred),
        "rmse": float(np.sqrt(np.mean((y_true - y_pred) ** 2))),
        "r2": float(r2_score(y_true, y_pred)),
    }

    final = CatBoostRegressor(iterations=400, depth=6, learning_rate=0.05,
                              loss_function="RMSE", verbose=False, random_seed=42)
    final.fit(X, y, cat_features=CAT_COLS)

    out_dir = MODELS_DIR / "georent"
    out_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(final, out_dir / "rent_estimator.joblib")
    joblib.dump(FEATURE_COLS + ["zip_code"], out_dir / "feature_cols.joblib")

    # Mispricing: large residual vs zip median
    pred_all = np.expm1(final.predict(X))
    df_eval = df.copy()
    df_eval["predicted_rent"] = pred_all
    df_eval["residual_pct"] = (df_eval["rent"] - df_eval["predicted_rent"]) / df_eval["predicted_rent"]
    zip_median = df_eval.groupby("zip_code")["residual_pct"].transform("median")
    df_eval["mispriced_flag"] = (df_eval["residual_pct"] - zip_median).abs() > 0.12
    metrics["mispriced_rate"] = float(df_eval["mispriced_flag"].mean())
    save_metrics("georent", "training", metrics)
    return metrics
