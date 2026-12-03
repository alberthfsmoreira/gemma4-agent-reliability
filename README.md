# Small open models as coding agents: what moves them, what does not

*Two months of measurements on Gemma 4 (31B, 12B and E4B) solving real GitHub issues offline: reliability, sub-agents,
LoRA, distillation and evaluation noise.*

> Português: [README.pt-BR.md](README.pt-BR.md)

This repository is a research notebook turned into a reference. Between October and December 2026 we built and measured
about 40 agent packages for **Gemma 4**. Each one ran on SWE-bench-style tasks: a real repository issue, an offline
sandbox, and hidden tests that decide whether the patch counts. The agents ran under a hard compute budget of about five
minutes and a few dozen tool calls per task, a 32k-token context and 4×L4 GPUs.

Most of what we tried did not move the score. That is the useful part. The negative results are measured, the few
positive ones are explained, and both point to where the real lever for small open coding agents is.

---

## The findings in one page

| # | Finding | Evidence | Read |
|---|---|---|---|
| 1 | **Capability is not reliability.** The same agent solves 9 to 14 of 58 tasks across identical runs. Only 6 of 37 held-out tasks are always solved and 6 sometimes; 25 are never solved. | 9 identical submissions; 37-task bench × 5 runs | [docs/01](docs/01-capability-without-reliability.md) |
| 2 | **The failure is decided before the failing turn.** We rebuilt the exact context of 13 failure decisions token for token and re-sampled them: the model chose correctly 0 of 208 times at T 0.2 and 1 of 208 at T 1.0. | 480 replayed continuations | [docs/01](docs/01-capability-without-reliability.md) |
| 3 | **Seeing is not using.** 93% of losing sessions had already displayed the exact lines the official fix changes. | 223 pre-registered losing sessions | [docs/01](docs/01-capability-without-reliability.md) |
| 4 | **Text rules are ignored; structure is obeyed.** 71% of retries after a rejected tool call repeat the identical call despite a rule against it. A sub-agent whose *only* job is one item does it as its first action 97–99% of the time. | 621 retries; multi-agent rails on 31B and E4B | [docs/03](docs/03-sub-agents-and-rails.md) |
| 5 | **Issues written by humans are often wrong about the fix.** The issue's *observation* matched the code in every case, but its *prescription* diverged from the real fix in 23 of 34 hard tasks vs 1 of 19 easy ones. | issue-vs-repository study | [docs/06](docs/06-human-error-in-issues.md) |
| 6 | **LoRA on a few hundred trajectories teaches style, not skill.** Adapters moved the behaviour they targeted and broke something else: they edited too early, stopped thinking, or read too long. A distilled E4B matched its teacher's token distribution 31% better and solved fewer tasks. | 6 adapter families, gated tests | [docs/04](docs/04-lora-for-coding-agents.md) |
| 7 | **A 4B model gets stuck copying, not thinking.** Long reasoning loops: 2 of 213 failures. Repeated failing `edit_file` calls (wrong `old_string`): about a third of the failures. | 240 E4B sessions | [docs/05](docs/05-small-models.md) |
| 8 | **Measure the noise before you select.** Identical runs differ by ±0.028 on one split and ±0.019 on the other. A public score of 0.24 came from the same package that scored 0.12 on the held-out split. A proxy that correlated +0.91 with one split correlated −0.59 with the other. | 9 replicas, both splits | [docs/02](docs/02-measuring-agents-under-noise.md) |

<p align="center"><img src="figures/fig6_failure_replay.svg" width="860" alt="Replaying 13 failure decisions: 0/208 correct at T 0.2, 1/208 at T 1.0"></p>

---

## Map of the repository

```
docs/
  01-capability-without-reliability.md   reliability, first divergence, exact-context replay (the core study)
  02-measuring-agents-under-noise.md     replicas, public vs held-out splits, proxies that fail, how to select
  03-sub-agents-and-rails.md             Google ADK Sequential/Loop agents, "rails", guardians, what structure buys
  04-lora-for-coding-agents.md           adapters, data provenance, gates, distillation, every failure mode we hit
  05-small-models.md                     E4B: capability vs budget, loop anatomy, weight editing, what would help
  06-human-error-in-issues.md            the map (issue) vs the territory (code) and why hard tasks are hard
  07-playbook.md                         a checklist for the next agent benchmark, built from our mistakes
  08-open-questions.md                   what we would test next
examples/agents/                         three complete agent packages (single agent, 31B rail, E4B rail)
data/submissions.csv                     every scored package: public and held-out scores, output size
scripts/make_figures.py                  regenerates every figure from data/ and the counts in docs/
figures/                                 SVG figures used in the docs
```

## Setting, for reproducibility

- **Model:** `gemma-4-31b-it-qat-w4a16-ct` (also 12B and E4B variants), served by vLLM 0.19.1. One model per package:
  all sub-agents share it.
- **Harness:** `swegemma` 0.2.11 + Google ADK 1.36.1. Tools: `run_command`, `read_file` (150-line window),
  `edit_file` (exact `old_string`), `write_file`, `submit_patch`, `get_status`, plus code-graph tools.
- **Budget:** about 120 hidden tasks in 12 h, run sequentially, so about 5 minutes per task. Context is 32,768 tokens
  with automatic compaction. The sandbox is offline, with 2 vCPU and 4 GB RAM.
- **Judge:** the task's hidden tests run on the agent's `git diff`. In all our data, identical patches always got
  identical verdicts, so the judge does not oscillate.
- **Local benches:** "G37" has 37 tasks from repositories never used for training. Our local test environment installs
  the test-only packages (`inline_snapshot`, `dirty_equals`, `pytest-httpbin`) that the provided sandbox lacked. Without
  them, 27 fastapi tasks cannot pass even with the official fix.

## Credits and licence

- The single-agent baseline in `examples/agents/v3-single-agent` derives from the public **Budget-Fit Single Agent**
  package by Wilmer E. Henao, used with credit. Our changes are listed in that folder's README.
- Training data for every adapter came only from open-licence sources: the agent's own sessions, and NVIDIA
  Open-SWE-Traces (CC-BY-4.0) on Nebius SWE-rebench-V2 tasks (CC-BY-4.0). No output of a closed model was used as
  training data.
- Text, figures and data: **CC BY 4.0**. Code and agent configurations: **MIT**. See [LICENSE](LICENSE).

Author: Alberth Moreira.
