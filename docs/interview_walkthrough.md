# Interview walkthrough: 2 minutes, then follow-ups

## The 2-minute version (say it, don't read it)

**1. The setup (15 s)**
"I built a measurement portfolio as three simulated client engagements: a B2B SaaS company, an Indian FMCG brand and a crypto app. Each dataset had planted problems and a sealed answer key, so I could grade every method against the truth instead of against how good it looked."

**2. The MMM story (45 s)**
"For the SaaS client, my first regression fitted well but would have cut Google and SEO, two of the three best channels, because LinkedIn and Google budgets move together. A Bayesian MMM gave honest ranges, but Google was still anywhere from €1 to €35 per €1. So I designed a geo holdout test: power analysis by simulation, matched markets, difference-in-differences. It measured €8.37, and calibrating the model with it cut the error on Google's ROI from about €2 to 55 cents."

**3. The decision story (30 s)**
"Then the budget question. The optimiser's bold plan promised €570k more pipeline. When I scored it against the truth, it actually lost leads, because it halved the channel the model was most wrong about. So I recommend ±15% moves plus experiments on the most uncertain channels, and I built a live simulator so the CMO can see the risk, not just the forecast."

**4. Attribution and testing (20 s)**
"For the crypto app I reconciled seven data sources in SQL and traced all 13 discrepancies, from a Meta pixel double count to an Android release hiding $609k of revenue. And I ran an A/B test end to end, catching a sample-ratio mismatch and showing daily peeking turns 5% false positives into 25%."

**5. Close (10 s)**
"The common thread: audit first, validate on what the model hasn't seen, report ranges, and let experiments overrule models."

## Likely follow-ups and short answers

| Question | Answer |
|---|---|
| Why Bayesian MMM? | Priors stop impossible answers, and the posterior gives ranges you can make decisions with. My first OLS gave negative and zero ROIs |
| What's adstock / saturation? | Adstock: ads keep working after the week they run (carry-over). Saturation: each extra euro buys less. Getting the adstock *shape* right mattered more than tuning: switching to a delayed shape put all 5 true ROIs inside the ranges |
| How did you calibrate? | Fed the geo test's lift (spend change, SQL change, uncertainty) into PyMC-Marketing as a lift-test likelihood, so the curve must agree with the experiment |
| Why did the experiment read low? | Carry-over: ads keep working for a week or two after a pause, so a short holdout under-counts the loss |
| Why hierarchical? | Regions are related. Partial pooling lets noisy regions borrow strength, so ranges were 3–4× tighter than the national model without the over-fitting of separate regional models |
| How do you pick experiment markets? | Back-test every candidate group on history and pick the one with the least noise that the business can live with. I rejected the statistically best group because it paused Google in the two biggest markets |
| What's CUPED? | Subtract what each user's pre-test behaviour already predicts. It cut variance 24% here, so tests finish about 4 days sooner |
| What's the biggest risk in MMM? | Confident wrong answers: tight priors on unmeasurable channels, or optimisers trusting the model. Ranges, guardrails and experiments are the defence |
| How would you run this in a real company? | Monthly refresh with data checks in front of the model, a quarterly Bayesian rebuild, and a standing experiment roadmap that tests the widest, most expensive uncertainties first |
| What would you do differently with real data? | Spend more time on the data request and business context: price changes, promotions, sales-team capacity. And agree the decision each analysis feeds *before* modelling |

## One number to remember per project
- MMM: **€1.94 → €0.55** (Google ROI error after calibration)
- Budget: **bold plan lost leads** despite a +€570k forecast
- Geo-level: **3–4× tighter** ranges with partial pooling
- Attribution: **13 / 13** causes, **$609k** hidden revenue
- A/B: peeking **5% → 25%** false positives; CUPED **−24%** variance
