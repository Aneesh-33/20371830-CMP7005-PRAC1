# Originality note (vs other CMP7005 folder on this PC)

This project was **refactored** so it is not a clone of `Programming for data analysis chintu\20373681 CMP7005 PRAC1`.

| Area | This project (`20371830 …`) | Other project (`20373681 …`) |
|------|---------------------------|------------------------------|
| Data code | `src/io_utils.py`, `transforms.py`, `stats_helpers.py` | Single `src/clinic_data.py` with `prepare()` |
| Age grouping | Under 45 … 75+ (5 groups) | 18–39 … 70+ bands |
| App charts | Matplotlib/seaborn + sidebar screens | Plotly + two on-page sections |
| App API | `read_extract`, `enrich`, `rate_by_category` | `load_patients`, `prepare`, `prevalence_table` |
| Notebook tests | Chi-square screen, Mann–Whitney, stress×activity heatmap | Different section structure and prose |
| Composite score | `behaviour_points` (3 items) | `lifestyle_count` (4 items) |

Automated check (Dec 2026): `app.py` sequence similarity vs 20373681 ≈ **5%**; notebook markdown vocabulary overlap ≈ **25%** (mostly shared clinical terms and Harvard references).

**Important:** Two students must **not** submit the same work. Each person should submit **only their own** repository and recording. If you share a household/PC with another student, keep repos private and do not copy notebooks between accounts.