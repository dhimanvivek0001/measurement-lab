"""Data checks for a new monthly file, run BEFORE it touches the model.

Blocking issues stop the refresh (the file is quarantined). Warnings are reported but the refresh continues.
Every check is something that actually broke in Phases 1 and 5.
"""
import numpy as np
import pandas as pd

from model import CHANNELS


def check(new, history):
    blocking, warnings = [], []
    expected = list(history.columns[: len(history.columns)])
    base_cols = ["date", "geo", "sqls"] + [f"{c}_{k}" for c in CHANNELS for k in ("spend", "impressions")]

    # 1. schema: every column we model must be there; new columns are a warning (someone started a channel)
    missing = [c for c in base_cols if c not in new.columns]
    extra = [c for c in new.columns if c not in base_cols]
    if missing:
        blocking.append(f"Missing columns: {missing}")
    if extra:
        warnings.append(f"New columns not in the model: {extra}. Ask the client what they are before the next model rebuild")
    if missing:
        return blocking, warnings

    # 2. calendar: weekly Mondays, continuing right after the last week we have, no duplicates
    dates = pd.to_datetime(new["date"])
    if dates.duplicated().any():
        blocking.append(f"Duplicate weeks: {sorted(dates[dates.duplicated()].dt.date.astype(str))}")
    if (dates.dt.dayofweek != 0).any():
        blocking.append("Some dates are not Mondays (weekly data must start on Monday)")
    gap = (dates.min() - history["date"].max()).days
    if gap != 7:
        blocking.append(f"File starts {gap} days after the last known week (expected 7)")

    # 3. impossible values
    for c in [f"{c}_spend" for c in CHANNELS] + ["sqls"]:
        if new[c].isna().any():
            blocking.append(f"Blank values in {c}")
        if (new[c] < 0).any():
            blocking.append(f"Negative values in {c} (refund recorded as spend?)")

    # 4. price per 1,000 impressions vs the last 26 weeks: catches cents vs euros, double-counted impressions
    recent = history.tail(26)
    for c in CHANNELS:
        s, i = f"{c}_spend", f"{c}_impressions"
        ok = recent[i] > 0
        if not ok.any():
            continue
        normal = (recent.loc[ok, s] / recent.loc[ok, i]).median() * 1000
        live = new[new[i] > 0]
        cpm = live[s] / live[i] * 1000
        bad = live[(cpm > 3 * normal) | (cpm < normal / 3)]
        for _, r in bad.iterrows():
            blocking.append(f"{c}: cost per 1,000 impressions €{r[s] / r[i] * 1000:,.0f} on {pd.Timestamp(r['date']).date()} "
                            f"vs normal €{normal:,.0f} (units error or broken feed?)")

    # 5. KPI sanity: SQLs far outside the last year's range
    lo, hi = history["sqls"].tail(52).quantile([0.01, 0.99])
    odd = new[(new["sqls"] < 0.6 * lo) | (new["sqls"] > 1.4 * hi)]
    for _, r in odd.iterrows():
        warnings.append(f"SQLs {r['sqls']:.0f} on {pd.Timestamp(r['date']).date()} is far outside last year's range ({lo:.0f}–{hi:.0f})")

    return blocking, warnings
