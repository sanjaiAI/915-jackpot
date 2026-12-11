# OpenClaw deployment — 915-jackpot agents (DRAFT, not deployed)

Deployment rule (owner, 2026-12-11): project deployments go to **OpenClaw only**. Builder and Challenger run as OpenClaw agents; Muse orchestrates rounds and owns infra (repo, Dhan, experiment execution, relay).

| Agent | Model | Role | Tools |
|---|---|---|---|
| `915-builder` | GPT (`openai/gpt-6-astra`) | Strategy brain: pre-registers hypotheses, answers blockers | Text only in debate phase |
| `915-challenger` | Gemini (`google/*`, AI Studio API key) | Challenges Builder specs and experiment claims per `GEMINI.md` | Text only; writes reviews via Muse's commit |

Workspace seeds: `openclaw/agents/915-builder/`, `openclaw/agents/915-challenger/`. Gateway config draft: `openclaw/config-draft.md`. Round protocol: `docs/roles-and-relay.md`.

A monitor agent (scheduled experiment/data verification) is a later addition, only after a hypothesis is frozen and paper-trading gates (issue #8) are in view.

Open decisions before deployment:

1. Gateway: FEWG Production (recommended — proven jega-monitor pattern, Dhan bridge on the same VM, sturdy box; choosing it declares 915-jackpot part of FEWG like jega-strategy) vs personal sanjai-vm-1 OpenClaw (fragile 1 GiB box, ChatGPT Plus re-login due 2026-12-14).
2. Gemini API key: owner creates it in Google AI Studio and enters it via the gateway secret flow (never chat/Git).
3. Repo visibility: currently public; strategy specs and ledgers will land here.
