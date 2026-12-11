# OpenClaw config draft — 915 agents (NOT applied)

Target pattern: FEWG Production gateway (same shape as the verified jega-monitor registration). Deployment route if FEWG is chosen: PR to the FEWG Claw3D repo adding these entries + workspace seeds, merge on green CI, platform deploy, then live verification (agent roster, model list, test turns). Nothing here is applied by hand on the VM.

## Model policy addition

Current FEWG allowlist: `openai/gpt-6-astra`, `openai/gpt-6-luna`, `openai/gpt-5-mini`. Add one Gemini model for the Challenger (exact model id confirmed against `openclaw models list --provider google` once the API key is in place):

```json
"modelPolicy": { "allow": ["openai/gpt-6-astra", "openai/gpt-6-luna", "openai/gpt-5-mini", "google/<gemini-model>"] }
```

## Provider auth

- `GEMINI_API_KEY` from Google AI Studio, stored only in the gateway secret store / production environment secret. Never in Git, never in chat. The owner creates the key in AI Studio and enters it through the secret flow; Muse wires everything else.
- Do NOT use Gemini CLI OAuth into OpenClaw (unofficial, terms violation, account-restriction risk).

## Agent entries (draft)

```json
"915-builder": {
  "name": "915-builder",
  "workspace": "/home/node/.openclaw/workspace-915-builder",
  "agentDir": "/home/node/.openclaw/agents/915-builder/agent",
  "identity": { "name": "915 Builder", "theme": "915-jackpot Strategy Builder" },
  "model": { "primary": "openai/gpt-6-astra" }
},
"915-challenger": {
  "name": "915-challenger",
  "workspace": "/home/node/.openclaw/workspace-915-challenger",
  "agentDir": "/home/node/.openclaw/agents/915-challenger/agent",
  "identity": { "name": "915 Challenger", "theme": "915-jackpot Strategy Challenger" },
  "model": { "primary": "google/<gemini-model>" }
}
```

Tools: neither agent gets exec in the debate phase — rounds are text-only, orchestrated by Muse (commit spec → SHA → Challenger → verdict → Builder). The later monitor agent (daily evaluation) gets a narrow exec allowlist for the deterministic evaluator, following the jega-monitor approvals lesson (executable glob + anchored argPattern).

## Round orchestration (Muse)

1. Invoke Builder with the round brief → spec text.
2. Commit spec verbatim to `docs/SPEC.md` in sanjaiAI/915-jackpot → SHA.
3. Invoke Challenger with exact text + SHA (+ ledger when results exist) → verdict.
4. Relay verdict to Builder; loop until `READY` or a genuine impasse.
5. Surface to the owner: verdicts, new versions, blockers. Backtests only after owner finalization naming the SHA.
