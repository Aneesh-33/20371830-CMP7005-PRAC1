"""Streamlit population browser for the clinic hypertension extract.

Run: streamlit run app.py
"""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from src.clinic_data import (
    ACTIVITY_LEVELS,
    AGE_BANDS,
    SALT_LEVELS,
    apply_filters,
    load_patients,
    population_summary,
    prepare,
    prevalence_table,
)

st.set_page_config(page_title="Clinic hypertension review", layout="wide")

FACTORS = [
    {
        "label": "Salt intake",
        "column": "salt_status",
        "order": ["Low", "Normal", "High", "Very High", "Not recorded"],
        "note": (
            "Salt shows the steepest lifestyle gradient on this list. The four "
            "recorded salt groups have similar mean age, so the pattern is not "
            "simply older patients eating more salt. Very high salt remains much "
            "higher than normal after age and sex are adjusted in the notebook."
        ),
    },
    {
        "label": "Physical activity",
        "column": "Physical_Activity",
        "order": ACTIVITY_LEVELS,
        "note": (
            "Sedentary patients are older than active ones, so part of the crude "
            "gap is age. After adjustment, sedentary work still associates with "
            "higher odds than moderate activity."
        ),
    },
    {
        "label": "Smoking status",
        "column": "Smoking_Status",
        "order": ["Never", "Former", "Current"],
        "note": (
            "Former smokers look worst on a crude bar chart because they are "
            "older on average. Once age and sex are held constant, former smoking "
            "does not add signal; current smoking still carries a modest association."
        ),
    },
    {
        "label": "Alcohol",
        "column": "alcohol_status",
        "order": ["Occasional", "Moderate", "Heavy", "Not recorded"],
        "note": (
            "More than a quarter of patients have no alcohol status. Treat blanks "
            "as missing information, not light drinking. Among those with a "
            "record, heavier use tends to sit above occasional use after age "
            "and sex are adjusted."
        ),
    },
    {
        "label": "Stress level",
        "column": "stress_status",
        "order": ["Low", "Moderate", "High", "Very High", "Not recorded"],
        "note": (
            "Crude bars understate very high stress. In the adjusted model, very "
            "high stress against low stress remains one of the stronger lifestyle "
            "signals."
        ),
    },
    {
        "label": "Family history",
        "column": "Family_History_HTN",
        "order": ["No", "Yes"],
        "note": (
            "Yes is higher inside every age band, not only among older patients. "
            "Shared genes, shared households, and shared screening habits cannot "
            "be separated in this file."
        ),
    },
    {
        "label": "BMI class",
        "column": "bmi_class",
        "order": ["Underweight", "Healthy", "Overweight", "Obese I", "Obese II+"],
        "note": (
            "WHO adult classes. Underweight is a small group; interpret the bar "
            "with caution. Higher BMI classes trend toward higher prevalence."
        ),
    },
    {
        "label": "Waist band",
        "column": "waist_band",
        "order": ["Below threshold", "Increased", "Substantially increased"],
        "note": (
            "IDF Europid thresholds without ethnicity in the file. Waist tracks BMI "
            "closely; the notebook finds little extra information once BMI and "
            "sex are already in the model."
        ),
    },
    {
        "label": "Fasting glucose",
        "column": "glucose_band",
        "order": ["Under 100", "100 to 125", "126 or above"],
        "note": (
            "Teaching bands only, not a diabetes label. The top band is small; "
            "check n on the bar before quoting a percentage."
        ),
    },
    {
        "label": "Lifestyle count (0–4)",
        "column": "lifestyle_count",
        "order": ["0", "1", "2", "3", "4"],
        "note": (
            "Counts high/very high salt, sedentary/light activity, current "
            "smoking, and very high stress. Patients missing salt or stress are "
            "excluded from this count rather than scored as zero."
        ),
    },
]


@st.cache_data
def clinic_list():
    return prepare(load_patients())


def bar_chart(table, title: str) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=table["level"].astype(str),
            y=table["prevalence"] * 100,
            error_y=dict(
                type="data",
                array=(table["ci_high"] - table["prevalence"]) * 100,
                arrayminus=(table["prevalence"] - table["ci_low"]) * 100,
                thickness=1.2,
                width=4,
            ),
            text=[
                f"{p:.0f}%<br>n={n}"
                for p, n in zip(table["prevalence"] * 100, table["n"])
            ],
            textposition="outside",
            marker_color="#2a6f97",
            cliponaxis=False,
        )
    )
    fig.update_layout(
        title=title,
        template="plotly_white",
        yaxis_title="Recorded hypertension (%)",
        yaxis_range=[0, 115],
        height=450,
    )
    return fig


