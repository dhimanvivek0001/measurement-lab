# Measurement Lab: Marketing Mix Modelling, Attribution & Experimentation

Hands-on marketing measurement projects, built step by step the way a measurement consultancy would run a client engagement: audit the data, model it, quantify uncertainty, and explain the results in plain business language.

**Track A: Marketing Mix Modelling (MMM)** · in progress
**Track B: Attribution & MarTech discrepancy analysis** · planned
**Track C: A/B testing & experimentation** · planned

---

## Track A: MMM for "LedgerFlow" (B2B fintech SaaS)

**Client question:** *Which marketing channels actually generate sales-qualified leads (SQLs), and where should next year's budget go?*

📄 **[Read the 1-page client results summary →](docs/p2_client_results_summary.md)**

**Data:** 3 years of weekly data (Jan 2023 – Dec 2025, 156 weeks): SQLs plus spend and impressions for LinkedIn, Google Search, Events, Content/SEO and Webinars. *(Simulated client data with realistic, deliberately planted data problems.)*

### Phase 1: Data audit and cleaning ([notebook](notebooks/a01_client_c_first_look.ipynb) · [cleaning script](src/clean.py))

Before modelling, every input was checked. Four data problems were found, root-caused and fixed:

| # | Problem | How it was found | Fix |
|---|---|---|---|
| 1 | Christmas week 2023 missing | Compared against a complete weekly calendar | Week added; values estimated and flagged |
| 2 | LinkedIn spend of −€3,200 (a refund recorded over real spend) | Negative-value check; impressions showed ads were running | Rebuilt from impressions × normal CPM (~€10.3k) |
| 3 | Content/SEO quarter prepaid in one week (13× normal), then 12 weeks of €0 | Spend vs impressions mismatch | Spread evenly across the 13 weeks it covered |
| 4 | LinkedIn impressions double-counted for 10 weeks | CPM scan: cost per 1,000 impressions halved overnight | Impressions rebuilt from spend; weeks flagged |

Also profiled the KPI (≈10–13% yearly growth; August low, Oct–Nov peak), checked channel overlap (LinkedIn–Google correlation 0.68, VIF 1.87), and wrote a [client data-request email](docs/p1_client_email.md) with a default assumption for every open question.

Every correction is reproducible (`python src/clean.py`), flagged in the data, and recorded in a [change log](data/clean/client_c_cleaning_log.json).

### Phase 2: First MMM model ([notebook](notebooks/a02_client_c_mmm.ipynb))

- **Adstock** (carry-over effect) and **saturation** (diminishing returns, Hill curve) built from scratch
- **Regression model** with trend + seasonality + 5 channels
- **Constrained regression** (no negative marketing effects) + **grid search** for each channel's carry-over
- **Block bootstrap** (500 refits) to report ROI **ranges**, not single numbers

**Results (€ of sales pipeline per €1 spent):**

| Channel | Best guess | 90% range | Confidence |
|---|---|---|---|
| Events | 13.1 | 9.0 – 16.3 | High |
| LinkedIn | 12.3 | 2.5 – 19.4 | Medium |
| Webinars | 0.7 | 0 – 2.5 | Low effect |
| Google Search | 0 | 0 – 18.8 | Not measurable with this data |
| Content/SEO | 0 | 0 – 66 | Not measurable with this data |

**Key takeaways**
1. **A good fit is not enough.** The first model fitted well (R² 0.62) but gave impossible negative ROIs, caused by LinkedIn and Google moving together.
2. **Some channels can't be measured from historical data alone.** Google moves with LinkedIn; SEO spend never changes. Recommendation: don't cut them, **test them** (e.g. pause Google in one market for 4 weeks).
3. **Report uncertainty honestly.** Ranges show the client what's known, what isn't, and what to do next.

### Next
- **Phase 3:** Bayesian MMM with priors (PyMC-Marketing / Google Meridian)
- **Phase 4:** Geo-experiment design to measure Google and SEO directly

---

## Skills demonstrated
**Data:** Python, pandas, NumPy, data-quality auditing, reproducible cleaning pipelines, audit logging, Git/GitHub
**Statistics:** regression, constrained least squares, multicollinearity (correlation, VIF), time-series decomposition (STL), z-scores, bootstrapping
**Marketing science:** MMM, adstock, saturation curves, CPM reconciliation, ROI and marginal ROI, seasonality and trend control
**Consulting:** root-cause analysis, client communication, presenting uncertainty to non-technical stakeholders

## How to run
```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install pandas numpy scipy statsmodels matplotlib jupyter
python src/clean.py               # raw → clean data + change log
jupyter notebook                  # open notebooks/a01 then a02
```

## Project structure
```
data/raw/      client file as received (never edited)
data/clean/    cleaned data + change log
docs/          client communication: data-request email, results summary
notebooks/     a01 data audit · a02 MMM model
src/           clean.py (reproducible cleaning)
```