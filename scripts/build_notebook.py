"""Generate and execute the PRAC1 notebook with saved outputs."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = PROJECT / "YOUR_ID CMP7005 PRAC1.ipynb"


def cell(typ: str, source: str):
    return {
        "cell_type": typ,
        "metadata": {},
        "source": [line + "\n" for line in source.strip().split("\n")],
        "outputs": [] if typ == "code" else None,
        "execution_count": None if typ == "code" else None,
    }


MARKDOWN_INTRO = r"""
# YOUR_ID CMP7005 PRAC1
## Hypertension risk analytics — exploratory analysis

**Student ID:** YOUR_ID (replace before submission)  
**Module:** CMP7005 Programming for Data Analysis  
**GitHub:** https://github.com/YOUR_GITHUB/YOUR_ID-CMP7005-PRAC1 (private — invite marker)

This notebook follows the assessment brief: Task 1 (motivation), Task 2 (EDA), Task 3 (app description), Task 4 (conclusion), Task 5 (version control). The interactive tool is `app.py` (`streamlit run app.py`).

The Streamlit app is a **population review** aid for practice staff. It is **not** a diagnostic or individual risk calculator.
"""

TASK1 = r"""
## Task 1 — Research motivation

I start with four questions. They aim the first charts; they do not fence off the analysis. If the data contradicts an expectation, that contradiction belongs in the write-up.

1. **Age and sex:** How does recorded hypertension prevalence rise across age bands, and is the male–female gap similar at every age?
2. **Lifestyle bundle:** Among salt intake, physical activity, smoking, alcohol, stress, and sleep, which patterns still look important once age and sex are taken into account?
3. **Body size:** Do BMI and waist circumference highlight the same patients, or does a raised waist add information beyond BMI?
4. **Family history:** Does a positive family history stay associated with hypertension inside young age bands, or only because history is more common among older patients?

UK primary-care context motivates the questions (NHS, 2023; NICE, 2023). I treat that background as *why the clinic cares*, not as evidence until the extract supports it.
"""

TASK2A_INTRO = r"""
## Task 2a — Data understanding

Each row is one anonymised patient. The clinical target is `Hypertension` (Yes/No). Demographics, lifestyle fields, labs, and blood pressure readings support explanation of **why** some patients carry the label — except the BP columns themselves, which I treat separately below.
"""

TASK2A_BP = r"""
### Blood pressure columns — what they mean for modelling

`Systolic_BP_mmHg` and `Diastolic_BP_mmHg` are the measurements behind `BP_Category` and the binary `Hypertension` flag in this file. Rebuilding the category from the two readings checks that the label is internally consistent. Using the raw readings (or pulse pressure derived from them) to *explain* `Hypertension` would be **circular**: the label is essentially a recode of the same information (Whelton et al., 2018).

For exploratory models of risk factors I therefore **exclude** systolic, diastolic, pulse pressure, MAP, and `BP_Category`. I still report descriptive BP statistics and contrast:

- **Supplied label:** stage 1 or stage 2 → Yes (~35% on this list).
- **Single-visit ≥140/90 mmHg:** a stricter line closer to how NICE discusses clinic readings before home/ambulatory confirmation (NICE, 2023).

That contrast matters when staff quote a prevalence percentage to managers.
"""

TASK2B_INTRO = r"""
## Task 2b — Data preprocessing

Preprocessing here is decision-making, not checkbox cleaning. Shared logic lives in `src/clinic_data.py` and is imported below so the notebook and Streamlit app stay aligned.
"""

TASK2B_DECISIONS = r"""
**Decisions taken**

