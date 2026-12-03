# Example agent packages

Three complete Google ADK agent packages, as they were run. Each folder contains:

- `agent.yaml`: the root agent;
- `eval_config.yaml`: per-task budget;
- `configs/`: sampling;
- `prompts/`: instructions;
- `sub_agents/`: for rails.

Some file names are in Portuguese, the authors' language. The configs reference them by these names, so they were kept.

| folder | model | shape | notes |
|---|---|---|---|
| [`v3-single-agent`](v3-single-agent) | 31B | one agent, all tools, 28 calls, 8 min, thinking 4,096, T 0.2 | the reference agent of every study here |
| [`rail2-31b`](rail2-31b) | 31B | `SequentialAgent`: solver (= v3) → `LoopAgent`(verifier → executor), max 3 | "strong solver first, structure after"; never damaged a solved task |
| [`rail6-e4b`](rail6-e4b) | E4B | `SequentialAgent`: planner (no tools) → `LoopAgent`(guardian → executor → verifier), max 6 → finalizer | only the executor has editing tools; fresh context per stage |

Glossary of the Portuguese names:

| Portuguese | meaning |
|---|---|
| solucionador | solver |
| verificador | verifier |
| executor | executor |
| laco | loop |
| planejador | planner |
| guardiao | guardian |
| finalizador | finalizer |

## v3: what changed from the public baseline

`v3-single-agent` is the public **Budget-Fit Single Agent** by Wilmer E. Henao, with these changes:

- `eval_config.yaml`: `timeout_seconds` reduced from 240 to 120.
- `prompts/system.md`: five lines added, all aimed at failures we observed in logs:
  - keep each `edit_file` small, with an `old_string` of a few lines copied exactly; write real line breaks, never
    `\n` escapes;
  - if `edit_file` reports a missing parameter, do not repeat the call: split it into edits of 1–3 lines;
  - prefer the repository's existing test file for the changed module over a script of your own;
  - run every script as `timeout 20 python3 ... < /dev/null`, so that a hang cannot freeze the session;
  - `submit_patch` and `get_status` do not count toward the call budget.

These changes target **form**, the kind of rule a model does follow (chapter 3.1). Rules about judgement were tried
and dropped.
