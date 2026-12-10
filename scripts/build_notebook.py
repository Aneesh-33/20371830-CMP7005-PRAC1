"""Generate and execute the CMP7005 notebook (original analysis path)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
NOTEBOOK = PROJECT / "20371830 CMP7005 PRAC1.ipynb"


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": [l + "\n" for l in text.strip().split("\n")]}


def code(text: str) -> dict:
    return {
        "cell_type": "code",
        "metadata": {},
        "source": [l + "\n" for l in text.strip().split("\n")],
        "outputs": [],
        "execution_count": None,
    }


CELLS = [
    md(
        """
# 20371830 — CMP7005 PRAC1
## Exploring hypertension drivers in a 5,000-patient primary-care extract

**Student ID:** 20371830  
**Module:** CMP7005 Programming for Data Analysis  
**Repository:** https://github.com/YOUR_GITHUB_USERNAME/20371830-CMP7005-PRAC1 *(private — invite marker)*

Companion software: `app.py` (matplotlib/seaborn dashboard). Shared logic lives under `src/` (`read_extract`, `enrich`, `rate_by_category`).
        """
    ),
    md(
        """
## Task 1 — Questions that guided (but did not limit) the work

1. **Demography:** Among women and men separately, how does the proportion with `Hypertension = Yes` change across **five adult age groups** (under 45 through 75+)?
2. **Behavioural recording:** For salt intake, physical activity, smoking, and alcohol documentation, which categories differ meaningfully in a **chi-square test**, and which apparent gaps disappear once age is stratified?
3. **Anthropometry & renal markers:** Do BMI zones and creatinine tiers track the outcome, and does waist circumference stay informative after BMI is already known?
4. **Family history:** Within each age group, is `Family_History_HTN = Yes` still more common among patients with the label, suggesting something beyond “older patients remember more family illness”?

These questions framed the first plots. Additional sections below were added when the data surfaced issues (especially **label leakage** from blood-pressure fields and **missing alcohol status**).
        """
    ),
    md("## Task 2a — Understand the table"),
    code(
        """
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import statsmodels.formula.api as smf
from scipy.stats import chi2_contingency, mannwhitneyu

ROOT = Path.cwd()
if not (ROOT / \"src\").exists():
    ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))

from src import enrich, missing_profile, rate_by_category, read_extract

