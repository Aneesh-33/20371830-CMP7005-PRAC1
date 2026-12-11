"""CSV loading and schema checks for the hypertension coursework extract."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PACKAGE_ROOT = Path(__file__).resolve().parent
DEFAULT_CSV = PACKAGE_ROOT.parent / "data" / "hypertension_dataset.csv"

SCHEMA = (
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
)


def read_extract(csv_path: Path | None = None) -> pd.DataFrame:
    path = csv_path or DEFAULT_CSV
    frame = pd.read_csv(path)
    absent = [col for col in SCHEMA if col not in frame.columns]
    if absent:
        raise ValueError(f"Unexpected dataset columns; missing: {absent}")
    return frame
# The CSV sits in data/ next to the project, not inside src/.

# read_extract checks the expected clinic columns before analysis starts.

