# LedgerFlow MMM refresh: 2026-01

Run on 2026-12-15 · file `client_c_2026-01.csv` · 5 weeks

## Status: ✅ PASSED

## 1. Was last month's model right?
Forecast error on the new weeks (MAPE): **6.8%** (alert above 20%)

| Week | Actual SQLs | Forecast |
|---|---|---|
| 2025-12-29 | 109 | 95 |
| 2026-01-05 | 91 | 93 |
| 2026-01-12 | 82 | 89 |
| 2026-01-19 | 90 | 90 |
| 2026-01-26 | 80 | 88 |

## 2. ROI after adding this month (fast monitoring model, € pipeline per €1)
| Channel | Last run | This run | Change |
|---|---|---|---|
| linkedin | 8.89 | 9.55 | +7%  |
| google_search | 0.00 | 0.00 | n/a  |
| events | 9.22 | 9.21 | -0%  |
| content_seo | 9.67 | 7.35 | -24%  |
| webinars | 0.98 | 1.01 | +3%  |

*Fast model = smoke alarm, not the decision model. It can't separate Google from LinkedIn (they move together, see Phase 2), so Google reads ~0 here. Budget decisions use the calibrated Bayesian MMM (a05/a06).*

Data now covers 2023-01-02 to 2026-01-26 (161 weeks).
