# Measurement Lab: Marketing Mix Modelling, Attribution & Experimentation

Hands-on marketing measurement projects, built step by step the way a measurement consultancy would run a client engagement: audit the data, model it, validate it, quantify uncertainty, and explain the results in plain business language.

**Track A: Marketing Mix Modelling (MMM)** · Phases 1–3 complete
**Track B: Attribution & MarTech discrepancy analysis** · planned
**Track C: A/B testing & experimentation** · planned

---

## Track A: MMM for "LedgerFlow" (B2B fintech SaaS)

**Client question:** *Which marketing channels actually generate sales-qualified leads (SQLs), and where should next year's budget go?*

📄 **[Read the 1-page client results summary →](docs/p2_client_results_summary.md)**

**Data:** 3 years of weekly data (Jan 2023 – Dec 2025, 156 weeks): SQLs plus spend and impressions for LinkedIn, Google Search, Events, Content/SEO and Webinars. *(Simulated client data with realistic, deliberately planted data problems and a sealed "true ROI" answer key, used to grade each modelling approach.)*

### Phase 1: Data audit and cleaning ([notebook](notebooks/a01_client_c_first_look.ipynb) · [cleaning script](src/clean.py))

Four data problems were found, root-caused and fixed before any modelling:

| # | Problem | How it was found | Fix |
|---|---|---|---|
| 1 | Christmas week 2023 missing | Compared against a complete weekly calendar | Week added; values estimated and flagged |
| 2 | LinkedIn spend of −€3,200 (a refund recorded over real spend) | Negative-value check; impressions showed ads were running | Rebuilt from impressions × normal CPM (~€10.3k) |
| 3 | Content/SEO quarter prepaid in one week (13× normal), then 12 weeks of €0 | Spend vs impressions mismatch | Spread evenly across the 13 weeks it covered |
| 4 | LinkedIn impressions double-counted for 10 weeks | CPM scan: cost per 1,000 impressions halved overnight | Impressions rebuilt from spend; weeks flagged |

Also profiled the KPI (≈10–13% yearly growth; August low, Oct–Nov peak), checked channel overlap (LinkedIn–Google correlation 0.68, VIF 1.87), and wrote a [client data-request email](docs/p1_client_email.md). Every correction is reproducible (`python src/clean.py`), flagged in the data, and recorded in a [change log](data/clean/client_c_cleaning_log.json).

### Phase 2: First MMM model ([notebook](notebooks/a02_client_c_mmm.ipynb))

- **Adstock** (carry-over) and **saturation** (diminishing returns) built from scratch
- **Constrained regression** (no negative marketing effects) + **grid search** for each channel's carry-over
- **Block bootstrap** (500 refits) to report ROI **ranges** instead of single numbers
- **Priors built from scratch** (regularising towards a prior ROI) to see how assumptions change answers

**Finding:** the first model fitted well (R² 0.62) but gave impossible negative ROIs, because LinkedIn and Google budgets move together. With constraints, Google and SEO came out at **zero**, which means *unmeasurable with this data*, not *ineffective*. The recommendation was to **test them, not cut them**.

### Phase 3: Bayesian MMM + validation ([notebook](notebooks/a03_client_c_bayesian_mmm.ipynb))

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

### Next
- **Phase 4:** Geo-experiment design (power analysis, test vs control markets) to measure the uncertain channels directly

---

## Skills demonstrated
**Data:** Python, pandas, NumPy, data-quality auditing, reproducible cleaning pipelines, audit logging, Git/GitHub, Google Colab
**Statistics:** regression, constrained least squares, multicollinearity (correlation, VIF), time-series decomposition (STL), bootstrapping, Bayesian inference (MCMC/NUTS, priors, posterior diagnostics: r-hat, ESS, divergences), holdout validation
**Marketing science:** MMM, adstock (geometric and Weibull), saturation curves, CPM reconciliation, ROI and marginal ROI, seasonality and trend control, PyMC-Marketing
**Consulting:** root-cause analysis, client communication, presenting uncertainty to non-technical stakeholders, model validation and honest reporting

## How to run
```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install pandas numpy scipy statsmodels matplotlib jupyter
python src/clean.py               # raw → clean data + change log
jupyter notebook                  # notebooks/a01, then a02
```
The Bayesian notebook (`a03`) runs in **Google Colab** (`pip install pymc-marketing`) and reads the clean data directly from this repo.

## Project structure
```
data/raw/      client file as received (never edited)
data/clean/    cleaned data + change log
docs/          client communication: data-request email, results summary
notebooks/     a01 data audit · a02 MMM model · a03 Bayesian MMM + validation
src/           clean.py (reproducible cleaning)
```