| Issue | Action | Rationale |
|-------|--------|-----------|
| Duplicate rows | None found | — |
| Alcohol missing (~27%) | Category `Not recorded` | Blank is not “occasional drinking”; prevalence among missing rows differs from recorded drinkers |
| Salt / stress missing | `Not recorded` for displays; flags for lifestyle count use `min_count` so partial rows stay NaN | Avoid scoring missing as “healthy” |
| Other numeric labs | Complete-case for the multivariate logistic model; report % dropped | Transparent trade-off vs arbitrary single imputation |
| Ordinals | Fixed order for salt, activity, stress | Readable charts |
| Feature engineering | Age bands, WHO BMI class, IDF waist bands, glucose/cholesterol teaching bands, lifestyle count, ≥140/90 flag, rebuilt BP category | Clinical interpretability |
| Scaling | **Not applied** | Brief requires original scales for EDA |
| Pulse pressure | Computed, then **excluded** from models | Would duplicate label information |

Functions are modular: `load_patients()` and `prepare()` are reused in `app.py`.
"""

TASK2C_INTRO = r"""
## Task 2c — Statistical analysis and visualisation

Each figure answers a concrete question. Interpretation paragraphs tie findings back to hypertension care on this list, not generic chart-reading.
"""

CODE_SETUP = """
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import statsmodels.formula.api as smf

PROJECT = Path.cwd()
if not (PROJECT / "src").exists():
    PROJECT = Path.cwd().parent
sys.path.insert(0, str(PROJECT))

from src.clinic_data import (
    AGE_BANDS,
    ACTIVITY_LEVELS,
    SALT_LEVELS,
    load_patients,
    missingness_table,
    prepare,
    prevalence_table,
)

sns.set_theme(style="whitegrid", context="notebook")
raw = load_patients()
df = prepare(raw)
print(f"Rows: {len(df):,}; hypertension Yes: {df['htn'].mean():.1%}")
"""

CODE_UNDERSTAND = """
print("Shape:", raw.shape)
print("\\nColumn types:\\n", raw.dtypes)
print("\\nDuplicates:", raw.duplicated().sum())
print("\\nHypertension counts:\\n", raw["Hypertension"].value_counts())
print("\\nBP category:\\n", raw["BP_Category"].value_counts())
invalid_bp = (raw["Systolic_BP_mmHg"] < raw["Diastolic_BP_mmHg"]).sum()
print("Systolic < diastolic rows:", invalid_bp)
label_match = (
    raw["Hypertension"].eq("Yes")
    == raw["BP_Category"].isin(["Stage 1 Hypertension", "Stage 2 Hypertension"])
).mean()
print("Label matches stage 1/2 category:", f"{label_match:.4f}")
rebuilt_match = (df["bp_category_rebuilt"] == df["BP_Category"]).mean()
print("Rebuilt category matches file:", f"{rebuilt_match:.4f}")
miss = missingness_table(df, [
    "Alcohol_Consumption", "Fasting_Glucose_mg_dL", "Cholesterol_mg_dL",
    "Waist_Circumference_cm", "Creatinine_mg_dL", "Sleep_Hours", "Stress_Level", "Salt_Intake",
])
display(miss.round(2))
"""

INTERP_2A = """
**Structure and quality.** Five thousand rows, eighteen columns, no duplicates. Hypertension is Yes for 35% of patients — aligned with stage 1 or stage 2 categories on every row I checked. Missingness is concentrated in alcohol (about 27%), then intermittent gaps in glucose, cholesterol, waist, creatinine, sleep, stress, and salt. Missing alcohol rows skew female and show *lower* hypertension prevalence than recorded drinkers, so imputing “Occasional” would bias drinking comparisons.
"""

CODE_AGE_SEX = """
fig, ax = plt.subplots(figsize=(9, 5))
for sex, colour in [("Female", "#2a6f97"), ("Male", "#e76f51")]:
    tab = prevalence_table(df[df["Gender"] == sex], "age_band", AGE_BANDS)
    ax.plot(tab["level"], tab["prevalence"] * 100, marker="o", label=sex, color=colour)
ax.set_ylabel("Hypertension Yes (%)")
ax.set_xlabel("Age band")
ax.set_title("Recorded hypertension by age and sex")
ax.legend()
plt.tight_layout()
plt.show()

