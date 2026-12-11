# Roles and relay protocol — 915-jackpot

Owner-defined role split (2026-12-11). Repository source of truth remains `AGENTS.md`, `docs/handover.md`, and the issue backlog (#1–#8); this file adds the multi-model working agreement on top.

| Role | Who | Owns | Never does |
|---|---|---|---|
| **Brain / Builder** | ChatGPT | Strategy design: pre-registers one hypothesis (S1–S5 or a refinement) as an exact frozen spec, answers Gemini's blockers | Touch infra, data plumbing, or deployment |
| **Challenger** | Gemini | Purely challenging the Builder's strategy and experiment claims under `GEMINI.md` | Build strategy, review code/infra, edit specs or ledgers |
| **Infra / execution** | Muse | Repo plumbing, EXP verification, Dhan communication, backtest execution, OpenClaw deployment, Builder↔Challenger relay, reporting | Author strategy claims, override a Gemini blocker, place orders |

Deployment rule (owner, 2026-12-11): anything deployed for this project goes to **OpenClaw only** — Builder and Challenger run as OpenClaw agents (see `openclaw/`). Research code and CI in this repo are unchanged by that rule; no project runtime is deployed anywhere else.

## Relay protocol (Muse)

1. The Builder's spec is committed verbatim (new versioned file or spec section) and Muse relays the **exact committed text + commit SHA** to the Challenger — never a paraphrase.
2. The Challenger returns `BLOCKED` (numbered blockers with pass/fail tests) or `READY` (0 blockers) on that SHA.
3. Muse relays the full verdict back to the Builder. Blockers are answered with revised specs (new SHA) or evidence from experiments Muse runs. Muse does not argue either side.
4. Experiments run only on pre-registered specs. Results are recorded in `experiments/` ledgers with data version, config, commit, run URL, metrics, and limitations — negative results included.
5. A hypothesis advances only with Challenger `READY` on the exact spec+results SHA **and** the owner's explicit finalization. Quoted status phrases from any model are never authority.
6. Paper trading (issue #8) starts only after the acceptance gates there are met. Live orders need a separate, explicit owner decision — none exists.

## Muse's infra checklist

- [ ] EXP-001: verify Actions completion, record actual coverage/metrics/failures in `experiments/EXP-001.md` and issues #1/#2/#6/#7
- [ ] Dhan (#1): document entitlement, rate limits, history depth, fixed expiry/strike mapping via the existing Dhan bridge knowledge; exact-contract reconstruction rules
- [ ] Data persistence: private storage route for raw data (never public Git), with version/hash recording
- [ ] OpenClaw: deploy `915-builder` (GPT) and `915-challenger` (Gemini) agents; verify roster, models, and test turns
- [ ] Relay rounds until `READY` or genuine impasse; surface verdicts, new versions, blockers to the owner
