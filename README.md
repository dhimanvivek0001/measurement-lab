# Measurement Lab: Marketing Mix Modelling, Attribution & Experimentation

Hands-on marketing measurement projects, built step by step the way a measurement consultancy would run a client engagement: audit the data, model it, validate it, quantify uncertainty, and explain the results in plain business language.

📄 **[Read the one-page case study →](docs/case_study.md)** · 🎛️ **[Try the budget simulator →](https://dhimanvivek0001.github.io/measurement-lab/dashboard/budget_simulator.html)**

| Track | What it covers | Status |
|---|---|---|
| **A: Marketing Mix Modelling** | Data audit → Bayesian MMM → geo experiment & calibration → hierarchical geo MMM → budget optimiser & simulator → monthly refresh pipeline | ✅ Phases 1–7 |
| **B: Attribution & MarTech** | Reconciling backend, AppsFlyer, SKAN, GA4 and ad platforms in SQL | ✅ 13/13 root causes |
| **C: A/B testing** | Design, SRM, peeking, CUPED, novelty, ship decision | ✅ Complete |

---

## Track A: MMM for "LedgerFlow" (B2B fintech SaaS)

**Client question:** *Which marketing channels actually generate sales-qualified leads (SQLs), and where should next year's budget go?*

📄 **[Read the 1-page client results summary →](docs/p2_client_results_summary.md)**

**Data:** 3 years of weekly data (Jan 2023 – Dec 2025, 156 weeks): SQLs plus spend and impressions for LinkedIn, Google Search, Events, Content/SEO and Webinars. *(Simulated client data with realistic, deliberately planted data problems and a sealed "true ROI" answer key, used to grade each modelling approach.)*

### Phase 1: Data audit and cleaning ([notebook](https://github.com/dhimanvivek0001/measurement-lab/blob/main/notebooks/a01_client_c_first_look.ipynb) · [cleaning script](https://github.com/dhimanvivek0001/measurement-lab/blob/main/src/clean.py))

Four data problems were found, root-caused and fixed before any modelling:

| # | Problem | How it was found | Fix |
|---|---|---|---|
| 1 | Christmas week 2023 missing | Compared against a complete weekly calendar | Week added; values estimated and flagged |
| 2 | LinkedIn spend of −€3,200 (a refund recorded over real spend) | Negative-value check; impressions showed ads were running | Rebuilt from impressions × normal CPM (~€10.3k) |
| 3 | Content/SEO quarter prepaid in one week (13× normal), then 12 weeks of €0 | Spend vs impressions mismatch | Spread evenly across the 13 weeks it covered |
| 4 | LinkedIn impressions double-counted for 10 weeks | CPM scan: cost per 1,000 impressions halved overnight | Impressions rebuilt from spend; weeks flagged |

Also profiled the KPI (≈10–13% yearly growth; August low, Oct–Nov peak), checked channel overlap (LinkedIn–Google correlation 0.68, VIF 1.87), and wrote a [client data-request email](docs/p1_client_email.md). Every correction is reproducible (`python src/clean.py`), flagged in the data, and recorded in a [change log](https://github.com/dhimanvivek0001/measurement-lab/blob/main/data/clean/client_c_cleaning_log.json).

### Phase 2: First MMM model ([notebook](https://github.com/dhimanvivek0001/measurement-lab/blob/main/notebooks/a02_client_c_mmm.ipynb))

- **Adstock** (carry-over) and **saturation** (diminishing returns) built from scratch
- **Constrained regression** (no negative marketing effects) + **grid search** for each channel's carry-over
- **Block bootstrap** (500 refits) to report ROI **ranges** instead of single numbers
- **Priors built from scratch** (regularising towards a prior ROI) to see how assumptions change answers

**Finding:** the first model fitted well (R² 0.62) but gave impossible negative ROIs, because LinkedIn and Google budgets move together. With constraints, Google and SEO came out at **zero**, which means *unmeasurable with this data*, not *ineffective*. The recommendation was to **test them, not cut them**.

### Phase 3: Bayesian MMM + validation ([notebook](https://github.com/dhimanvivek0001/measurement-lab/blob/main/notebooks/a03_client_c_bayesian_mmm.ipynb))

Built with **PyMC-Marketing** (Google Colab), then validated three ways:

**1. Holdout test** (fit on 143 weeks, predict the last 13 unseen weeks):

| Model | Holdout error (MAPE) |
|---|---|
| No marketing (trend + season only) | 21.0% |
| Phase 2 constrained regression | 15.4% |
| **Bayesian MMM** | **8.0%** |

**2. Scored against the sealed true ROIs** (€ pipeline per €1):

| Channel | True ROI | Phase 2 | Bayesian (immediate echo) | **Bayesian (delayed echo)** |
|---|---|---|---|---|
| LinkedIn | 6.88 | 12.26 | 5.58 | **4.09** (range 0.5–9.7 ✅) |
| Google Search | 10.48 | 0.00 | 9.19 | **12.42** (range 1.3–35.2 ✅) |
| Events | 5.95 | 13.08 | 4.86 | **5.14** (range 4.2–6.1 ✅) |
| Content/SEO | 10.70 | 0.00 | 40.30 | **25.68** (range 2.8–133 ✅) |
| Webinars | 12.99 | 0.67 | 2.44 | **2.54** (range 0.2–17.5 ✅) |

**3. Model-shape check:** every early model missed webinars because it assumed effects peak in the same week as the spend. Switching to a **delayed (Weibull) adstock** put the true ROI inside the 90% range for **all 5 channels** (up from 3 of 5), and recovered events' real delayed effect (learned shape 2.26 / scale 7.8 vs true 1.8 / 8) from the data alone.

**Key takeaways**
1. **A good fit is not enough.** Validate on unseen data, and against experiments wherever possible.
2. **The Phase 2 model would have cut two of the three best channels** (Google and SEO, both ≈ €10.5 per €1). "Test, don't cut" was the right call.
3. **Tight priors on unmeasurable channels give confident, wrong answers** (the "prior trap"). Vague priors gave wider but honest ranges.
4. **Model shape matters more than tuning.** The wrong adstock shape can't be fixed by more data or priors.
5. **Predicting total leads well ≠ splitting credit correctly.** Channels that stay uncertain (webinars, SEO, Google) need experiments.

### Phase 4: Geo experiment + MMM calibration ([experiment notebook](https://github.com/dhimanvivek0001/measurement-lab/blob/main/notebooks/a04_client_c_geo_experiment.ipynb) · [calibration notebook](https://github.com/dhimanvivek0001/measurement-lab/blob/main/notebooks/a05_client_c_calibrated_mmm.ipynb))

**Question:** the Bayesian MMM put Google Search ROI anywhere from €1.30 to €35.20, too vague to decide whether to cut it. Can a real experiment settle it?

1. **Power analysis by simulation:** back-tested thousands of "fake tests" on 2 years of country-level data (8 countries). SQLs were too noisy (~33% power for a 10% drop), so the primary metric became **MQLs** (5× the volume) with a **10-week** test.
2. **Market selection:** ranked all 83 possible test groups by back-tested noise. Chose **ES + FR + IE + SE** (39% of volume, 3.1% noise) over the statistically best group, which would have paused Google in the two largest markets.
3. **Geo holdout test:** paused Google Search in the test countries for 10 weeks; measured the gap vs control countries (difference-in-differences, placebo p-values).
4. **Calibration:** fed the measured lift into the Bayesian MMM as a lift-test likelihood and refit.

**Experiment result**

| Metric | Result |
|---|---|
| MQL change in test countries vs control | **−8.6%** (90% range −13.1% to −3.3%) |
| Significance | p < 0.015 (0 of 69 placebo tests dropped this much) |
| Pipeline lost vs spend saved | €151k lost vs €18k saved |
| Experiment ROI | **€8.37** (range €3.25 – €12.75) |

**Google Search ROI: three methods vs the true ROI (€10.48)**

| Method | ROI | 90% range | Miss vs truth |
|---|---|---|---|
| Bayesian MMM alone | €12.42 | €1.30 – €35.20 | €1.94 |
| Geo experiment alone | €8.37 | €3.25 – €12.75 | €2.11 |
| **MMM calibrated with the experiment** | **€9.93** | **€4.39 – €22.30** | **€0.55** |

**Key takeaways**
1. **Calibration changed the decision:** the low end moved from €1.30 ("maybe cut Google") to €4.39 ("keep Google").
2. **Each method alone missed by ~€2; combined, the miss fell to €0.55.**
3. **Pick the metric you can measure:** SQLs were what mattered but too few to test; MQLs made the test feasible.
4. **Short holdouts under-count channels with carry-over:** the experiment read low because ads keep working for a week or two after a pause.
5. **Test roadmap:** Content/SEO is next. It has the widest remaining range (€2.50 – €111).

### Phase 6: Budget optimiser + simulator ([notebook](https://github.com/dhimanvivek0001/measurement-lab/blob/main/notebooks/a06_client_c_budget_optimiser.ipynb) · [interactive simulator](https://dhimanvivek0001.github.io/measurement-lab/dashboard/budget_simulator.html))

**Question:** keep the same total budget (€29.5k/week). How should it be split across the five channels?

1. **Response curves** from the calibrated MMM, with 4,000 posterior draws, give each channel's **marginal ROI** (value of the next €1) with an uncertainty range.
2. **Constrained optimisation** (SciPy SLSQP): maximise expected SQLs at a fixed total, with guardrails of ±50% (bold) or ±15% (safe) per channel.
3. **Scored against ground truth** to see which plan actually works.

| Plan | LinkedIn | Google | Events | SEO | Webinars | Model promised | **True result** |
|---|---|---|---|---|---|---|---|
| Bold (±50%) | −50% | +16% | +50% | +50% | +46% | +2.00 SQLs/wk (68% chance > today) | **−0.51 SQLs/wk** ❌ |
| Safe (±15%) | −15% | +15% | +9% | +15% | +15% | +0.93 SQLs/wk (76% chance > today) | **+0.33 SQLs/wk** ✅ |

**Key takeaways**
1. **The optimiser's curse:** an optimiser trusts the model fully, so it makes its biggest moves where the model is most wrong. Halving LinkedIn (under-estimated by the model) cost 5.3 SQLs/week in truth.
2. **Guardrails are risk management:** the ±15% plan captured 87% of the best possible ±15% gain even with an imperfect model.
3. **Direction right, size wrong:** move budget from LinkedIn towards Events, SEO and Webinars in steps, and run experiments on the widest-range channels (SEO, Webinars) before scaling.
4. **Interactive simulator:** five sliders, live predicted SQLs, 90% range, chance of beating today and guardrail warnings, from 500 embedded posterior draws.

### Phase 5: Geo-level hierarchical MMM for "Kesari Naturals" (Indian FMCG shampoo, 12 regions) ([audit notebook](https://github.com/dhimanvivek0001/measurement-lab/blob/main/notebooks/a07_client_a_geo_audit.ipynb) · [model notebook](https://github.com/dhimanvivek0001/measurement-lab/blob/main/notebooks/a08_client_a_hierarchical_mmm.ipynb))

**Question:** with sales and spend for 12 Indian regions (1,872 region-weeks), does modelling regions together beat one national model or 12 separate ones?

**Audit (6/6 planted issues found):** duplicate Tamil Nadu week, 2 missing Bihar–Jharkhand weeks, 4 blank Rajasthan distribution values, a 10× cost-per-impression fat-finger in Maharashtra digital video, a 3-week social feed outage in all regions at once, and TV impressions halved nationally for 6 weeks (found with a national cost-per-1,000 scan, invisible to regional checks).

**Three models** (PyMC-Marketing, per-region scaling, price / promotions / distribution / competitor spend as controls):

| Model | How regions are treated | Avg error vs true ROI | Avg 90% range width | True ROI inside range |
|---|---|---|---|---|
| National | Added up (156 weeks) | 12% | **2.9×** the true ROI | 5 / 5 |
| No pooling | 12 independent regions | **37%** (biased high) | 1.2× | 5 / 5 |
| **Partial pooling** | Regions share a learned national distribution | **13%** | **0.8×** | **5 / 5** |

| Channel | True ROI (₹ per ₹1) | National | No pooling | **Partial pooling** |
|---|---|---|---|---|
| TV | 1.01 | 1.01 (0.69–1.42) | 1.02 (0.90–1.14) | 1.01 (0.89–1.13) |
| Digital video | 1.35 | 1.54 (0.34–3.99) | 1.71 (1.16–2.36) | 1.16 (0.76–1.72) |
| Social | 1.40 | 1.69 (0.25–3.78) | 1.85 (1.34–2.50) | 1.73 (1.13–2.41) |
| Search | 2.28 | 2.75 (0.18–11.23) | 4.02 (2.24–7.55) | **2.38 (1.01–4.29)** |
| Print | 0.38 | 0.37 (0.03–1.42) | 0.56 (0.34–0.94) | **0.30 (0.17–0.48)** |

**Key takeaways**
1. **Partial pooling gives the national model's accuracy with ranges 3–4× tighter.** Search went from "₹0.18 to ₹11" (useless) to "₹1 to ₹4" (actionable).
2. **No pooling over-fits:** independent regions chase noise, so search and print came out 50–75% too high, with confident-looking ranges.
3. **Region-level ranges were ~67% narrower** with pooling (search and print), because small or noisy regions borrow strength from the rest.
4. **Short-term only:** the simulator also has a long-term brand effect (TV's total ROI 1.48 vs 1.01 short-term) that a weekly MMM can't see. That needs brand-tracking data or longer-horizon models.

### Phase 7: Automated monthly refresh ([pipeline](https://github.com/dhimanvivek0001/measurement-lab/tree/main/pipeline) · [reports](https://github.com/dhimanvivek0001/measurement-lab/tree/main/reports))

**Question:** how does the model stay alive after the project, when the client sends new data every month?

`python pipeline/refresh.py` (also scheduled monthly on GitHub Actions) processes each new file in `data/incoming/`:
1. **Data checks first** ([checks.py](https://github.com/dhimanvivek0001/measurement-lab/blob/main/pipeline/checks.py)): columns, calendar continuity, negatives and blanks, **cost per 1,000 impressions vs the last 26 weeks**, SQLs out of range. A blocking issue quarantines the file and writes a FAIL report; the model is not touched.
2. **Was last month's model right?** Forecast the new weeks with the previous fit and report the error (alert above 20%).
3. **Refit and watch for drift:** a fast monitoring model ([model.py](https://github.com/dhimanvivek0001/measurement-lab/blob/main/pipeline/model.py)) refits in seconds; ROI moves above 30% in a month are flagged.
4. **Report:** one markdown report per month, plus a run log and ROI history.

| Month | Result |
|---|---|
| Jan 2026 | ✅ Passed, forecast error 6.8% |
| Feb 2026 (as sent) | ❌ **Blocked**: Google spend reported in cents (cost per 1,000 €5,633 vs €58 normal); new `tiktok_spend` column flagged |
| Feb 2026 (corrected) | ⚠️ Passed, forecast error 9.0%, with alerts: SEO ROI 7.35 → 17.90 in one month |

**Key takeaways**
1. **Data contracts belong in front of the model:** a units error in one file would have collapsed Google's ROI.
2. **Never skip a bad month:** the pipeline stops and retries the same month once a fix arrives, so later months aren't built on a gap.
3. **Monthly ROI swings from a fast model are noise until proven otherwise:** alerts route decisions back to the calibrated Bayesian MMM.

---

## Track B: Attribution & MarTech discrepancy lab for "Kryptic" (crypto exchange, web + iOS + Android)

**Client question:** *"GA4, AppsFlyer, our backend and every ad platform give different sign-up numbers. Which is right, and can we trust what Meta, Google and TikTok report?"*

📄 **[Read the 1-page CMO memo →](docs/attribution/p3_cmo_memo.md)** · [Notebook](https://github.com/dhimanvivek0001/measurement-lab/blob/main/notebooks/b01_attribution_discrepancy_lab.ipynb) · [Findings log](https://github.com/dhimanvivek0001/measurement-lab/blob/main/docs/attribution/answers.yaml) · [Bug tickets](https://github.com/dhimanvivek0001/measurement-lab/tree/main/docs/attribution/tickets/)

**Data:** 3 months (Sep–Nov 2025) from 7 sources: backend users (40k), AppsFlyer installs (63k) and in-app events (63k), SKAN postbacks (23k), GA4 daily web data, ad-platform daily reports and invoices. Queried with **SQL (DuckDB)** directly on the CSVs. *(Simulated client data with 13 planted root causes and a sealed answer key.)*

**October, four "truths":** backend 13,346 · AppsFlyer 10,242 · GA4 1,893 · sum of ad platforms 10,081. Every gap was traced to a cause and quantified in a bridge from backend to platform claims.

| # | Root cause | Channel | How it was proven | Type |
|---|---|---|---|---|
| 1 | QA test accounts in production | all | 0.7% of users, **44% of first-trade value** | Broken |
| 2 | Ad account on Los Angeles time | Meta | Daily correlation 0.71 (UTC) → 0.88 (LA) | Normal |
| 3 | Pixel + CAPI not deduplicated (14–20 Oct) | Meta | Claimed ÷ verified 2.25× vs 1.29× normal; ~140 phantom sign-ups | Broken |
| 4 | iOS ATT consent loss | all | iOS 69% "organic" vs Android 12%; SKAN shows 2.7× more paid iOS installs | Normal |
| 5 | SKAN postbacks 1–3 days late | all | Ramp-up at start of data; last 3 days under-counted | Normal |
| 6 | Click-injection install fraud (1–7 Oct) | AdNet X | CTIT < 10s on 25% of installs, 84% from 2 phone models, 6.6% sign-up rate → **~€9k refund** | Broken |
| 7 | Android 5.3.0 renamed key events | all | Names not in tracking plan; **$609k revenue invisible** to dashboards and bidding | Broken |
| 8 | TikTok iOS deep link broken (3–9 Nov) | TikTok | App installs −69%, web sign-ups up | Broken |
| 9 | UTMs stripped by the fallback | TikTok | "(direct)" sign-ups 2.2× normal in GA4 and backend | Broken |
| 10 | Bitcoin-driven organic surge (12–14 Nov) | all | Organic installs 2.1× vs paid clicks 1.5× | Normal |
| 11 | View-through credit | Meta / TikTok | 16–17% of their installs credited from views only; claims rose with the organic surge | Normal |
| 12 | Meta spend in USD, everything else EUR | Meta | Naive totals overstate Meta by 8.7% | Normal |
| 13 | Promo credit on invoice (Oct) | TikTok | Invoice €5,000 below platform spend | Normal |

**Result:** 13 / 13 root causes found with exact dates; size estimates within 3–6% of the sealed truth (event-name drift exact).

**Deliverables:** a one-page CMO memo with the backend-to-platform bridge and spend guidance, and three engineering bug tickets with specs, acceptance criteria and monitoring alerts.

**Key takeaways**
1. **Clean your source of truth first:** 97 test accounts barely moved sign-ups but nearly doubled revenue.
2. **Platform-reported CPA looks 35–70% cheaper than verified CPA.** Don't move budget on platform numbers alone; calibrate with experiments (Track A, Phase 4).
3. **Many "performance changes" are tracking changes:** a release, a renamed event or a broken link can look like a channel collapsing.
4. **Every number needs a time zone, a currency, an attribution window and a consent rule** before it can be compared.

---

## Track C: A/B test of a one-tap first-trade screen for "Kryptic" ([notebook](https://github.com/dhimanvivek0001/measurement-lab/blob/main/notebooks/c01_ab_testing_lab.ipynb))

**Question:** does showing verified users a one-tap first-trade screen increase first trades within 7 days, and should it ship?

**Data:** 60 days of history for design, then a 21-day 50/50 test with 41,069 users (platform, app version, 30-day pre-test sessions, first trade, first-trade USD). *(Simulated with a sealed true effect and planted problems.)*

| Step | What I did | Result |
|---|---|---|
| C1 Design | Baseline 39.8%, two-proportion power formula, verified by 2,000 simulated tests; pre-registered MDE +1.5 pp, 21 days, no early stopping | 16,820 users per group; simulated power 79%, false positives 5.3% |
| C2 SRM check | Chi-square on the split, then by platform × app version and by day | Treatment share 49.0% (p = 0.00005). Android 7.4.0 crashed the new screen before exposure was logged (43% treatment share). Excluded from both arms → 50.2%, p = 0.49 |
| C3 Peeking | 4,000 A/A tests with daily looks; O'Brien-Fleming boundary calibrated by simulation | Daily peeking: **24.6%** false positives vs 5.0%. A peeker would have stopped on day 1 claiming +5.4 pp |
| C4 CUPED | Pre-test sessions as covariate (r = 0.49), validated on 2,000 A/A splits | **24% less variance**: 13 days instead of 17 for the same precision; corrected a chance imbalance between arms |
| C5 Decision | Weekly lifts, whale-robust revenue (p99 cap), decision memo | +2.1 pp over 21 days (CUPED). Revenue +6% capped (p = 0.06), raw mean driven by ~10 whale trades |

**Scored against the sealed truth:** the true lift started at +4.5 pp and **faded to +1.2 pp** (novelty effect). The 21-day CUPED estimate (+2.06 pp) matched the true 21-day average (+2.05 pp), but the long-run lift is **below the +1.5 pp MDE**, and three weeks of data couldn't show the fade (weekly CIs ±1.5 pp). The memo's call, ship with a 5% long-run holdout and use the low end of the CI in the business case, is what protects against this.

**Key takeaways**
1. **Check SRM before reading any result:** a crash that hid 25% of one segment's treatment users biased the lift.
2. **Peeking turns 5% false positives into 25%.** Pre-register a stopping rule, or use a sequential boundary.
3. **CUPED is free precision:** a covariate you already have cut test time by about a quarter.
4. **A significant test is not a long-run forecast:** novelty fades, so keep a holdout before booking the gain.

---

## Skills demonstrated
**Data:** Python, pandas, NumPy, data-quality auditing, reproducible cleaning pipelines, audit logging, Git/GitHub, Google Colab
**Statistics:** regression, constrained least squares, multicollinearity (correlation, VIF), time-series decomposition (STL), bootstrapping, Bayesian inference (MCMC/NUTS, priors, posterior diagnostics: r-hat, ESS, divergences), holdout validation
**SQL & MarTech:** SQL (DuckDB: CTEs, window functions, FILTER, time-zone conversion), MMP data (AppsFlyer installs, in-app events, CTIT), Apple ATT & SKAdNetwork, Meta pixel + Conversions API deduplication, GA4 consent mode, UTM and deep-link tracking, tracking plans, ad-fraud detection, spend-to-invoice reconciliation, bug tickets with acceptance criteria
**Hierarchical modelling:** geo-level MMM, partial pooling / shrinkage, per-region scaling, no-pooling vs complete-pooling comparison
**MLOps & automation:** data contracts and validation checks, scheduled pipelines (GitHub Actions), forecast-based model monitoring, drift alerts, run logs
**Optimisation & decision-making:** marginal ROI, constrained budget optimisation (SciPy), risk-aware guardrails, posterior-based win probability, interactive what-if simulator (HTML/JS)
**A/B testing:** power and sample size (formula + simulation), pre-registration, sample-ratio mismatch (chi-square, segmentation), peeking and sequential testing (O'Brien-Fleming), CUPED variance reduction, A/A validation, winsorisation, novelty effects, holdouts
**Experimentation & causal inference:** power analysis by simulation, minimum detectable effect, geo market selection, geo holdout tests, difference-in-differences, placebo p-values, MMM calibration with lift tests
**Marketing science:** MMM, adstock (geometric and Weibull), saturation curves, CPM reconciliation, ROI and marginal ROI, seasonality and trend control, PyMC-Marketing
**Consulting:** root-cause analysis, client communication, presenting uncertainty to non-technical stakeholders, model validation and honest reporting

## How to run
```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install pandas numpy scipy statsmodels matplotlib jupyter
python src/clean.py               # raw → clean data + change log
pip install duckdb
jupyter notebook                  # notebooks/a01, a02, a04, b01
```
The Bayesian notebooks (`a03`, `a05`) run in **Google Colab** (`pip install pymc-marketing`) and read the clean data directly from this repo. The geo-experiment notebook (`a04`) runs locally.

## Project structure
```
data/raw/      client files as received (never edited): Track A national weekly, country-level, geo-test; attribution/ = Track B sources
data/clean/    cleaned data + change log
docs/          case study, interview walkthrough, client communication (data-request email, results summary); attribution/ = CMO memo, findings log, bug tickets
notebooks/     a01 data audit · a02 MMM model · a03 Bayesian MMM + validation · a04 geo experiment · a05 calibrated MMM · a06 budget optimiser · a07 geo audit · a08 hierarchical geo MMM · b01 attribution discrepancy lab · c01 A/B testing lab
pipeline/      monthly refresh: data checks, fast monitoring model, reports (python pipeline/refresh.py)
reports/       monthly refresh reports, run log, ROI history
dashboard/     budget_simulator.html (interactive what-if planner, open in a browser)
src/           clean.py (reproducible cleaning)
```