def age_sex_chart(frame) -> go.Figure:
    colours = {"Female": "#2a6f97", "Male": "#e76f51"}
    fig = go.Figure()
    for sex in ["Female", "Male"]:
        tab = prevalence_table(frame[frame["Gender"] == sex], "age_band", AGE_BANDS)
        fig.add_bar(
            name=sex,
            x=tab["level"],
            y=tab["prevalence"] * 100,
            marker_color=colours[sex],
            text=[f"{v:.0f}%" for v in tab["prevalence"] * 100],
            textposition="outside",
        )
    fig.update_layout(
        barmode="group",
        template="plotly_white",
        yaxis_title="Recorded hypertension (%)",
        yaxis_range=[0, 100],
        height=420,
        legend_title="Sex",
    )
    return fig


def salt_activity_heatmap(frame) -> go.Figure:
    subset = frame.dropna(subset=["Salt_Intake", "Physical_Activity"])
    means = (
        subset.pivot_table(
            index="Salt_Intake", columns="Physical_Activity", values="htn", aggfunc="mean"
        )
        .reindex(index=SALT_LEVELS, columns=ACTIVITY_LEVELS)
    )
    counts = (
        subset.pivot_table(
            index="Salt_Intake", columns="Physical_Activity", values="htn", aggfunc="size"
        )
        .reindex(index=SALT_LEVELS, columns=ACTIVITY_LEVELS)
        .fillna(0)
    )
    text = [
        [
            f"{means.loc[s, a] * 100:.0f}%<br>n={int(counts.loc[s, a])}"
            if counts.loc[s, a]
            else ""
            for a in ACTIVITY_LEVELS
        ]
        for s in SALT_LEVELS
    ]
    fig = go.Figure(
        go.Heatmap(
            z=means.values * 100,
            x=ACTIVITY_LEVELS,
            y=SALT_LEVELS,
            text=text,
            texttemplate="%{text}",
            colorscale="Teal",
            zmin=0,
            zmax=80,
            colorbar=dict(title="%"),
        )
    )
    fig.update_layout(
        template="plotly_white",
        height=400,
        xaxis_title="Physical activity",
        yaxis_title="Salt intake",
    )
    return fig


patients = clinic_list()
summary = population_summary(patients)

st.title("Hypertension patterns — clinic population")
st.markdown(
    "For GPs and practice nurses reviewing **aggregate** patterns. "
    "**Not** for diagnosing or scoring an individual patient."
)

st.header("Section 1 — Data overview")
cols = st.columns(4)
cols[0].metric("Patients", f"{summary['n']:,}")
cols[1].metric("Hypertension label (Yes)", f"{summary['htn_rate']:.1%}")
cols[2].metric("Reading ≥140/90 mmHg", f"{summary['at_140_rate']:.1%}")
cols[3].metric("Median age", f"{summary['age_median']:.1f} y")

st.plotly_chart(age_sex_chart(patients), use_container_width=True)

with st.expander("Preprocessing decisions that affect what you see"):
    st.markdown(
        f"""
- **Label:** `Hypertension` is Yes for stage 1 or stage 2 BP categories on the
  2017 ACC/AHA scheme; Normal and Elevated are No. BP readings are **not**
  offered below as predictors of that label.
- **35% vs 12%:** {summary['htn_rate']:.1%} carry the supplied Yes label;
  {summary['at_140_rate']:.1%} meet ≥140/90 on this single visit (closer to a
  NICE-style clinic threshold discussion).
- **Alcohol:** {summary['alcohol_missing_n']:,} rows lack drinking status —
  shown as *Not recorded*, not imputed.
- **No scaling** was applied; clinically unusual but possible lab values were retained.
        """
    )

st.header("Section 2 — Explore patterns")
st.caption("Filters apply to both charts in this section.")

f1, f2, f3 = st.columns(3)
sex = f1.selectbox("Sex", ["All", "Female", "Male"])
age = f2.selectbox("Age band", ["All", *AGE_BANDS])
choice = f3.selectbox("Characteristic", FACTORS, format_func=lambda x: x["label"])

subset = apply_filters(patients, sex=sex, age_band=age)
st.write(f"Filtered n = {len(subset):,} (hypertension Yes: {int(subset['htn'].sum()):,})")

if len(subset) == 0:
    st.warning("No patients match this filter.")
else:
    chart_data = subset.copy()
    if choice["column"] == "lifestyle_count":
        chart_data = chart_data.dropna(subset=["lifestyle_count"]).copy()
        chart_data["lifestyle_count"] = chart_data["lifestyle_count"].astype(int).astype(str)
    tab = prevalence_table(chart_data, choice["column"], choice["order"])
    title = f"{choice['label']} — {sex}, {age}"
    st.plotly_chart(bar_chart(tab, title), use_container_width=True)
    small = tab[tab["n"] < 50]
    if not small.empty:
        st.warning("Some groups have n < 50; treat those bars cautiously.")
    st.info(choice["note"])

st.subheader("Salt × physical activity")
if len(subset):
    st.plotly_chart(salt_activity_heatmap(subset), use_container_width=True)

st.divider()
st.caption(
    "Limitations: cross-sectional single list, no treatment or ethnicity fields, "
    "complete-case modelling drops rows with missing labs. See the Jupyter notebook "
    "for adjusted models and full interpretation."
)