"""Shared helpers for the CMP7005 hypertension coursework.

Exports used by the notebook and Streamlit dashboard.
"""

from .io_utils import read_extract
from .transforms import AGE_GROUP_LABELS, ACTIVITY_ORDER, SALT_ORDER, enrich
from .stats_helpers import (
    filter_population,
    headline_metrics,
    missing_profile,
    rate_by_category,
)

__all__ = [
    "read_extract",
    "enrich",
    "AGE_GROUP_LABELS",
    "ACTIVITY_ORDER",
    "SALT_ORDER",
    "filter_population",
    "headline_metrics",
    "missing_profile",
    "rate_by_category",
]

# Notebook and app should import from this package only.

# Re-exported names are the ones imported by the notebook and app.py.

