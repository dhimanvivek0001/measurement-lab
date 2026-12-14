# [TRACKING] <one-line problem, e.g. "Meta CompleteRegistration double-counted: pixel + CAPI not deduplicated">

**Type:** Bug · **Priority:** P1 (affects spend decisions) · **Owner:** growth-engineering · **Reporter:** MarTech

## Impact (numbers, not adjectives)
- What's wrong, since when, and how big: e.g. "Meta reports 2.3x verified web sign-ups from 14 Oct; about N phantom conversions; Meta's bidding is optimising on inflated signals."

## Evidence
- Query: `sql/0X_....sql` · chart / table pasted here
- First bad date vs the last release (which version?)

## Root cause (hypothesis)
-

## Expected behaviour (spec)
- Event name, where it fires, required properties, dedup key, which platforms receive it (pixel / CAPI / SDK / MMP)
- Consent behaviour (what happens when the user declines)

## Acceptance criteria
- [ ] Verified in Meta Events Manager test events: one event per sign-up, deduplicated
- [ ] Platform vs internal ratio back within normal band for 3 consecutive days
- [ ] Monitoring alert added (see `monitors.md`)

## Rollback / mitigation until fixed
-
