# Submission checklist — PRAC1 (70%) and PRES1 (30%)

Replace every **YOUR_ID** and **YOUR_GITHUB** placeholder before uploading.

---

## PRAC1 — what to submit to Moodle

### Files in the zip

| Item | Path |
|------|------|
| Notebook (all cells run) | `YOUR_ID CMP7005 PRAC1.ipynb` |
| Streamlit app | `app.py` |
| Shared data code | `src/io_utils.py`, `src/transforms.py`, `src/stats_helpers.py`, `src/__init__.py` |
| Dataset | `data/hypertension_dataset.csv` |
| Dependencies | `requirements.txt` |
| Run instructions | `README.md` |

**Zip name:** `YOUR_ID CMP7005 PRAC1.zip`

### Pre-upload checks

1. [ ] Student ID in folder name, notebook title, and first markdown cell.
2. [ ] GitHub URL in notebook header — repo **private**, marker invited.
3. [ ] Open notebook → **Kernel → Restart & Run All** → save (outputs visible).
4. [ ] From project folder: `pip install -r requirements.txt` then `streamlit run app.py` — change filters, no errors.
5. [ ] Upload zip **at least 24 hours before** the 4:00pm deadline if possible.
6. [ ] Keep a backup copy on OneDrive/USB.

### GitHub — suggested commit messages (push in this order)

1. `Add dataset and gitignore for hypertension extract`
2. `Add src modules for extract loading, transforms, and rate tables`
3. `Add Task 1 research questions and Task 2a data understanding`
4. `Document preprocessing decisions and BP label handling`
5. `Add age-sex and lifestyle exploratory charts`
6. `Add salt-activity heatmap and family history by age`
7. `Add adjusted logistic model without BP leakage`
8. `Add Streamlit overview metrics and age-sex chart`
9. `Add interactive filters and prevalence bars with Wilson intervals`
10. `Add salt-activity heatmap to Streamlit section 2`
11. `Add conclusion, references, and Task 5 version control section`
12. `Update README and submission checklist`

---

## PRES1 — recorded presentation

### What Moodle receives

- **One PowerPoint file:** `YOUR_ID CMP7005 PRES1.pptx`
- **Single slide content:** your full name, student ID, clickable link to the recording.

### Recording content (~10–15 minutes)

| Segment | What to cover |
|---------|----------------|
| 1–2 min | Problem + your 3–4 research questions |
| 3–5 min | Data decisions: alcohol blanks, BP not as predictor, engineered ≥140/90 vs 35% label |
| 5–9 min | 3–5 findings with notebook figures (age/sex, salt/activity, family history, former-smoker confounding) |
| 9–12 min | Streamlit demo: overview → filter → one insight; **not** every button |
| 12–14 min | Limitations, what you’d improve, GitHub reflection |
| Close | Thank you / questions |

### Recording technical steps

1. [ ] Build a **speaker deck** (8–15 slides) from notebook exports — for recording only.
2. [ ] Record: PowerPoint Record, OBS, or Teams.
3. [ ] Upload to **YouTube (unlisted)** or **Microsoft Stream**.
4. [ ] Open link in **private/incognito** — “anyone with the link can view.”
5. [ ] Paste link on the **one** submission slide; submit `.pptx` to Moodle PRES1.

### PRES1 slide template (minimum)

```
CMP7005 — PRES1
Name: [Your full name]
Student ID: YOUR_ID

Recorded presentation:
https://[your-link]
```

---

## Academic integrity reminder

- Present and explain work in **your own words** on the recording.
- Do not describe the Streamlit tool as diagnosing individual patients.
- Harvard references are in the notebook — cite sources you mention on slides.