# [TRACKING-003] TikTok iOS deep link falls back to mobile web and strips UTMs

**Type:** Bug · **Priority:** P2 · **Owner:** mobile engineering (iOS) + web engineering · **Reporter:** MarTech

## Impact
- **3–9 Nov 2025:** TikTok iOS app installs fell to 53 (normal ~169/week). Users landed on the mobile website instead.
- The redirect dropped `utm_source=tiktok`, so those sign-ups showed as **(direct)** in GA4 (203 vs ~92) and had no source in our database (506 web sign-ups without UTM vs ~319). TikTok looked broken in our reports while still claiming the conversions itself.

## Evidence
- Notebook Step B7: weekly TikTok iOS installs (AppsFlyer), web sign-ups without UTM (backend), GA4 (direct) and tiktok sign-ups.

## Root cause (hypothesis)
- The OneLink / universal-link configuration for the TikTok campaign stopped opening the app on iOS, and the web fallback URL doesn't forward query parameters.

## Expected behaviour (spec)
- TikTok ad tap opens the app if installed, otherwise the App Store, with attribution preserved.
- Any web fallback **must forward all `utm_*` and click-ID parameters** (`ttclid`).

## Acceptance criteria
- [ ] Test taps from a TikTok test ad on iOS (app installed / not installed) open the app / App Store
- [ ] Forced web fallback keeps `utm_source=tiktok` and `ttclid` in the landing URL and in the sign-up record
- [ ] Monitor: alert when weekly installs by platform × network drop >50%, or when (direct) web sign-ups rise >50% week-on-week

## Mitigation until fixed
- Treat 3–9 Nov TikTok results as under-reported in internal dashboards; don't cut TikTok budget based on that week.
