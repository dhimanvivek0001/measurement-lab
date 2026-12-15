# Measurement Lab: one-page case study

**Vivek Dhiman** · Marketing measurement portfolio · [Live site](https://dhimanvivek0001.github.io/measurement-lab/) · [Budget simulator](https://dhimanvivek0001.github.io/measurement-lab/dashboard/budget_simulator.html) · [Code](https://github.com/dhimanvivek0001/measurement-lab)

> Three simulated client engagements, each with deliberately planted data problems and a **sealed answer key**, so every method was graded against the truth rather than against how good it looked.

## The headline results

| Engagement | Question | What I found | Graded against truth |
|---|---|---|---|
| **LedgerFlow** (B2B fintech SaaS, MMM) | Which channels drive SQLs, and where should budget go? | First regression would have cut Google and SEO (both ~€10.5 per €1). Bayesian MMM + a geo experiment fixed it | Google ROI miss cut from **€1.94 → €0.55**; all 5 true ROIs inside the 90% ranges |
| **LedgerFlow** (budget) | How should €29.5k/week be split? | The "bold" optimiser plan promised +€570k pipeline | Bold plan **lost** SQLs; the ±15% guardrailed plan gained |
| **Kesari Naturals** (Indian FMCG, 12 regions) | Does a geo-level model beat a national one? | Hierarchical (partial-pooling) MMM | National accuracy with **3–4× tighter** ranges; unpooled models were 37% off |
| **Kryptic** (crypto app, attribution) | Why do GA4, AppsFlyer, the backend and ad platforms disagree? | SQL reconciliation across 7 sources | **13 / 13** root causes found, incl. $609k hidden revenue and a €9k fraud refund |
| **Kryptic** (A/B test) | Should the one-tap trade screen ship? | SRM bug, peeking risk, CUPED, novelty | Estimate within **0.01 pp** of the true average; holdout recommended, and needed (true long-run lift below MDE) |

## How I work: the same five habits in every engagement

1. **Audit before modelling.** 4 + 6 + 13 planted data problems found across the three clients: refunds recorded as spend, prepaid quarters, double-counted impressions, feed outages, test accounts, renamed events. One rule caught most of them: *the price of an impression can't jump overnight.*
2. **Validate on what the model hasn't seen.** Holdout weeks (MAPE 21% → 8%), experiments (geo test, A/B tests), and ground truth where it exists. A good fit is not evidence.
3. **Report ranges, not points.** Every ROI comes with a 90% range, because the range is what decides between "cut", "keep" and "test".
4. **Let experiments overrule models.** The geo test settled what 156 weeks of history couldn't, and calibration put it back into the model.
5. **Make it survive the hand-over.** A monthly pipeline with data checks in front of the model, drift alerts and a scheduled GitHub Actions run, plus memos, bug tickets and a simulator a CMO can use.

## The three mistakes I'd most want a team to avoid
| Mistake | What it cost in this lab | Guardrail |
|---|---|---|
| Trusting a model that fits well | Would have cut two of the three best channels | Holdout + experiments + ranges |
| Letting an optimiser trust the model fully | Bold plan lost SQLs despite a +€570k forecast | ±15% guardrails, test before scaling |
| Reading platform-reported numbers as truth | Platform CPAs looked 35–70% cheaper than verified | Reconcile to the backend; calibrate with experiments |

## Tools
Python (pandas, NumPy, SciPy) · PyMC-Marketing (Bayesian & hierarchical MMM, lift-test calibration) · SQL (DuckDB) · Git, GitHub Actions, GitHub Pages · Google Colab · HTML/JS (interactive simulator)

*All client data is simulated; no real company data is used.*
