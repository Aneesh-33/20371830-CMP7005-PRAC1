# Submission checklist — PRAC1 (70%) and PRES1 (30%)

**Student ID:** 20371830  
Replace `YOUR_GITHUB_USERNAME` in the notebook when your repo is live.

---

## PRAC1 — what to submit to Moodle

### Files in the zip

| Item | Path |
|------|------|
| Notebook (all cells run) | `20371830 CMP7005 PRAC1.ipynb` |
| Streamlit app | `app.py` |
| Shared data code | `src/io_utils.py`, `src/transforms.py`, `src/stats_helpers.py`, `src/__init__.py` |
| Dataset | `data/hypertension_dataset.csv` |
| Dependencies | `requirements.txt` |
| Run instructions | `README.md` |

**Zip name:** `20371830 CMP7005 PRAC1.zip`

### Pre-upload checks

1. [ ] Folder name `20371830 CMP7005 PRAC1` and notebook title match student ID.
2. [ ] GitHub URL in notebook header — repo **private**, marker invited.
3. [ ] Open notebook → **Restart & Run All** → save.
4. [ ] `pip install -r requirements.txt` then `streamlit run app.py` — test sidebar filters.
5. [ ] Read `ORIGINALITY_REPORT.md` (optional evidence for you).
6. [ ] Upload zip before the 4:00pm deadline (ideally 24h early).

### GitHub — suggested commits

See `GITHUB_SETUP.md`. Use descriptive messages as you edit the notebook or app.

---

## PRES1 — recorded presentation

- Submit **`20371830 CMP7005 PRES1.pptx`** with one slide: **name**, **20371830**, **video link**.
- Recording ~10–15 min based on this project (not line-by-line code reading).

### Suggested structure

| Segment | Content |
|---------|---------|
| 1–2 min | Motivation + your four research questions |
| 3–5 min | BP label vs predictors, alcohol missing, age group choice |
| 5–9 min | Key plots: age/sex, chi-square lifestyle, mid-life smoking, family history |
| 9–12 min | Streamlit sidebar demo (snapshot + comparison) |
| 12–14 min | Limitations, GitHub, reflection |

---

## Academic integrity

- Own words on the recording.
- Do not present the app as individual diagnosis.
- Do not share this zip with other students.