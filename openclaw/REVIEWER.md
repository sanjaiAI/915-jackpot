> **SUPERSEDED 2026-12-12:** owner decision — Muse replaces Gemini as Challenger; the Gemini reviewer agent is retired. Current charter: `docs/challenger-charter.md`. Retained for history.

# Gemini Challenger — OpenClaw reviewer scope (DRAFT, not deployed)

Owner direction (2026-12-11): use Gemini as reviewer/Challenger for 915-jackpot. Deployment stays **OpenClaw only**, so the recommended shape is a Gemini-powered reviewer agent inside OpenClaw — not a GitHub Actions agent.

## Why not the subscription directly

- A Google AI subscription does not include Gemini API usage; API keys from Google AI Studio are billed/managed separately (AI Pro includes monthly Google Cloud credits via the Developer Program that can offset API cost, but they must be claimed/applied).
- OpenClaw's supported Gemini route is the AI Studio API key (`google/*` provider, `GEMINI_API_KEY`). The Gemini CLI OAuth route into third-party tools is explicitly against Google's terms and OpenClaw itself flags it as unofficial with reported account restrictions — do not use it.
- The subscription still works manually: paste the exact committed text + SHA into Gemini web and relay the verdict back (the SENSEX Builder–Challenger pattern). Zero cost, but manual, and Gemini web cannot read a private repo directly.

## Agent draft

| Scope item | Draft |
|---|---|
| Agent | `915-jackpot-challenger` on the same OpenClaw gateway as the monitor agent |
| Model | Gemini via OpenClaw `google/*` provider, AI Studio API key in the gateway secret store only (never repo, never chat) |
| Trigger | On demand when the Builder posts a new spec version or result set; optional weekly sweep |
| Reads | `docs/SPEC.md`, `daily_monitoring/ledger.csv`, `report.md`, `evaluate.py`, at a named commit SHA |
| Writes | Reviews only: `reviews/<date>-<sha>.md` and/or a repo issue comment. Never edits spec, code, or ledger |
| Instructions | `GEMINI.md` in the repo root is the Challenger charter |
| Gate | A variant advances only with a `READY` (0 blockers) verdict on the exact SHA **and** the owner's explicit finalization. `BLOCKED` verdicts must be answered with evidence, not argument |

## Cost note

Periodic reviews are small: a spec + ledger review is a few tens of thousands of tokens. The AI Studio free tier may cover this; if rate limits bite, the subscription's monthly Cloud credits are the next step before any new spend. No paid tier is enabled without the owner's explicit go.