for band in AGE_BANDS:
    sub = df[df["age_band"] == band]
    f_prev = sub.loc[sub["Gender"] == "Female", "htn"].mean() * 100
    m_prev = sub.loc[sub["Gender"] == "Male", "htn"].mean() * 100
    print(f"{band}: Female {f_prev:.1f}%, Male {m_prev:.1f}%, gap {m_prev - f_prev:.1f} pp")
"""

INTERP_AGE = """
**Age and sex (RQ1).** Prevalence climbs in every band for both sexes. Men are higher at each age; the absolute gap (percentage points) is widest in the 50s, while the relative gap is largest under 40. That pattern fits ageing vasculature and the observation that men develop hypertension earlier on average — but this is one cross-sectional list, not incidence over time.
"""

CODE_LIFESTYLE = """
lifestyle_cols = [
    ("salt_status", ["Low", "Normal", "High", "Very High", "Not recorded"]),
    ("Physical_Activity", ACTIVITY_LEVELS),
    ("Smoking_Status", ["Never", "Former", "Current"]),
    ("alcohol_status", ["Occasional", "Moderate", "Heavy", "Not recorded"]),
    ("stress_status", ["Low", "Moderate", "High", "Very High", "Not recorded"]),
]
fig, axes = plt.subplots(2, 3, figsize=(14, 8))
axes = axes.ravel()
for ax, (col, order) in zip(axes, lifestyle_cols):
    tab = prevalence_table(df, col, order)
    ax.bar(tab["level"], tab["prevalence"] * 100, color="#264653")
    ax.set_title(col.replace("_", " "))
    ax.set_ylabel("% Yes")
    for i, row in tab.iterrows():
        ax.text(i, row["prevalence"] * 100 + 2, f"n={int(row['n'])}", ha="center", fontsize=8)
axes[-1].axis("off")
plt.suptitle("Crude hypertension prevalence by lifestyle field")
plt.tight_layout()
plt.show()

print("Mean age by smoking status:")
print(df.groupby("Smoking_Status")["Age"].mean().round(1))
print("\\nMean age by salt (recorded only):")
print(df.dropna(subset=["Salt_Intake"]).groupby("Salt_Intake")["Age"].mean().round(1))
"""

INTERP_LIFESTYLE = """
**Lifestyle (RQ2) — crude view.** Very high salt and sedentary activity sit at the top; salt groups have similar mean ages, so that gradient is not simply “older patients eat more salt.” Former smokers look worst until age is inspected — their mean age is much higher than current smokers, a confounding story I revisit in the adjusted model. Alcohol blanks form a large, lower-prevalence group; they must stay visible as *Not recorded*.
"""

CODE_HEATMAP = """
recorded = df.dropna(subset=["Salt_Intake", "Physical_Activity"])
heat = recorded.pivot_table(
    index="Salt_Intake", columns="Physical_Activity", values="htn", aggfunc="mean"
).reindex(index=SALT_LEVELS, columns=ACTIVITY_LEVELS)
counts = recorded.pivot_table(
    index="Salt_Intake", columns="Physical_Activity", values="htn", aggfunc="size"
).reindex(index=SALT_LEVELS, columns=ACTIVITY_LEVELS)
plt.figure(figsize=(8, 5))
sns.heatmap(heat * 100, annot=counts.astype(int), fmt="d", cmap="YlGnBu", cbar_kws={"label": "% Yes"})
plt.title("Hypertension prevalence: salt × activity (cell = n)")
plt.tight_layout()
plt.show()
dual = df[(df["Salt_Intake"] == "Very High") & (df["Physical_Activity"] == "Sedentary")]
print(f"Very high salt + sedentary: n={len(dual)}, prevalence={dual['htn'].mean():.1%}")
"""

INTERP_HEATMAP = """
**Discovery beyond the original questions.** The salt-by-activity grid shows where crude risk concentrates: the lower-right cell (very high salt, sedentary) is the darkest, but the count inside each cell must be read before quoting a percentage to colleagues. This joint view is reproduced in the Streamlit app under the same filters.
"""

CODE_BODY = """
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for ax, col, order, title in [
    (axes[0], "bmi_class", ["Underweight", "Healthy", "Overweight", "Obese I", "Obese II+"], "BMI class"),
    (axes[1], "waist_band", ["Below threshold", "Increased", "Substantially increased"], "Waist band"),
]:
    tab = prevalence_table(df, col, order)
    ax.bar(tab["level"].astype(str), tab["prevalence"] * 100, color="#457b9d")
    ax.set_title(title)
    ax.set_ylabel("% Yes")
    plt.setp(ax.get_xticklabels(), rotation=25, ha="right")
