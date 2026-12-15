"""Fast monitoring model for the monthly refresh (seconds, not minutes).

Same ideas as Phase 2: geometric adstock with the decays chosen there, a log saturation,
trend + yearly seasonality, and non-negative media effects (constrained least squares).
The Bayesian model (a03/a05) stays the source of truth; this one is the smoke alarm.
"""
import numpy as np
import pandas as pd
from scipy.optimize import lsq_linear

CHANNELS = ["linkedin", "google_search", "events", "content_seo", "webinars"]
DECAY = {"linkedin": 0.6, "google_search": 0.9, "events": 0.9, "content_seo": 0.6, "webinars": 0.0}   # from Phase 2
VALUE_PER_SQL = 5500


def adstock(x, decay):
    out = np.zeros(len(x))
    for t, v in enumerate(x):
        out[t] = v + (decay * out[t - 1] if t else 0.0)
    return out


def design(df, scale=None):
    """Feature matrix. `scale` (per-channel) is fixed at training time so new weeks use the same units."""
    t = np.arange(len(df))
    doy = df["date"].dt.day_of_year.values
    cols = {"intercept": np.ones(len(df)), "trend": t / 52}
    for k in (1, 2):
        cols[f"sin{k}"] = np.sin(2 * np.pi * k * doy / 365.25)
        cols[f"cos{k}"] = np.cos(2 * np.pi * k * doy / 365.25)
    scale = scale or {}
    for c in CHANNELS:
        a = adstock(df[f"{c}_spend"].values, DECAY[c])
        scale.setdefault(c, a.mean() or 1.0)
        cols[c] = np.log1p(a / scale[c])
    return pd.DataFrame(cols, index=df.index), scale


def fit(df):
    X, scale = design(df)
    n_base = 6                                    # intercept, trend, 4 seasonal terms can be any sign
    lb = [-np.inf] * n_base + [0] * len(CHANNELS)
    res = lsq_linear(X.values, df["sqls"].values, bounds=(lb, np.inf))
    return {"coef": pd.Series(res.x, index=X.columns), "scale": scale}


def predict(model, df):
    X, _ = design(df, dict(model["scale"]))
    return X.values @ model["coef"].values


def roi(model, df):
    """€ pipeline per €1: each channel's contribution over the data ÷ its spend."""
    X, _ = design(df, dict(model["scale"]))
    out = {}
    for c in CHANNELS:
        sqls = (X[c] * model["coef"][c]).sum()
        out[c] = sqls * VALUE_PER_SQL / max(df[f"{c}_spend"].sum(), 1)
    return out
