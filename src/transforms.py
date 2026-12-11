"""Feature construction for EDA (no standardisation — brief requirement)."""

from __future__ import annotations

import numpy as np
import pandas as pd

# Wider primary-care age groups (differs from decade-style bands used elsewhere).
AGE_GROUP_LABELS = ["Under 45", "45-54", "55-64", "65-74", "75+"]

ACTIVITY_ORDER = ["Sedentary", "Light", "Moderate", "Active"]
SALT_ORDER = ["Low", "Normal", "High", "Very High"]


def acc_aha_label(sbp: pd.Series, dbp: pd.Series) -> pd.Series:
    """Map mmHg readings to 2017 ACC/AHA category labels."""
    sys = sbp.to_numpy(dtype=float)
    dia = dbp.to_numpy(dtype=float)
    out = np.full(len(sys), "Unknown", dtype=object)
    stage2 = (sys >= 140) | (dia >= 90)
    stage1 = ((sys >= 130) | (dia >= 80)) & ~stage2
    elevated = (sys >= 120) & (sys < 130) & (dia < 80)
    normal = (sys < 120) & (dia < 80)
    out[normal] = "Normal"
    out[elevated] = "Elevated"
    out[stage1] = "Stage 1 Hypertension"
    out[stage2] = "Stage 2 Hypertension"
    return pd.Series(out, index=sbp.index)


def enrich(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a working copy with derived columns for analysis and the dashboard."""
    data = frame.copy()
    data["has_htn_label"] = data["Hypertension"].eq("Yes").astype(int)
    data["age_group"] = pd.cut(
        data["Age"],
        bins=[0, 45, 55, 65, 75, 120],
        right=False,
        labels=AGE_GROUP_LABELS,
    )
    data["bmi_zone"] = pd.cut(
        data["BMI"],
        bins=[0, 18.5, 25, 30, 35, 200],
        right=False,
        labels=["Under 18.5", "18.5-24.9", "25-29.9", "30-34.9", "35+"],
    )
    data["glucose_tier"] = pd.cut(
        data["Fasting_Glucose_mg_dL"],
        bins=[0, 100, 126, 400],
        right=False,
        labels=["<100", "100-125", "126+"],
    )
    data["creatinine_tier"] = pd.cut(
        data["Creatinine_mg_dL"],
        bins=[0, 0.7, 1.1, 3.0],
        right=False,
        labels=["Low", "Mid", "High"],
    )
    data["derived_bp_class"] = acc_aha_label(
        data["Systolic_BP_mmHg"], data["Diastolic_BP_mmHg"]
    )
    data["visit_meets_140_90"] = (
        (data["Systolic_BP_mmHg"] >= 140) | (data["Diastolic_BP_mmHg"] >= 90)
    ).astype(int)

    # Categorical displays — never impute alcohol as a drinking level.
    data["Alcohol_display"] = data["Alcohol_Consumption"].fillna("Missing in record")
    data["Stress_display"] = data["Stress_Level"].fillna("Missing in record")
    data["Salt_display"] = data["Salt_Intake"].fillna("Missing in record")

    data["salt_score"] = data["Salt_Intake"].map(
        {"Low": 0, "Normal": 1, "High": 2, "Very High": 3}
    )
    data["activity_score"] = data["Physical_Activity"].map(
        {"Sedentary": 0, "Light": 1, "Moderate": 2, "Active": 3}
    )

    # Three-item behaviour tally (distinct definition from other submissions).
    data["behaviour_points"] = (
        data["Salt_Intake"].isin(["High", "Very High"]).astype("Int64")
        + data["Physical_Activity"].isin(["Sedentary", "Light"]).astype("Int64")
        + data["Smoking_Status"].eq("Current").astype("Int64")
    )

    data["waist_high"] = np.where(
        data["Gender"].eq("Male"),
        data["Waist_Circumference_cm"] >= 102,
        data["Waist_Circumference_cm"] >= 88,
    )
    return data
# Derived fields stay in original units; nothing is scaled.

# enrich adds age groups and display fields without scaling any measure.