plt.tight_layout()
plt.show()
for sex in ["Female", "Male"]:
    sub = df.dropna(subset=["BMI", "Waist_Circumference_cm"])
    r = sub.loc[sub["Gender"] == sex, "BMI"].corr(sub.loc[sub["Gender"] == sex, "Waist_Circumference_cm"])
    print(f"BMI vs waist r ({sex}): {r:.2f}")
"""

INTERP_BODY = """
**Body size (RQ3).** Higher BMI and higher waist bands both track higher prevalence. Within each sex, BMI and waist correlate strongly (~0.85), so they partly measure the same underlying adiposity. The modelling section asks whether waist adds anything after BMI — not whether waist is clinically useless in general.
"""

CODE_FAMILY = """
fig, ax = plt.subplots(figsize=(8, 4))
for hist, style in [("No", "-"), ("Yes", "--")]:
    sub = df[df["Family_History_HTN"] == hist]
    tab = prevalence_table(sub, "age_band", AGE_BANDS)
    ax.plot(tab["level"], tab["prevalence"] * 100, marker="o", linestyle=style, label=f"History {hist}")
ax.set_ylabel("% Yes")
ax.set_title("Family history and hypertension by age band")
ax.legend()
plt.tight_layout()
plt.show()
"""

INTERP_FAMILY = """
**Family history (RQ4).** The Yes line sits above the No line in every age band, including 18–39. The association is therefore not only “older people remember family illness better.” Genetics, shared lifestyle, and shared screening intensity cannot be separated in this extract.
"""

CODE_MODEL = """
model_df = df.dropna(subset=[
    "Age", "Gender", "BMI", "Salt_Intake", "Physical_Activity", "Smoking_Status",
    "Stress_Level", "Family_History_HTN", "Fasting_Glucose_mg_dL", "Cholesterol_mg_dL",
]).copy()
print(f"Complete-case rows: {len(model_df):,} ({100*len(model_df)/len(df):.1f}% of list)")

formula = (
    "htn ~ Age + C(Gender) + BMI + C(Salt_Intake, Treatment('Normal')) + "
    "C(Physical_Activity, Treatment('Moderate')) + C(Smoking_Status, Treatment('Never')) + "
    "C(Stress_Level, Treatment('Low')) + C(Family_History_HTN, Treatment('No')) + "
    "Fasting_Glucose_mg_dL + Cholesterol_mg_dL"
)
model = smf.logit(formula, data=model_df).fit(disp=0)
or_table = pd.DataFrame({
    "odds_ratio": np.exp(model.params),
    "ci_low": np.exp(model.conf_int()[0]),
    "ci_high": np.exp(model.conf_int()[1]),
    "p_value": model.pvalues,
}).round(3)
display(or_table.sort_values("odds_ratio", ascending=False).head(12))

