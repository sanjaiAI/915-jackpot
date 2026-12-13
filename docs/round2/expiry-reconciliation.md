<!-- Provenance: Muse (Challenger+infra) 2026-12-13, reconciling dataset-archive expiry validation (manifest commit 6ce42c6) against Phase A counts (29ca552) and frozen inputs (9c2a799) before Phase B. Counts/evidence only — no P&L. -->

# Expiry-calendar reconciliation — 36 validation inconsistencies

## Question

The dataset archive's expiry validation (`/opt/fewg/recorded-data/915-dev/reference/expiry-validation.json` on fewg-vm) marked 170/206 expiry days "consistent" and 36 inconsistent. Phase A counts and `docs/round2/frozen/expiry-map.json` use a calendar-derived map (Thursdays, Tuesdays from 2025-09-02, holiday shifts to previous trading day). Does the frozen map need correction before Phase B?

## Answer

**No. The frozen expiry map stands; Phase A expiry-availability counts stand unchanged.** The 36 inconsistencies are an artifact of the validation method, not wrong expiry dates. One genuine calendar error was found — in the *archive reference* calendar, not the frozen map (2025-10-20/21, below).

## What the validation actually tested

Per `/root/build_manifest.py` on fewg-vm, an expiry day was "consistent" iff the code-1 ATM CE **final-bar (15:29) close** satisfied both `close < 0.25 × code-2 close` and `close ≤ intrinsic + ₹10`. It is a single-print test on the last minute of expiry day — exactly where Dhan rolling data is least reliable.

## Pattern in the 36 flagged days

- Weekdays: 22 Thu, 10 Tue, 2 Mon, 1 Wed, 1 Fri — the same mix as the 170 consistent days (110 Thu, 50 Tue, 6 Wed, 4 Mon). No holiday-shift concentration (shifted expiries 2023-06-28, 2025-04-30 behave like the rest).
- Monthly expiries: 6/36 flagged vs 42/170 consistent — not a monthly effect.
- By year: 2023: 6, 2024: 6, 2025: 14, 2026: 10 (2026 is outside the S6 dev window).
- In 35 of 36 cases the code-1 ATM premium shows textbook expiry-day decay intraday (single digits by 15:15 in 75% of flagged days; median residual time value at 15:15 is ₹2.5) and then spikes or goes stale in the final minutes. If the date were not the expiry, code-1 would still carry ~7 days of time value (≈ code-2 level, ₹105–315); observed flagged closes are ₹12–45 in 32 of 36 cases.

Worst cases, code-1 ATM CE close by time (spot/K move with ATM offset):

| Expiry | 12:00 | 15:00 | 15:15 | 15:29 (validation print) | IV on 15:29 bar |
|---|---:|---:|---:|---:|---:|
| 2025-05-08 | 9.4 | 31.1 | 5.45 | **123.8** | 916% |
| 2024-09-12 | 56.75 | 20.25 | 8.0 | **89.15** | 585% |
| 2025-04-30 | 27.95 | 4.2 | 7.55 | **83.9** | 653% |
| 2023-02-16 | 28.5 | 20.6 | 0.35 | **35.6** | 276% |
| 2023-11-02 | 9.8 | 2.95 | 30.25 (volume 0) | **30.25** (volume 0) | — |
| 2023-10-19 | 25.7 | 1.5 | 30.0 (volume 0) | **24.95** | — |

Two artifact shapes: (1) a spurious final-bar print with absurd implied volatility after genuine decay; (2) zero-volume stale prints from 15:15 onward after the premium had already decayed (2023-10-19, 2023-11-02, 2023-12-14). Both are Dhan rolling-data defects in the expiry-day closing minutes, not calendar errors.

The one exception is 2026-12-11 (residual ₹139.5 all afternoon): a Friday, not an expiry at all. It is the archive reference calendar's truncated tail (its last entry is the archive's last session). It lies outside the frozen map (ends 2026-02-24) and outside the S6 dev window; no S6 impact. It should not be used as an expiry date by any future consumer of the archive reference calendar.

## The one real calendar disagreement — frozen map is right

Frozen map and archive reference calendar agree on all 166 expiries in the frozen range except Diwali week 2025: frozen has **2025-10-20**, archive calendar has 2025-10-21 (its empirical session list contains the Muhurat session, so it applied no shift). The data decides for the frozen map: on 2025-10-20 the code-1 ATM CE decays 72.15 → 1.05 (15:15) → 0.05 (15:29) — expiry-day behaviour — and 2025-10-21 has no rolling option data at all. The validator also omitted 2025-10-20 entirely, which is why it appears in neither list. Phase A's treatment (2025-10-21 determinate special-session exclusion; 2025-10-20 selectable expiry) is correct.

## Impact on S6-OD2

- 125 of 741 Phase A sessions (27 distinct expiries, 2023-02-16 … 2025-12-23, plus one Dec-2025 entry selecting 2026-01-13) select a flagged expiry. Since every flagged date in the dev window is a true expiry, **no session's selected expiry changes and Phase A counts (245/245/247, zero expiry-window failures) stand as published.** No re-run needed.
- Phase B / dev backtest exposure to the artifact itself is nil by construction: S6 enters at 15:21 with 7–14 DTE and exits by 09:30 next session, so it never reads expiry-day closing bars of its held contract. The engine's reconstruction code mapping (`1 + #expiries in [session, expiry)`) depends only on the expiry list, which this reconciliation validates.
- General caution recorded for any future strategy touching expiry-day closes in this archive: treat final-bar (and zero-volume late) prints on expiry day as unreliable; prefer ≤15:15 bars with volume > 0.

## Recommendation

Fix the archive validator to test the 15:15 bar (or last volume>0 bar ≤15:25) instead of the 15:29 close, and correct the archive reference calendar's 2025-10-21 entry and 2026 tail truncation. Neither change affects S6-OD2 frozen inputs, which are not modified by this note.
