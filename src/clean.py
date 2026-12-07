"""
Clean Client C (LedgerFlow) raw data.
Input : data/raw/client_c_b2b.csv              (never edited)
Output: data/clean/client_c_clean.csv          (clean data for modelling)
        data/clean/client_c_cleaning_log.json  (every change made)
"""
import json
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------- paths
ROOT = Path(__file__).resolve().parents[1]          # the measurement-lab folder
RAW_FILE = ROOT / "data" / "raw" / "client_c_b2b.csv"
CLEAN_DIR = ROOT / "data" / "clean"
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- decisions from the audit
SEO_PREPAY_START, SEO_PREPAY_END = "2024-12-30", "2025-03-24"         # Fix 3
LI_IMPR_BREAK_START, LI_IMPR_BREAK_END = "2025-06-30", "2025-09-01"   # Fix 4

log = []


def note(fix, detail, dates=None, before=None, after=None):
    """Record one change in the log and print it."""
    date_list = list(dates) if dates is not None else []
    log.append({
        "fix": fix,
        "detail": detail,
        "dates": [str(pd.Timestamp(d).date()) for d in date_list],
        "before": before,
        "after": after,
    })
    print(f"[{fix}] {detail}")


# ---------------------------------------------------------------- 1. load + sort
df = pd.read_csv(RAW_FILE, parse_dates=["date"]).sort_values("date").reset_index(drop=True)
note("load", f"Loaded {len(df)} rows from {RAW_FILE.name}, sorted by date")

# ---------------------------------------------------------------- 2. Fix 1: missing week
full_calendar = pd.date_range(df["date"].min(), df["date"].max(), freq="W-MON")
missing = full_calendar.difference(df["date"])
df = df.set_index("date").reindex(full_calendar).rename_axis("date").reset_index()
df["geo"] = df["geo"].fillna("national")
num_cols = df.select_dtypes("number").columns
df[num_cols] = df[num_cols].interpolate()
df["sqls"] = df["sqls"].round()
df["flag_imputed_week"] = df["date"].isin(missing).astype(int)
note("fix1_missing_week",
     f"Added {len(missing)} missing week(s), values estimated from neighbours",
     dates=missing)

# ---------------------------------------------------------------- 3. Fix 2: LinkedIn negative spend
ok = (df["linkedin_spend"] > 0) & (df["linkedin_impressions"] > 0)
li_cpm = (df.loc[ok, "linkedin_spend"] / df.loc[ok, "linkedin_impressions"] * 1000).median()
neg = df["linkedin_spend"] < 0
df["flag_spend_estimated"] = neg.astype(int)
for i in df.index[neg]:
    before = float(df.at[i, "linkedin_spend"])
    after = round(float(df.at[i, "linkedin_impressions"]) / 1000 * li_cpm, 2)
    df.at[i, "linkedin_spend"] = after
    note("fix2_linkedin_refund",
         f"LinkedIn spend {before:,.2f} -> {after:,.2f} (impressions x normal CPM {li_cpm:.2f})",
         dates=[df.at[i, "date"]], before=before, after=after)

# ---------------------------------------------------------------- 4. Fix 3: SEO prepaid quarter
seo_window = df["date"].between(SEO_PREPAY_START, SEO_PREPAY_END)
seo_total = float(df.loc[seo_window, "content_seo_spend"].sum())
n_weeks = int(seo_window.sum())
per_week = round(seo_total / n_weeks, 2)
df.loc[seo_window, "content_seo_spend"] = per_week
df["flag_spend_spread"] = seo_window.astype(int)
note("fix3_seo_prepayment",
     f"Spread {seo_total:,.2f} evenly over {n_weeks} weeks = {per_week:,.2f}/week",
     dates=df.loc[seo_window, "date"], before=seo_total, after=per_week)

# ---------------------------------------------------------------- 5. Fix 4: LinkedIn impressions over-counted
li_window = df["date"].between(LI_IMPR_BREAK_START, LI_IMPR_BREAK_END)
before_total = float(df.loc[li_window, "linkedin_impressions"].sum())
df.loc[li_window, "linkedin_impressions"] = (df.loc[li_window, "linkedin_spend"] / li_cpm * 1000).round()
after_total = float(df.loc[li_window, "linkedin_impressions"].sum())
df["flag_impressions_rebuilt"] = li_window.astype(int)
note("fix4_linkedin_impressions",
     f"Rebuilt {int(li_window.sum())} weeks of impressions from spend / normal CPM: "
     f"{before_total:,.0f} -> {after_total:,.0f}",
     dates=df.loc[li_window, "date"], before=before_total, after=after_total)

# ---------------------------------------------------------------- 6. safety checks
spend_cols = [c for c in df.columns if c.endswith("_spend")]
assert df["date"].diff().dt.days.dropna().eq(7).all(), "Weeks are not evenly spaced"
assert not df["date"].duplicated().any(), "Duplicate weeks"
assert (df[spend_cols] >= 0).all().all(), "Negative spend remains"
assert not df.isna().any().any(), "Blank cells remain"
print(f"\nAll checks passed: {len(df)} weeks, no gaps, no duplicates, no negatives, no blanks")

# ---------------------------------------------------------------- save
out_csv = CLEAN_DIR / "client_c_clean.csv"
out_log = CLEAN_DIR / "client_c_cleaning_log.json"
df.to_csv(out_csv, index=False)
out_log.write_text(json.dumps(log, indent=2, default=str))
print(f"Saved {out_csv.relative_to(ROOT)} and {out_log.relative_to(ROOT)}")