# Why our October sign-up numbers don't match: a one-page explainer

**For:** CMO, Performance Marketing, Finance · **From:** MarTech · **Period:** October 2025 (evidence covers Sep–Nov)
**Evidence:** [`notebooks/b01_attribution_discrepancy_lab.ipynb`](../../notebooks/b01_attribution_discrepancy_lab.ipynb) · findings log: [`answers.yaml`](answers.yaml)

## The answer in three lines
1. **Our backend is the source of truth: 13,249 real sign-ups in October** (after removing 97 QA test accounts).
2. The other tools aren't "wrong". Each counts a different slice with different rules. **Ad platforms over-claim**: their cost per sign-up looks 35–70% cheaper than what we can verify.
3. **Seven things are actually broken** and need fixing; six are normal methodology differences we adjust for.

## The four numbers you've been seeing
| Source | Oct sign-ups | What it actually counts |
|---|---:|---|
| Internal backend | 13,346 | Every account created (incl. 97 QA test accounts) |
| AppsFlyer (MMP) | 10,242 | App registrations only (iOS + Android), no web |
| GA4 | 1,893 | Web only, and only visitors who accepted cookies |
| Sum of ad platforms | 10,081 | What Meta + Google + TikTok each credit themselves with, by their own rules |

## The bridge: from our backend to what the platforms claim
| Step | Sign-ups |
|---|---:|
| Internal backend | 13,346 |
| − QA test accounts (`@kryptic-qa.io`) | −97 |
| **= Real customers** | **13,249** |
| − Web sign-ups with no paid UTM (organic, direct, lost UTMs) | −1,472 |
| − App registrations AppsFlyer files as organic | −4,010 |
| **= Paid sign-ups we can verify** | **7,767** |
| − AdNet X (doesn't report sign-ups) | −730 |
| + iOS paid sign-ups hidden by Apple's tracking prompt (ATT), recovered via SKAN | ≈ +2,526 |
| + Meta double-count: pixel + server event not deduplicated (14–20 Oct) | ≈ +140 |
| + View-through credit, attribution windows, overlap between platforms | ≈ +378 |
| **= Sum of ad platform claims** | **10,081** |

## What's broken (needs a fix) vs what's normal (needs explaining)
**Broken (7)**
| Issue | Impact |
|---|---|
| Meta pixel + CAPI not deduplicated, 14–20 Oct (web release dropped `event_id`) | ~140 phantom Meta sign-ups; Meta bidding trained on 2.25× inflated signals |
| Android 5.3.0 renamed `af_kyc_passed` / `af_first_trade` (from 28 Oct) | 5,622 events and **$609k first-trade revenue** invisible to dashboards and to ad-platform bidding |
| TikTok iOS deep link fell back to mobile web, 3–9 Nov | TikTok iOS installs −69% that week; users moved to web |
| …and the fallback stripped UTMs | ~190 extra "direct" web sign-ups; TikTok under-credited in our reports |
| AdNet X click-injection fraud, 1–7 Oct | ~2,300–2,450 fake installs billed at €4 → **claim ~€9.2–9.8k refund** |
| QA test accounts in production data | 0.7% of users but **44% of first-trade value** |
| Meta spend summed in USD with EUR spend | Meta cost overstated 8.7% in any naive total |

**Normal methodology differences (6)**: Meta reports on Los Angeles time · Meta/TikTok count 1-day view-through · ~63% of iOS users deny tracking (paid installs look organic) · SKAN postbacks arrive 1–3 days late (last 3 days always under-counted) · the 12–14 Nov Bitcoin-driven organic surge (platforms claimed part of it) · TikTok October invoice includes a €5,000 promo credit (use invoices for cost).

## What it means for spend decisions
| Platform | CPA the platform implies | CPA we can verify (invoiced cost ÷ click-verified sign-ups) |
|---|---:|---:|
| TikTok | €13.35 | €22.75 |
| Google | €16.68 | €25.02 |
| Meta | €18.73 | €27.56 |
| AdNet X | — | €26.71 (before fraud refund) |

The true CPA sits **between** the two columns (the verified one can't see iOS users who denied tracking).
- **Don't** use platform-reported CPA to move budget between channels. Use verified CPA plus geo experiments (see Track A, Phase 4).
- **Don't** judge iOS campaigns on the last 3 days of data, or judge any campaign on 12–14 Nov.
- **Pause scaling on AdNet X** until the refund is agreed and fraud protection is on; its clean installs also convert at 30% vs ~55% elsewhere.
- Exclude 14–20 Oct from any Meta performance review.

## Fixes in flight
| Issue | Ticket | Owner | ETA |
|---|---|---|---|
| Meta CAPI dedup (`event_id`) | [TRACKING-001](tickets/TRACKING-001_meta_capi_dedup.md) | Web engineering | Next web release |
| Android event names | [TRACKING-002](tickets/TRACKING-002_android_event_names.md) | Mobile engineering | Android 5.3.1 |
| TikTok iOS deep link + UTM pass-through | [TRACKING-003](tickets/TRACKING-003_tiktok_deeplink_utm.md) | Mobile + web engineering | Next iOS release |
| AdNet X refund + Protect360 | Finance / MarTech | MarTech | This month |
| Exclude QA domain, add `is_test` flag | Data engineering | Data | This sprint |
| FX conversion + invoice-based cost in reporting | Analytics | MarTech | This sprint |
