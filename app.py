"""Streamlit dashboard — CMP7005 hypertension population review (not clinical diagnosis)."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

from src import (
    AGE_GROUP_LABELS,
    ACTIVITY_ORDER,
    SALT_ORDER,
    enrich,
    filter_population,
    headline_metrics,
    rate_by_category,
    read_extract,
)

st.set_page_config(page_title="HTN population dashboard", layout="wide")
sns.set_theme(style="ticks", palette="colorblind")

EXPLORER_DIMS = {
    "Salt (recorded levels)": ("Salt_display", SALT_ORDER + ["Missing in record"]),
    "Activity level": ("Physical_Activity", ACTIVITY_ORDER),
    "Smoking": ("Smoking_Status", ["Never", "Former", "Current"]),
    "Alcohol (as recorded)": (
        "Alcohol_display",
        ["Occasional", "Moderate", "Heavy", "Missing in record"],
    ),
    "Stress (as recorded)": (
        "Stress_display",
        ["Low", "Moderate", "High", "Very High", "Missing in record"],
    ),
    "Family history": ("Family_History_HTN", ["No", "Yes"]),
    "BMI zone": (
        "bmi_zone",
        ["Under 18.5", "18.5-24.9", "25-29.9", "30-34.9", "35+"],
    ),
    "Glucose tier": ("glucose_tier", ["<100", "100-125", "126+"]),
    "Behaviour score (0-3)": ("behaviour_points", ["0", "1", "2", "3"]),
}

CONTEXT_NOTES = {
    "Salt (recorded levels)": (
        "Ordered salt categories show the steepest lifestyle spread on this panel. "
        "Compare bands within the same age group using the sidebar filters."
    ),
    "Smoking": (
        "Former smokers often look worse in a whole-list bar chart because they "
        "tend to be older. Filter to a single age group before discussing smoking "
        "with patients."
    ),
    "Alcohol (as recorded)": (
        "Missing alcohol status is common and is not equivalent to light drinking. "
        "Those rows are kept visible as their own category."
    ),
    "Behaviour score (0-3)": (
        "Sum of high/very high salt, low activity (sedentary or light), and "
        "current smoking. This is a teaching composite, not a validated clinical score."
    ),
}


@st.cache_data(show_spinner="Loading anonymised extract…")
def working_frame() -> pd.DataFrame:
    return enrich(read_extract())


data = working_frame()
metrics = headline_metrics(data)

st.title("Primary-care hypertension — population dashboard")
st.caption(
    "Educational tool for pattern review on an anonymised 5,000-patient list. "
    "It must not be used to label or predict hypertension for an individual."
)

view = st.sidebar.radio("Screen", ["Population snapshot", "Group comparison"])
gender_pick = st.sidebar.selectbox("Restrict gender", ["Everyone", "Female", "Male"])
age_pick = st.sidebar.selectbox("Restrict age group", ["Everyone", *AGE_GROUP_LABELS])
subset = filter_population(data, gender=gender_pick, age_group=age_pick)
st.sidebar.metric("Patients in filter", f"{len(subset):,}")

if view == "Population snapshot":
    st.subheader("Who is on this list?")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Hypertension label = Yes", f"{metrics['htn_share']:.1%}")
    c2.metric("Visit ≥ 140/90 mmHg", f"{metrics['nice_visit_share']:.1%}")
    c3.metric("Median age", f"{metrics['median_age']:.0f} y")
    c4.metric("Women / men", f"{metrics['women']:,} / {metrics['men']:,}")

    st.markdown(
        f"""
**How the outcome is coded.** The supplied `Hypertension` flag is **Yes** when the
visit category is stage 1 or stage 2 on the ACC/AHA 2017 scheme. Elevated readings
are coded **No** in this file. That is why **{metrics['htn_share']:.1%}** labelled
hypertension is not the same as **{metrics['nice_visit_share']:.1%}** meeting
140/90 mmHg on this single measurement.

**Blood pressure readings are intentionally excluded** from the comparison dropdown:
they define the label and cannot explain it without circular reasoning.

**Alcohol:** {metrics['alcohol_missing']:,} patients lack a drinking status; they are
not imputed.
        """
    )

    fig, ax = plt.subplots(figsize=(8, 4))
    age_htn = (
        subset.groupby(["age_group", "Gender"], observed=True)["has_htn_label"]
        .mean()
        .unstack(fill_value=0)
        .reindex(AGE_GROUP_LABELS)
    )
    age_htn.plot(kind="bar", ax=ax, width=0.85)
    ax.set_ylabel("Share with Hypertension = Yes")
    ax.set_xlabel("Age group")
    ax.legend(title="Sex")
    ax.set_ylim(0, 1)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

else:
    st.subheader("Compare groups inside your filter")
    dim = st.selectbox("Break down by", list(EXPLORER_DIMS.keys()))
    col_name, level_order = EXPLORER_DIMS[dim]

    chart_df = subset.copy()
    if col_name == "behaviour_points":
        chart_df = chart_df.dropna(subset=["behaviour_points"]).copy()
        chart_df["behaviour_points"] = chart_df["behaviour_points"].astype(int).astype(str)

    table = rate_by_category(chart_df, col_name, order=level_order)
    if table.empty:
        st.warning("No data for this filter.")
        st.stop()

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(table["category"], table["rate"], yerr=[
        table["rate"] - table["ci_lower"],
        table["ci_upper"] - table["rate"],
    ], capsize=3, color="#4c72b0")
    for idx, row in table.iterrows():
        ax.text(idx, row["rate"] + 0.02, f"n={int(row['n'])}", ha="center", fontsize=8)
    ax.set_ylabel("Hypertension label = Yes (proportion)")
    ax.set_ylim(0, min(1.05, table["rate"].max() + 0.15))
    plt.xticks(rotation=20, ha="right")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    tiny = table[table["n"] < 50]
    if not tiny.empty:
        st.warning("Groups with fewer than 50 patients should not drive policy discussions.")

    if dim in CONTEXT_NOTES:
        st.info(CONTEXT_NOTES[dim])

    st.subheader("Activity × salt (counts in cells)")
    cross = subset.dropna(subset=["Salt_Intake", "Physical_Activity"])
    if cross.empty:
        st.write("No complete salt/activity pairs in this filter.")
    else:
        pivot_n = pd.crosstab(cross["Salt_Intake"], cross["Physical_Activity"])
        pivot_rate = pd.crosstab(
            cross["Salt_Intake"],
            cross["Physical_Activity"],
            values=cross["has_htn_label"],
            aggfunc="mean",
        )
        fig, ax = plt.subplots(figsize=(7, 4))
        sns.heatmap(pivot_rate.reindex(index=SALT_ORDER, columns=ACTIVITY_ORDER), annot=pivot_n, fmt="d", cmap="crest", ax=ax)
        ax.set_title("Mean outcome (colour) with patient count (annotation)")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

st.divider()
# Disclaimer footer for clinical users
st.caption("Cross-sectional extract — adjust findings are in the Jupyter notebook (statsmodels / scipy tests).")

# Sidebar filters must use the same age groups as the notebook.

# Sidebar filters must use the same age groups as the notebook.

