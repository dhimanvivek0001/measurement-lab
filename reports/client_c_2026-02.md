# LedgerFlow MMM refresh: 2026-02

Run on 2026-12-15 · file `client_c_2026-02.csv` · 4 weeks

## Status: ⚠️ PASSED WITH ALERTS

## 1. Was last month's model right?
Forecast error on the new weeks (MAPE): **9.0%** (alert above 20%)

| Week | Actual SQLs | Forecast |
|---|---|---|
| 2026-02-02 | 89 | 89 |
| 2026-02-09 | 98 | 88 |
| 2026-02-16 | 95 | 89 |
| 2026-02-23 | 111 | 90 |

## 2. ROI after adding this month (fast monitoring model, € pipeline per €1)
| Channel | Last run | This run | Change |
|---|---|---|---|
| linkedin | 9.55 | 8.94 | -6%  |
| google_search | 0.00 | 0.00 | n/a  |
| events | 9.21 | 9.56 | +4%  |
| content_seo | 7.35 | 17.90 | +143% 🚩 |
| webinars | 1.01 | 1.49 | +47% 🚩 |

*Fast model = smoke alarm, not the decision model. It can't separate Google from LinkedIn (they move together, see Phase 2), so Google reads ~0 here. Budget decisions use the calibrated Bayesian MMM (a05/a06).*

## Alerts
- 🚩 content_seo ROI moved from 7.35 to 17.90 in one month: check for a tracking or spend-data change before believing it
- 🚩 webinars ROI moved from 1.01 to 1.49 in one month: check for a tracking or spend-data change before believing it

## Warnings
- ⚠️ New columns not in the model: ['tiktok_spend']. Ask the client what they are before the next model rebuild

Data now covers 2023-01-02 to 2026-02-23 (165 weeks).
