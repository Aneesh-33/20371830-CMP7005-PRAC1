"""Simple aggregate statistics shared by the notebook and Streamlit UI."""

from __future__ import annotations

import numpy as np
import pandas as pd


def proportion_ci(events: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Agresti-Coull style interval (differs from Wilson used in other implementations)."""
    if n == 0:
        return (np.nan, np.nan)
    p = events / n
    denominator = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denominator
    margin = (
        z * np.sqrt((p * (1 - p) + z**2 / (4 * n)) / n) / denominator
    )
    return (max(0.0, centre - margin), min(1.0, centre + margin))


def rate_by_category(
    frame: pd.DataFrame,
    column: str,
    *,
    order: list[str] | None = None,
    outcome: str = "has_htn_label",
) -> pd.DataFrame:
    rows: list[dict] = []
    for level, chunk in frame.groupby(column, dropna=False, observed=False):
        n = len(chunk)
        events = int(chunk[outcome].sum())
        lo, hi = proportion_ci(events, n)
        label = "Missing" if pd.isna(level) else str(level)
        rows.append(
            {
                "category": label,
                "n": n,
                "cases": events,
                "rate": events / n if n else np.nan,
                "ci_lower": lo,
                "ci_upper": hi,
            }
        )
    table = pd.DataFrame(rows)
    if order:
        ranking = {name: idx for idx, name in enumerate(order)}
        table["sort_key"] = table["category"].map(ranking)
        table = table.sort_values("sort_key", na_position="last").drop(columns="sort_key")
    return table.reset_index(drop=True)


def missing_profile(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    pieces = []
    for col in columns:
        mask = frame[col].isna()
        pieces.append(
            {
                "field": col,
                "missing_n": int(mask.sum()),
                "missing_pct": 100 * mask.mean(),
                "htn_pct_when_missing": 100 * frame.loc[mask, "has_htn_label"].mean()
                if mask.any()
                else np.nan,
                "htn_pct_when_present": 100 * frame.loc[~mask, "has_htn_label"].mean()
                if (~mask).any()
                else np.nan,
            }
        )
    return pd.DataFrame(pieces)


def filter_population(
    frame: pd.DataFrame,
    *,
    gender: str = "Everyone",
    age_group: str = "Everyone",
) -> pd.DataFrame:
    out = frame
    if gender != "Everyone":
        out = out[out["Gender"] == gender]
    if age_group != "Everyone":
        out = out[out["age_group"].astype(str) == age_group]
    return out


def headline_metrics(frame: pd.DataFrame) -> dict[str, float | int]:
    return {
        "patients": len(frame),
        "htn_cases": int(frame["has_htn_label"].sum()),
        "htn_share": float(frame["has_htn_label"].mean()),
        "nice_visit_share": float(frame["visit_meets_140_90"].mean()),
        "median_age": float(frame["Age"].median()),
        "women": int(frame["Gender"].eq("Female").sum()),
        "men": int(frame["Gender"].eq("Male").sum()),
        "alcohol_missing": int(frame["Alcohol_Consumption"].isna().sum()),
    }
# Intervals are for group rates on the dashboard, not for one patient.

# rate_by_category returns the group size with each hypertension rate.

