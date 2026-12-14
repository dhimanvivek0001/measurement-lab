# [TRACKING-002] Android 5.3.0 sends kyc_passed / first_trade instead of af_kyc_passed / af_first_trade

**Type:** Bug · **Priority:** P1 (revenue invisible to bidding) · **Owner:** mobile engineering (Android) · **Reporter:** MarTech

## Impact
- Since Android **5.3.0 (28 Oct 2025)**, KYC and first-trade events arrive under names that aren't in the tracking plan.
- **5,622 events** and **$608,990** of first-trade revenue are invisible to AppsFlyer dashboards and to the ad networks that receive these events for bidding. Android first trades appear to fall ~85%.

## Evidence
- Notebook Step B6: event names in `mmp_in_app_events` vs `tracking_plan.yaml`; split by app version (only 5.3.0 affected); weekly chart.

## Root cause (hypothesis)
- The `af_` prefix was dropped from two event constants in the 5.3.0 analytics refactor.

## Expected behaviour (spec)
- `af_kyc_passed` (required: `customer_user_id`) fires when KYC is approved.
- `af_first_trade` (required: `customer_user_id`, `revenue_usd`) fires on the first executed trade.
- Names must match `tracking_plan.yaml` exactly on iOS and Android.

## Acceptance criteria
- [ ] Android 5.3.1 sends `af_kyc_passed` and `af_first_trade`, verified in AppsFlyer SDK test mode
- [ ] Zero events with names outside the tracking plan for 7 days
- [ ] Monitor: alert on any new event name not in the tracking plan, and on >50% week-on-week drop of a key event per platform

## Mitigation until fixed
- Reporting uses the `app_events` view that maps old names to standard names.
- Ask AppsFlyer to map `kyc_passed` / `first_trade` to the standard events in the dashboard so partner postbacks resume.
