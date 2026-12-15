"""Monthly MMM refresh for Client C (LedgerFlow).

    python pipeline/refresh.py

For every new file in data/incoming/ that hasn't been processed:
  1. run data checks                       → blocking issue? quarantine the file, write a FAIL report, stop
  2. forecast the new weeks with last month's model and compare with what happened (is the model still right?)
  3. append the weeks, refit the fast model, compare ROI with last month (did anything move suspiciously?)
  4. write reports/client_c_<month>.md and update reports/roi_history.csv
"""
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import model as M                                   # noqa: E402
from checks import check                           # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
INCOMING, REPORTS = ROOT / "data" / "incoming", ROOT / "reports"
LIVE = ROOT / "data" / "clean" / "client_c_live.csv"            # clean history + every accepted month
BASE = ROOT / "data" / "clean" / "client_c_clean.csv"
LEDGER, ROI_HIST = REPORTS / "refresh_log.csv", REPORTS / "roi_history.csv"
FORECAST_ALERT, ROI_ALERT = 0.20, 0.30                          # 20% forecast miss, 30% ROI move
REPORTS.mkdir(exist_ok=True)


def load_live():
    return pd.read_csv(LIVE if LIVE.exists() else BASE, parse_dates=["date"])


def processed():
    """Files already accepted. A file that FAILED checks is tried again (the client may have sent a fix)."""
    if not LEDGER.exists():
        return set()
    led = pd.read_csv(LEDGER)
    return set(led.loc[led.status != "failed_checks", "file"])


def log_run(file, status):
    row = pd.DataFrame([{"file": file, "status": status, "run_date": str(date.today())}])
    row.to_csv(LEDGER, mode="a", header=not LEDGER.exists(), index=False)


def report(name, lines):
    path = REPORTS / f"{name}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  → wrote {path.relative_to(ROOT)}")


def run_one(path):
    month = path.stem.replace("client_c_", "")
    print(f"\n=== {path.name} ===")
    hist = load_live()
    new = pd.read_csv(path, parse_dates=["date"])
    blocking, warnings = check(new, hist)
    head = [f"# LedgerFlow MMM refresh: {month}", "", f"Run on {date.today()} · file `{path.name}` · {len(new)} weeks", ""]
    warn_md = ["## Warnings", *[f"- ⚠️ {w}" for w in warnings], ""] if warnings else []

    if blocking:
        report(f"client_c_{month}", head + ["## Status: ❌ FAILED data checks, model NOT updated", "",
                                            "## Blocking issues", *[f"- 🛑 {b}" for b in blocking], "", *warn_md,
                                            "## Next step", "Send these issues to the client's data owner, get a corrected file, drop it into `data/incoming/` and rerun."])
        log_run(path.name, "failed_checks")
        print(f"  ❌ {len(blocking)} blocking issue(s): refresh stopped")
        return False

    # forecast check: last month's model predicting this month's weeks
    old = M.fit(hist)
    both = pd.concat([hist, new[hist.columns.intersection(new.columns)]], ignore_index=True)
    pred = M.predict(old, both)[-len(new):]
    mape = float(np.mean(np.abs(pred - new.sqls.values) / new.sqls.values))
    fc = pd.DataFrame({"week": new.date.dt.date.astype(str), "actual SQLs": new.sqls.astype(int),
                       "forecast": pred.round(0).astype(int)})

    # refit with the new weeks and compare ROI
    both = both.fillna(0)
    both.to_csv(LIVE, index=False)
    new_model = M.fit(both)
    roi_new = M.roi(new_model, both)
    prev = pd.read_csv(ROI_HIST).iloc[-1] if ROI_HIST.exists() else pd.Series(M.roi(old, hist))
    rows, alerts = [], []
    for c in M.CHANNELS:
        before, after = float(prev[c]), roi_new[c]
        move = (after - before) / before if before > 0.5 else np.nan     # % change is meaningless near zero
        flag = "🚩" if abs(after - before) > ROI_ALERT * max(before, 1.0) else ""
        if flag:
            alerts.append(f"{c} ROI moved from {before:.2f} to {after:.2f} in one month: check for a tracking or spend-data change before believing it")
        rows.append(f"| {c} | {before:.2f} | {after:.2f} | {'n/a' if np.isnan(move) else f'{move:+.0%}'} {flag} |")
    pd.DataFrame([{"month": month, **{c: round(v, 3) for c, v in roi_new.items()}}]).to_csv(
        ROI_HIST, mode="a", header=not ROI_HIST.exists(), index=False)

    status = "✅ PASSED" if mape <= FORECAST_ALERT and not alerts else "⚠️ PASSED WITH ALERTS"
    if mape > FORECAST_ALERT:
        alerts.append(f"Forecast error {mape:.0%} > {FORECAST_ALERT:.0%}: the model may be drifting, plan a full Bayesian rebuild")
    report(f"client_c_{month}", head + [
        f"## Status: {status}", "",
        "## 1. Was last month's model right?",
        f"Forecast error on the new weeks (MAPE): **{mape:.1%}** (alert above {FORECAST_ALERT:.0%})", "",
        "| Week | Actual SQLs | Forecast |", "|---|---|---|",
        *[f"| {r.week} | {r['actual SQLs']} | {r.forecast} |" for _, r in fc.iterrows()], "",
        "## 2. ROI after adding this month (fast monitoring model, € pipeline per €1)",
        "| Channel | Last run | This run | Change |", "|---|---|---|---|", *rows, "",
        "*Fast model = smoke alarm, not the decision model. It can't separate Google from LinkedIn (they move together, see Phase 2), "
        "so Google reads ~0 here. Budget decisions use the calibrated Bayesian MMM (a05/a06).*", "",
        *(["## Alerts", *[f"- 🚩 {a}" for a in alerts], ""] if alerts else []), *warn_md,
        f"Data now covers {both.date.min().date()} to {both.date.max().date()} ({len(both)} weeks)."])
    log_run(path.name, "ok" if status.startswith("✅") else "alerts")
    print(f"  {status}: forecast error {mape:.1%}, {len(alerts)} alert(s)")
    return True


if __name__ == "__main__":
    todo = sorted(p for p in INCOMING.glob("client_c_*.csv") if p.name not in processed())
    if not todo:
        print("Nothing new in data/incoming/.")
    for p in todo:
        if not run_one(p):
            break          # never skip a bad month: later months would be built on a gap