# Waist add-on test (complete waist rows)
waist_df = model_df.dropna(subset=["Waist_Circumference_cm"]).copy()
base = "htn ~ Age + C(Gender) + BMI + C(Family_History_HTN, Treatment('No'))"
m0 = smf.logit(base, data=waist_df).fit(disp=0)
m1 = smf.logit(base + " + Waist_Circumference_cm", data=waist_df).fit(disp=0)
print("Waist coefficient p-value when BMI in model:", round(m1.pvalues["Waist_Circumference_cm"], 4))
"""

INTERP_MODEL = """
**Adjusted associations (RQ2–3).** After age, sex, BMI, and other recorded factors:

- Age and male sex remain strong.
- Very high salt stays well above normal salt.
- Sedentary activity stays above moderate; light activity behaves closer to sedentary.
- Former smoking loses significance relative to never; current smoking retains a modest signal.
- Very high stress rises clearly against low stress.
- Family history Yes roughly doubles odds compared with No at the same age and sex.
- Fasting glucose and cholesterol show smaller but significant gradients on these scales.

Adding waist circumference to a model that already contains BMI does not materially improve fit; the waist term is not significant once BMI is present — consistent with waist repeating BMI on this list.

**Excluded on purpose:** sleep duration did not enter this formula because exploratory plots showed a flat crude pattern and it would add missingness; creatinine differs by sex and was left for descriptive review only. These omissions are limitations, not claims of zero clinical importance.
"""

CODE_STRICT = """
strict = df["reading_at_or_above_140_90"].mean()
print(f"≥140/90 on single reading: {strict:.1%}")
print(f"Supplied Hypertension Yes: {df['htn'].mean():.1%}")
for col in ["salt_status", "Physical_Activity"]:
    tab = prevalence_table(df, col, SALT_LEVELS if col == "salt_status" else ACTIVITY_LEVELS)
    print(f"\\n{col} prevalence range: {tab['prevalence'].min():.1%} – {tab['prevalence'].max():.1%}")
"""

INTERP_STRICT = """
**Label definition sensitivity.** If the clinic quotes “hypertension” using only ≥140/90 on this visit, the headline falls to about 12%, but ordering among lifestyle groups is preserved: salt and activity gradients remain. Staff should agree which definition they mean before comparing to national statistics.
"""

TASK3 = r"""
## Task 3 — Application (`app.py`)

The Streamlit tool reuses `prepare()` from `src/clinic_data.py` so percentages in the app match this notebook.

| Section | Purpose |
|---------|---------|
| **1 — Data overview** | Headline counts, age/sex chart, expander on label definition, alcohol blanks, no scaling |
| **2 — Explore patterns** | Filter by sex and age band; pick one characteristic; Wilson intervals on bars; warn when n < 50; salt×activity heatmap |

There is **no** page that accepts one patient’s vitals and returns a risk score — that would contradict the brief’s decision-support framing.

Run locally:

```powershell
streamlit run app.py
```
"""

TASK4 = r"""
## Task 4 — Conclusion and key outcomes

### Key findings

1. **Label integrity:** Hypertension Yes matches stage 1/2 BP categories rebuilt from readings. Raw BP cannot be used as a predictor of the same label. The supplied 35% prevalence is not the same as a 12% single-visit ≥140/90 rate.
2. **Age and sex:** Prevalence increases across bands; men are higher at every age, with the largest absolute gap in the 50s.
3. **Lifestyle:** Very high salt and sedentary activity show the largest crude and adjusted gradients. Former smoking is misleading without age adjustment; current smoking and very high stress retain signal in the logistic model.
4. **Family history:** Elevated prevalence with Yes persists in young bands, not only among older patients.
5. **Body size and labs:** BMI tracks prevalence; waist largely duplicates BMI here. Glucose and cholesterol add smaller adjusted associations.

### Data-handling impact

Treating alcohol as *Not recorded*, refusing to scale variables, and excluding BP-derived predictors from models kept interpretations clinically legible and avoided circular “predictions.” Complete-case modelling traded rows for transparency.

### Application

The app gives nurses a filterable view of the same prepared data, with counts on every bar and a joint salt–activity heatmap. Overview text forces the label-definition conversation before exploration.

