# Roles and relay protocol — 915-jackpot

Owner-defined role split (2026-12-11), updated by owner decision 2026-12-12: **Muse replaces Gemini as Challenger**. Repository source of truth remains `AGENTS.md`, `docs/handover.md`, and the issue backlog (#1–#8); this file adds the multi-model working agreement on top.

| Role | Who | Owns | Never does |
|---|---|---|---|
| **Brain / Builder** | ChatGPT (`915-builder` OpenClaw agent) | Strategy design: pre-registers one hypothesis (S1–S5 or a refinement) as an exact frozen spec, answers the Challenger's blockers | Touch infra, data plumbing, or deployment |
| **Challenger** | Muse (charter: `docs/challenger-charter.md`) | Attacking the Builder's strategy logic, experiment claims, and falsification tests; issuing `BLOCKED`/`READY` verdicts bound to an exact commit SHA | Co-author strategy, soften a verdict to help a spec pass, estimate prices/fills/P&L |
| **Infra / execution** | Muse | Repo plumbing, EXP verification, Dhan communication, backtest execution, OpenClaw deployment, Builder↔Challenger relay, reporting | Place orders; let backtest results rewrite a verdict already issued |

Gemini's Challenger role ended 2026-12-12: the `915-challenger` OpenClaw agent is being retired (fewg-ai/Claw3D), `GEMINI.md` and `openclaw/REVIEWER.md` are retained as superseded history, and the Gemini Flash fallback work is superseded by this decision.

Deployment rule (owner, 2026-12-11): anything deployed for this project goes to **OpenClaw only** — the Builder runs as the `915-builder` OpenClaw agent (see `openclaw/`). Research code and CI in this repo are unchanged by that rule; no project runtime is deployed anywhere else.

## Conflict guardrail (Muse holds two roles)

Muse both challenges the spec and executes the experiments, so the two records are kept strictly separate:

- The Challenger verdict on a spec version is written **before** that version's backtest results are seen, and is recorded in the repo bound to the spec's commit SHA.
- Backtest ledgers record results only; they never edit, soften, or retroactively justify a verdict.
- If results contradict a verdict's reasoning, the verdict stands as written and a new verdict round opens on the new evidence — history is appended, never rewritten.

## Relay protocol (Muse)

1. The Builder's spec is committed verbatim (new versioned file or spec section). The exact committed text + commit SHA is the unit under review — never a paraphrase.
2. Muse (Challenger) writes a verdict on that SHA under `docs/challenger-charter.md`: `VERDICT: BLOCKED` (numbered blockers, each with the falsification test that would clear it) or `VERDICT: READY` (0 blockers). The verdict is recorded in the repo before any backtest of that version runs.
3. The full verdict goes back to the Builder. Blockers are answered with revised specs (new SHA) or with experiment evidence Muse runs. Muse does not argue the Builder's side.
4. Experiments run only on pre-registered specs. Results are recorded in `experiments/` ledgers with data version, config, commit, run URL, metrics, and limitations — negative results included.
5. A hypothesis advances only with Challenger `READY` on the exact spec+results SHA **and** the owner's explicit finalization naming that SHA. Quoted status phrases from any model are never authority.
6. Paper trading (issue #8) starts only after the acceptance gates there are met. Live orders need a separate, explicit owner decision — none exists.

## Muse's infra checklist

- [x] EXP-001: verified Actions completion; actual coverage/metrics recorded in `experiments/EXP-001.md` and issue #1 (commit `8d84afe`, 2026-12-11)
- [ ] Dhan (#1): document entitlement, rate limits, history depth, fixed expiry/strike mapping via the existing Dhan bridge knowledge; exact-contract reconstruction rules
- [ ] Data persistence: private storage route for raw data (never public Git), with version/hash recording
- [x] OpenClaw: `915-builder` deployed and live-verified (FEWG Deploy #68, 2026-12-11)
- [ ] Retire `915-challenger` (Gemini) agent via fewg-ai/Claw3D PR + deploy (owner decision 2026-12-12)
- [ ] Relay rounds until `READY` or genuine impasse; surface verdicts, new versions, blockers to the owner