raw = read_extract()
df = enrich(raw)
print(raw.shape)
print(raw.duplicated().sum(), \"duplicate rows\")
print(raw[\"Hypertension\"].value_counts(normalize=True))
print(raw[\"BP_Category\"].value_counts())
        """
    ),
    code(
        """
profile = missing_profile(df, [
    \"Alcohol_Consumption\", \"Stress_Level\", \"Sleep_Hours\", \"Salt_Intake\",
    \"Fasting_Glucose_mg_dL\", \"Creatinine_mg_dL\", \"Cholesterol_mg_dL\", \"Waist_Circumference_cm\",
])
profile.round(2)
        """
    ),
    md(
        """
### Interpreting structure and missing fields

The extract has **5,000** unique rows. The outcome `Hypertension` is **Yes** for about **35%** of patients. The largest documentation gap is **alcohol** (roughly 27% blank). Missing rows are **not** missing at random with respect to the outcome: blanks often sit with **lower** labelled prevalence, so filling them with “Occasional” would distort drinking comparisons.

Clinical columns include lifestyle and laboratory measures that *may* precede a diagnosis, plus blood-pressure measurements that **define** the outcome in this file.
        """
    ),
    md(
        """
### Handling systolic/diastolic pressure without circular analysis

`Systolic_BP_mmHg`, `Diastolic_BP_mmHg`, and `BP_Category` describe the **same clinical event** that was used to build `Hypertension`. I rebuilt the ACC/AHA 2017 category (`derived_bp_class`) to verify consistency, and I computed `visit_meets_140_90` to contrast UK clinic threshold language (NICE, 2023) with the wider American-style label.

**Modelling rule used here:** explanatory models **exclude** all BP-derived fields. They may appear in descriptive tables only. Pulse pressure or MAP are **not** carried into logistic models for that reason.
        """
    ),
    code(
        """
check = (df[\"Hypertension\"].eq(\"Yes\") == df[\"BP_Category\"].isin([\"Stage 1 Hypertension\", \"Stage 2 Hypertension\"])).mean()
rebuild = (df[\"derived_bp_class\"] == df[\"BP_Category\"]).mean()
print(f\"Label aligns with stage 1/2 category: {check:.4f}\")
print(f\"Rebuilt ACC/AHA class matches file: {rebuild:.4f}\")
print(f\"Label Yes rate: {df['has_htn_label'].mean():.3f}\")
print(f\"Visit >=140/90 rate: {df['visit_meets_140_90'].mean():.3f}\")
        """
    ),
    md("## Task 2b — Preprocessing choices"),
    md(
        """
| Topic | Decision | Why it matters |
|-------|----------|----------------|
| Scaling | None | Brief requires interpretable clinical units in EDA |
| Alcohol blanks | `Missing in record` category | Prevents treating unknown as light drinking |
| Age groups | Under 45, 45–54, 55–64, 65–74, 75+ | Matches sidebar groups in `app.py` |
| BMI | WHO-style `bmi_zone` strings | Familiar ward language |
| Behaviour score | 0–3 sum (salt + inactivity + current smoking) | Transparent composite; not a clinical risk score |
| Labs in models | Listwise deletion for multivariable fit | Report how many rows drop instead of silent imputation |

Code for derived fields: `src/transforms.py` (`enrich`). The dashboard imports the same functions so numbers match.
        """
    ),
    md("## Task 2c — Analysis and visuals"),
    code(
        """
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
sns.boxplot(data=df, x=\"Gender\", y=\"Age\", hue=\"has_htn_label\", ax=axes[0])
axes[0].set_title(\"Age distribution by sex and outcome\")
mann = mannwhitneyu(df.loc[df[\"has_htn_label\"]==0, \"Age\"], df.loc[df[\"has_htn_label\"]==1, \"Age\"])
axes[0].text(0.02, 0.95, f\"Mann–Whitney p={mann.pvalue:.2e}\", transform=axes[0].transAxes, va=\"top\")

rate = rate_by_category(df, \"age_group\")
axes[1].bar(rate[\"category\"], rate[\"rate\"], color=\"#55a868\")
axes[1].set_title(\"Labelled hypertension by age group (all patients)\")
axes[1].set_ylabel(\"Proportion Yes\")
plt.tight_layout()
plt.show()
        """
    ),
    md(
        """
**Age (RQ1).** Patients with the label are older overall (Mann–Whitney p≈0). Prevalence rises monotonically across the five age groups. This is expected biology but still useful for commissioning: a clinic with a young list should expect a lower crude rate even if risk factors are common.
        """
    ),
    code(
        """
fig, ax = plt.subplots(figsize=(8, 4))
pivot = df.pivot_table(index=\"age_group\", columns=\"Gender\", values=\"has_htn_label\", aggfunc=\"mean\")
pivot.reindex([\"Under 45\", \"45-54\", \"55-64\", \"65-74\", \"75+\"]).plot(kind=\"bar\", ax=ax)
ax.set_ylabel(\"Proportion with Hypertension = Yes\")
ax.set_title(\"Sex-specific prevalence across age groups\")
plt.tight_layout()
plt.show()
        """
    ),
    md(
        """
**Sex differences.** Men show higher labelled prevalence in every age band on this chart. The gap is visually largest in mid-life bands. Because the data are cross-sectional, I describe association, not future incidence.
        """
    ),
    code(
        """
def chi_square(col):
    tab = pd.crosstab(df[col], df[\"has_htn_label\"])
    chi2, p, _, _ = chi2_contingency(tab)
    return pd.Series({\"variable\": col, \"chi2\": chi2, \"p_value\": p, \"levels\": tab.shape[0]})

tests = pd.DataFrame([
    chi_square(\"Salt_display\"),
    chi_square(\"Physical_Activity\"),
    chi_square(\"Smoking_Status\"),
    chi_square(\"Alcohol_display\"),
    chi_square(\"Stress_display\"),
    chi_square(\"Family_History_HTN\"),
]).sort_values(\"p_value\")
tests.round(4)
        """
    ),
    code(
        """
fig, axes = plt.subplots(2, 2, figsize=(10, 8))
for ax, col in zip(axes.ravel(), [\"Salt_display\", \"Physical_Activity\", \"Smoking_Status\", \"Family_History_HTN\"]):
    tab = rate_by_category(df, col)
    sns.barplot(data=tab, x=\"category\", y=\"rate\", ax=ax, color=\"#8172b3\")
    ax.set_title(col)
    ax.set_ylabel(\"Proportion Yes\")
    plt.setp(ax.get_xticklabels(), rotation=25, ha=\"right\")
plt.tight_layout()
plt.show()
        """
    ),
    md(
        """
**Lifestyle chi-square screen (RQ2).** All four plotted fields show extremely small p-values in a whole-table test. That signals association, not causation. Smoking deserves caution: **former** users cluster at older ages, so the next subsection stratifies by age before trusting smoking narratives.
        """
    ),
    code(
        """
midlife = df[df[\"age_group\"].isin([\"45-54\", \"55-64\"])]
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
for ax, col, title in zip(axes, [\"Smoking_Status\", \"Salt_display\"], [\"Smoking (mid-life bands)\", \"Salt (mid-life bands)\"]):
    tab = rate_by_category(midlife, col)
    sns.barplot(data=tab, x=\"category\", y=\"rate\", ax=ax, color=\"#c44e52\")
    ax.set_title(title)
    plt.setp(ax.get_xticklabels(), rotation=20, ha=\"right\")
plt.tight_layout()
plt.show()
        """
    ),
    md(
        """
**Stratified smoking check.** Restricting to ages 45–64 compresses the misleading “former smoker” peak driven by retirement-age patients. Salt gradients remain visible within this narrower band, supporting salt as a key teaching point for this list.
        """
    ),
    code(
        """
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
sns.barplot(data=rate_by_category(df.dropna(subset=[\"bmi_zone\"]), \"bmi_zone\"), x=\"category\", y=\"rate\", ax=axes[0], color=\"#4c72b0\")
axes[0].set_title(\"Outcome by BMI zone\")

crea = df.dropna(subset=[\"creatinine_tier\"])
sns.barplot(data=rate_by_category(crea, \"creatinine_tier\"), x=\"category\", y=\"rate\", ax=axes[1], color=\"#dd8452\")
axes[1].set_title(\"Outcome by creatinine tier (exploratory)\")
plt.tight_layout()
plt.show()

for sex in [\"Female\", \"Male\"]:
    sub = df.dropna(subset=[\"BMI\", \"Waist_Circumference_cm\", \"Gender\"])
    r = sub.loc[sub[\"Gender\"]==sex, \"BMI\"].corr(sub.loc[sub[\"Gender\"]==sex, \"Waist_Circumference_cm\"])
    print(sex, \"BMI–waist correlation\", round(r, 3))
        """
    ),
    md(
        """
**Anthropometry & creatinine (RQ3 + discovery).** Higher BMI zones align with higher labelled prevalence. Creatinine tiers show a gradient that may reflect renal stress or simply ageing; creatinine differs by sex physiologically, so this stays exploratory.

BMI and waist circumference correlate strongly within each sex. A separate logistic check (below) asks whether waist adds information once BMI is already present.
        """
    ),
    code(
        """
family = df.groupby([\"age_group\", \"Family_History_HTN\"], observed=True)[\"has_htn_label\"].mean().unstack()
family.plot(kind=\"bar\", figsize=(8,4), rot=0)
plt.ylabel(\"Proportion Yes\")
plt.title(\"Family history vs outcome within each age group\")
plt.tight_layout()
plt.show()
        """
    ),
    md(
        """
**Family history (RQ4).** The Yes bar sits above the No bar inside every age group, including patients **under 45**. That pattern is consistent with familial clustering but could also reflect shared environment or documentation bias.
        """
    ),
    code(
        """
model_df = df.dropna(subset=[
    \"Age\", \"Gender\", \"BMI\", \"Salt_Intake\", \"Physical_Activity\", \"Smoking_Status\",
    \"Stress_Level\", \"Family_History_HTN\", \"Fasting_Glucose_mg_dL\", \"Cholesterol_mg_dL\",
]).copy()
print(f\"Multivariable rows: {len(model_df)} ({len(model_df)/len(df):.1%} of extract)\")

formula = (
    \"has_htn_label ~ Age + C(Gender) + BMI + C(Salt_Intake, Treatment('Normal')) + \"
    \"C(Physical_Activity, Treatment('Moderate')) + C(Smoking_Status, Treatment('Never')) + \"
    \"C(Stress_Level, Treatment('Low')) + C(Family_History_HTN, Treatment('No')) + \"
    \"Fasting_Glucose_mg_dL + Cholesterol_mg_dL\"
)
logit = smf.logit(formula, data=model_df).fit(disp=0)
or_table = pd.DataFrame({
    \"OR\": np.exp(logit.params),
    \"low\": np.exp(logit.conf_int()[0]),
    \"high\": np.exp(logit.conf_int()[1]),
    \"p\": logit.pvalues,
}).round(3)
or_table.sort_values(\"OR\", ascending=False).head(14)
        """
    ),
    code(
        """
waist_df = model_df.dropna(subset=[\"Waist_Circumference_cm\"])
m_base = smf.logit(\"has_htn_label ~ Age + C(Gender) + BMI + C(Family_History_HTN, Treatment('No'))\", data=waist_df).fit(disp=0)
m_waist = smf.logit(m_base.model.formula + \" + Waist_Circumference_cm\", data=waist_df).fit(disp=0)
print(\"Waist p-value when BMI already included:\", round(m_waist.pvalues[\"Waist_Circumference_cm\"], 4))
        """
    ),
    md(
        """
**Adjusted logistic model (no BP predictors).** Age, male sex, adverse salt categories, sedentary/light activity (relative to moderate), very high stress, positive family history, glucose, and cholesterol remain associated after mutual adjustment. Former smoking does **not** behave like a strong independent predictor once age is included — consistent with the mid-life stratified plots.

Adding waist circumference to a specification that already contains BMI does not yield a significant waist term on this extract, supporting the view that BMI already captures most body-size signal here.
        """
    ),
    code(
        """
cross = df.dropna(subset=[\"Stress_Level\", \"Physical_Activity\"])
heat = pd.crosstab(cross[\"Stress_Level\"], cross[\"Physical_Activity\"], values=cross[\"has_htn_label\"], aggfunc=\"mean\")
plt.figure(figsize=(7,4))
sns.heatmap(heat.reindex(index=[\"Low\",\"Moderate\",\"High\",\"Very High\"], columns=[\"Sedentary\",\"Light\",\"Moderate\",\"Active\"]), annot=True, fmt=\".2f\", cmap=\"mako\")
plt.title(\"Discovery: labelled hypertension rate — stress × activity\")
plt.tight_layout()
plt.show()
        """
    ),
    md(
        """
**Unplanned view (brief expectation).** A stress-by-activity heatmap highlights that very high stress combined with sedentary recording produces some of the darkest cells. This was not one of the opening research questions but supports holistic lifestyle messaging.
        """
    ),
    md(
        """
## Task 3 — Streamlit dashboard (`app.py`)

| UI piece | Role |
|----------|------|
| Sidebar screen picker | Separates snapshot vs comparison workflows |
| Matplotlib/seaborn charts | Different tooling from notebook figure defaults but same `enrich()` data |
| Group comparison dropdown | Uses `rate_by_category` with confidence intervals |
| Salt × activity heatmap (counts annotated) | Mirrors multivariate lifestyle story |

Launch:

```powershell
streamlit run app.py
```

There is **no** single-patient form and **no** predicted probability output.
        """
    ),
    md(
        """
## Task 4 — Conclusion

### Findings
1. **Label definition dominates communication.** Thirty-five percent carry the supplied Yes label; about twelve percent meet 140/90 on this visit alone. Always state which definition a percentage refers to.
2. **Age and sex** remain the backbone associations; men run higher within each age group.
3. **Salt, activity, stress, and family history** show robust associations before and after adjustment; **former smoking** is misleading without age context.
4. **BMI** tracks prevalence; **waist** largely duplicates BMI in adjusted models on this list.
5. **Creatinine tiers** and the **stress × activity** heatmap were exploratory add-ons worth discussing with clinical supervisors but not over-interpreting.

### Preprocessing impact
Keeping alcohol as its own missing category and banning BP fields from explanatory models prevented the two most serious interpretive traps on this dataset.

### Application contribution
The dashboard lets nurses filter age/gender and view group rates with uncertainty bars, using the same transformation code as this notebook.

### Limitations / next steps
No treatment flag, no serial BP readings, incomplete alcohol data, and listwise deletion in the multivariable model. Next step clinically would be richer phenotyping (home BP, meds), not deploying an individual risk calculator.

## Task 5 — Version control
Maintain a private GitHub repository with incremental commits (data loader → transforms → notebook sections → dashboard). Document the URL above and invite the marker.

### References
National Institute for Health and Care Excellence (2023) *Hypertension in adults: diagnosis and management* (NG136). London: NICE.

NHS (2023) *High blood pressure (hypertension)*. Available at: https://www.nhs.uk/conditions/high-blood-pressure-hypertension/ (Accessed: 10 December 2026).

Whelton, P.K. et al. (2018) '2017 ACC/AHA/AAPA/ABC/ACPM/AGS/APhA/ASH/ASPC/NMA/PCNA guideline …', *Hypertension*, 71(6), e13–e115.

World Health Organization (2000) *Obesity: preventing and managing the global epidemic* (Technical Report Series 894). Geneva: WHO.
        """
    ),
]


def build() -> None:
    nb = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "cells": CELLS,
    }
    NOTEBOOK.write_text(json.dumps(nb, indent=1), encoding="utf-8")


def execute() -> None:
    subprocess.check_call(
        [
            sys.executable,
            "-m",
            "jupyter",
            "nbconvert",
            "--to",
            "notebook",
            "--execute",
            "--inplace",
            str(NOTEBOOK),
            "--ExecutePreprocessor.timeout=300",
        ],
        cwd=PROJECT,
    )


if __name__ == "__main__":
    build()
    execute()
    print("Notebook rebuilt:", NOTEBOOK)