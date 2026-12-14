# [TRACKING-001] Meta CompleteRegistration double-counted: pixel + CAPI not deduplicated

**Type:** Bug · **Priority:** P1 (affects spend decisions) · **Owner:** web engineering · **Reporter:** MarTech

## Impact
- From **14 Oct 2025**, Meta reported **2.25× verified web sign-ups** (normal 1.29×) for 7 days.
- About **140 phantom web sign-ups**; Meta's bidding optimised on inflated conversion signals that week.

## Evidence
- Notebook `b01_attribution_discrepancy_lab.ipynb`, Step B3: daily Meta claimed ÷ verified web sign-ups (on Los Angeles days).
- Ratio steps from ~1.3 to 2.0–2.6 on 14 Oct and returns on 21 Oct. First bad day matches web release **v4.12**.

## Root cause (hypothesis)
- v4.12 stopped sending `event_id` on the browser pixel `CompleteRegistration` event. Meta can only deduplicate pixel and CAPI events that share the same `event_id`, so every sign-up counted twice.

## Expected behaviour (spec)
- Event `CompleteRegistration`, fired once on account creation, via **both** pixel and CAPI.
- Both carry the **same** `event_id` (e.g. the internal `user_id` + event timestamp hash).
- Consent: if the user declines marketing cookies, the pixel does not fire; CAPI sends only with consent.

## Acceptance criteria
- [ ] Meta Events Manager → Test events: one deduplicated event per test sign-up
- [ ] Deduplication rate in Events Manager > 90% for 3 consecutive days
- [ ] Meta claimed ÷ verified web ratio back inside 1.1–1.5 for 3 consecutive days
- [ ] Monitor: alert when the daily ratio exceeds 2× its 28-day median

## Mitigation until fixed
- Exclude 14–20 Oct from Meta performance reviews; tell the Meta account team so they can annotate the account.