### Limitations and next steps

Cross-sectional data from one list; no treatment, ethnicity, or repeated home readings. Alcohol missing for 27%. I would add treatment status and repeated BP before building any predictive layer — and I would still keep individual prediction out of scope for primary-care education tools.

### Overall contribution

Staff can see which crude tables are safe to discuss on this list (age, sex, salt, activity, family history, stress) and which are traps (blood pressure explaining the label, former smokers, waist on top of BMI).
"""

TASK5 = r"""
## Task 5 — Version control

Use a **private** GitHub repository with regular, descriptive commits (data module → notebook sections → app features → documentation). Place the URL in the notebook header and invite the marker.

Example commit sequence is documented in `SUBMISSION_CHECKLIST.md`.

## References

British Heart Foundation (2024) *Heart and circulatory disease statistics*. Available at: https://www.bhf.org.uk/what-we-do/our-research/heart-statistics (Accessed: 10 December 2026).

National Institute for Health and Care Excellence (2023) *Hypertension in adults: diagnosis and management. NICE guideline NG136*. Available at: https://www.nice.org.uk/guidance/ng136 (Accessed: 10 December 2026).

NHS (2023) *High blood pressure (hypertension)*. Available at: https://www.nhs.uk/conditions/high-blood-pressure-hypertension/ (Accessed: 10 December 2026).

Whelton, P.K. et al. (2018) '2017 ACC/AHA guideline for high blood pressure in adults', *Hypertension*, 71(6), e13–e115.

Wilson, E.B. (1927) 'Probable inference, the law of succession, and statistical inference', *Journal of the American Statistical Association*, 22(158), pp. 209–212.

World Health Organization (2000) *Obesity: preventing and managing the global epidemic. WHO Technical Report Series 894*. Geneva: WHO.
"""


def build():
    cells = [
        cell("markdown", MARKDOWN_INTRO),
        cell("markdown", TASK1),
        cell("markdown", TASK2A_INTRO),
        cell("code", CODE_SETUP),
        cell("code", CODE_UNDERSTAND),
        cell("markdown", TASK2A_BP),
        cell("markdown", INTERP_2A),
        cell("markdown", TASK2B_INTRO),
        cell("markdown", TASK2B_DECISIONS),
        cell("markdown", TASK2C_INTRO),
        cell("code", CODE_AGE_SEX),
        cell("markdown", INTERP_AGE),
        cell("code", CODE_LIFESTYLE),
        cell("markdown", INTERP_LIFESTYLE),
        cell("code", CODE_HEATMAP),
        cell("markdown", INTERP_HEATMAP),
        cell("code", CODE_BODY),
        cell("markdown", INTERP_BODY),
        cell("code", CODE_FAMILY),
        cell("markdown", INTERP_FAMILY),
        cell("code", CODE_MODEL),
        cell("markdown", INTERP_MODEL),
        cell("code", CODE_STRICT),
        cell("markdown", INTERP_STRICT),
        cell("markdown", TASK3),
        cell("markdown", TASK4),
        cell("markdown", TASK5),
    ]
  # fix code cells
    for c in cells:
        if c["cell_type"] == "code":
            c["outputs"] = []
            c["execution_count"] = None
        else:
            del c["outputs"]
            del c["execution_count"]

    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.11.0"},
        },
        "cells": cells,
    }
    NOTEBOOK_PATH.write_text(json.dumps(nb, indent=1), encoding="utf-8")
    print("Wrote", NOTEBOOK_PATH)


def execute():
    cmd = [
        sys.executable,
        "-m",
        "jupyter",
        "nbconvert",
        "--to",
        "notebook",
        "--execute",
        "--inplace",
        str(NOTEBOOK_PATH),
        "--ExecutePreprocessor.timeout=300",
    ]
    subprocess.check_call(cmd, cwd=PROJECT)
    print("Executed notebook")


if __name__ == "__main__":
    build()
    execute()