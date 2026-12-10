"""Patient-list loading and derived fields for notebook and Streamlit.

Both entry points call ``prepare()`` so banding and label logic stay aligned.
Blood-pressure derivatives exist for validation and overview text only; they
must not be treated as predictors of the hypertension label in models.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_DIR / "data" / "hypertension_dataset.csv"

AGE_BANDS = ["18-39", "40-49", "50-59", "60-69", "70+"]
BMI_CLASSES = ["Underweight", "Healthy", "Overweight", "Obese I", "Obese II+"]
WAIST_BANDS = ["Below threshold", "Increased", "Substantially increased"]
GLUCOSE_BANDS = ["Under 100", "100 to 125", "126 or above"]
CHOLESTEROL_BANDS = ["Under 200", "200 to 239", "240 or above"]
SLEEP_BANDS = ["Under 6", "6 to 6.9", "7 to 8.9", "9 or more"]
SALT_LEVELS = ["Low", "Normal", "High", "Very High"]
ACTIVITY_LEVELS = ["Sedentary", "Light", "Moderate", "Active"]
STRESS_LEVELS = ["Low", "Moderate", "High", "Very High"]
SMOKING_LEVELS = ["Never", "Former", "Current"]
ALCOHOL_LEVELS = ["Occasional", "Moderate", "Heavy"]

LIFESTYLE_ITEMS = ("higher_salt", "lower_activity", "current_smoking", "very_high_stress")


def load_patients(path: Path | None = None) -> pd.DataFrame:
    source = Path(path) if path is not None else DATA_PATH
    patients = pd.read_csv(source)
    required = [
        "Age",
        "Gender",
        "BMI",
        "Waist_Circumference_cm",
        "Salt_Intake",
        "Physical_Activity",
        "Alcohol_Consumption",
        "Smoking_Status",
        "Stress_Level",
        "Sleep_Hours",
        "Family_History_HTN",
        "Creatinine_mg_dL",
        "Fasting_Glucose_mg_dL",
        "Cholesterol_mg_dL",
        "Systolic_BP_mmHg",
        "Diastolic_BP_mmHg",
        "BP_Category",
        "Hypertension",
    ]
    missing = [name for name in required if name not in patients.columns]
    if missing:
        raise ValueError(f"Dataset is missing columns: {missing}")
    return patients


def bp_category_from_readings(systolic: pd.Series, diastolic: pd.Series) -> pd.Series:
    """Single-visit 2017 ACC/AHA category from mmHg readings (Whelton et al., 2018)."""
    sbp = systolic.to_numpy()
    dbp = diastolic.to_numpy()
    labels = np.full(len(sbp), "Unclassified", dtype=object)
    stage2 = (sbp >= 140) | (dbp >= 90)
    stage1 = ((sbp >= 130) | (dbp >= 80)) & ~stage2
    elevated = (sbp >= 120) & (sbp <= 129) & (dbp < 80)
    normal = (sbp < 120) & (dbp < 80)
    labels[normal] = "Normal"
    labels[elevated] = "Elevated"
    labels[stage1] = "Stage 1 Hypertension"
    labels[stage2] = "Stage 2 Hypertension"
    return pd.Series(labels, index=systolic.index)


def _waist_band(gender: str, waist: float):
    """IDF Europid waist bands; ethnicity is not recorded in this extract."""
    if pd.isna(waist):
        return pd.NA
    if gender == "Male":
        if waist < 94:
            return "Below threshold"
        if waist < 102:
            return "Increased"
        return "Substantially increased"
    if gender == "Female":
        if waist < 80:
            return "Below threshold"
        if waist < 88:
            return "Increased"
        return "Substantially increased"
    return pd.NA


def prepare(patients: pd.DataFrame) -> pd.DataFrame:
    """Add analysis columns without scaling any continuous measure."""
    out = patients.copy()
    out["htn"] = out["Hypertension"].eq("Yes").astype(int)
    out["age_band"] = pd.cut(
        out["Age"],
        bins=[0, 40, 50, 60, 70, 200],
        right=False,
        labels=AGE_BANDS,
    )
    out["bmi_class"] = pd.cut(
        out["BMI"],
        bins=[0, 18.5, 25, 30, 35, 100],
        right=False,
        labels=BMI_CLASSES,
    )
    out["waist_band"] = [
        _waist_band(g, w) for g, w in zip(out["Gender"], out["Waist_Circumference_cm"])
    ]
    out["waist_band"] = pd.Categorical(out["waist_band"], categories=WAIST_BANDS, ordered=True)
    out["glucose_band"] = pd.cut(
        out["Fasting_Glucose_mg_dL"],
        bins=[0, 100, 126, 500],
        right=False,
        labels=GLUCOSE_BANDS,
    )
    out["cholesterol_band"] = pd.cut(
        out["Cholesterol_mg_dL"],
        bins=[0, 200, 240, 600],
        right=False,
        labels=CHOLESTEROL_BANDS,
    )
    out["sleep_band"] = pd.cut(
        out["Sleep_Hours"],
        bins=[0, 6, 7, 9, 24],
        right=False,
        labels=SLEEP_BANDS,
    )
    out["pulse_pressure"] = out["Systolic_BP_mmHg"] - out["Diastolic_BP_mmHg"]
    out["bp_category_rebuilt"] = bp_category_from_readings(
        out["Systolic_BP_mmHg"], out["Diastolic_BP_mmHg"]
    )
    out["reading_at_or_above_140_90"] = (
        (out["Systolic_BP_mmHg"] >= 140) | (out["Diastolic_BP_mmHg"] >= 90)
    ).astype(int)

    out["salt_status"] = out["Salt_Intake"].fillna("Not recorded")
    out["stress_status"] = out["Stress_Level"].fillna("Not recorded")
    out["alcohol_status"] = out["Alcohol_Consumption"].fillna("Not recorded")

    out["higher_salt"] = out["Salt_Intake"].map(
        {"Low": 0, "Normal": 0, "High": 1, "Very High": 1}
    )
    out["lower_activity"] = out["Physical_Activity"].map(
        {"Sedentary": 1, "Light": 1, "Moderate": 0, "Active": 0}
    )
    out["current_smoking"] = out["Smoking_Status"].map(
        {"Never": 0, "Former": 0, "Current": 1}
    )
    out["very_high_stress"] = out["Stress_Level"].map(
        {"Low": 0, "Moderate": 0, "High": 0, "Very High": 1}
    )
    flag_frame = out.loc[:, list(LIFESTYLE_ITEMS)]
    out["lifestyle_count"] = flag_frame.sum(axis=1, min_count=len(LIFESTYLE_ITEMS))
    return out


def wilson_interval(events: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n <= 0:
        return (np.nan, np.nan)
    p = events / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return (centre - half, centre + half)


def prevalence_table(
    frame: pd.DataFrame, column: str, order: list | None = None
) -> pd.DataFrame:
    rows = []
    for level, group in frame.groupby(column, dropna=False, observed=False):
        n = int(len(group))
        events = int(group["htn"].sum())
        low, high = wilson_interval(events, n)
        label = "Not recorded" if pd.isna(level) else str(level)
        rows.append(
            {
                "level": label,
                "n": n,
                "events": events,
                "prevalence": events / n if n else np.nan,
                "ci_low": low,
                "ci_high": high,
            }
        )
    table = pd.DataFrame(rows)
    if order is not None:
        rank = {str(x): i for i, x in enumerate(order)}
        table["_sort"] = table["level"].map(rank)
        table = table.sort_values("_sort", na_position="last").drop(columns="_sort")
    return table[table["n"] > 0].reset_index(drop=True)


def missingness_table(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    rows = []
    for col in columns:
        miss = frame[col].isna()
        rows.append(
            {
                "variable": col,
                "n_missing": int(miss.sum()),
                "pct_missing": 100 * float(miss.mean()),
                "htn_pct_when_missing": 100 * float(frame.loc[miss, "htn"].mean())
                if miss.any()
                else np.nan,
                "htn_pct_when_present": 100 * float(frame.loc[~miss, "htn"].mean())
                if (~miss).any()
                else np.nan,
            }
        )
    return pd.DataFrame(rows)


def apply_filters(frame: pd.DataFrame, sex: str = "All", age_band: str = "All") -> pd.DataFrame:
    out = frame
    if sex != "All":
        out = out[out["Gender"] == sex]
    if age_band != "All":
        out = out[out["age_band"].astype(str) == age_band]
    return out


def population_summary(frame: pd.DataFrame) -> dict:
    return {
        "n": int(len(frame)),
        "htn_n": int(frame["htn"].sum()),
        "htn_rate": float(frame["htn"].mean()),
        "at_140_n": int(frame["reading_at_or_above_140_90"].sum()),
        "at_140_rate": float(frame["reading_at_or_above_140_90"].mean()),
        "elevated_n": int(frame["BP_Category"].eq("Elevated").sum()),
        "elevated_rate": float(frame["BP_Category"].eq("Elevated").mean()),
        "age_median": float(frame["Age"].median()),
        "age_min": float(frame["Age"].min()),
        "age_max": float(frame["Age"].max()),
        "female_n": int(frame["Gender"].eq("Female").sum()),
        "male_n": int(frame["Gender"].eq("Male").sum()),
        "alcohol_missing_n": int(frame["Alcohol_Consumption"].isna().sum()),
    }