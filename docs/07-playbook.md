# 7. Playbook for the next agent benchmark

A checklist distilled from what cost us the most time. Each item points to the chapter with the evidence.

## Before building anything

- [ ] **Read the harness, not only the rules.** Context window and compaction threshold, tool windows (`read_file`
      returns 150 lines), exact-match editing, which `eval_config` fields are honoured, whether callbacks or skill
      scripts run in the official runner.
- [ ] **Make your local judge pass the gold patches.** If the official fix fails locally, fix the environment first
      (missing test-only packages cost us 27–38 tasks). [ch. 2.4]
- [ ] **Calibrate the local GPU against the official one** on the same package, requiring per-task agreement. [ch. 2.4]
- [ ] **Start from the strongest public baseline**, credited, and measure it yourself before changing it.

## Measuring

- [ ] **Run the same package 3–5 times** before believing any difference. Write σ next to every number. [ch. 2]
- [ ] **Pre-register** the decision rule for each experiment (threshold, n, what happens if it fails).
- [ ] **Label failures by first divergence** (paralysis, wrong place, wrong fix, scope, verification, infrastructure).
      It tells you what to fix. [ch. 1.3]
- [ ] **Measure coverage:** did the losing session display the lines the fix changes? If yes, the problem is the
      decision, not the search. [ch. 1.4]
- [ ] **Try a cheap CPU check before any GPU run:** re-read logs, replay a turn, count a pattern.

## Changing the agent

- [ ] **Do not write rules about judgement into the prompt** and expect them to be followed. Check compliance in logs.
      [ch. 3.1]
- [ ] **Use structure for obedience:** one item, fresh context (`include_contents: none`), a narrow tool list,
      `LoopAgent` caps. [ch. 3]
- [ ] **Keep the strong solver first** and add stages after it. [ch. 3.3]
- [ ] **Every long stage gets a structural limit.** [ch. 3.3]
- [ ] **For small models, attack the mechanical failure** (exact copying for edits) before the process. [ch. 5]

## Training

- [ ] **Gate 0:** zero adapter = base model; training/serving parity; measured slowdown. [ch. 4.1]
- [ ] **Clean provenance:** licence, no oracle files, re-enacted in your harness, tool-list filter. [ch. 4.2]
- [ ] **The target behaviour has natural positives.** [ch. 4.5]
- [ ] **Watch the neighbouring behaviours:** first-edit call, submit call, thinking length, overruns. [ch. 4.3]
- [ ] **Validate distillation on the task metric**, not on KL. [ch. 4.4]

## Selecting what to ship

- [ ] **Select on the mean of several runs on held-out tasks.** Never on the best single score. [ch. 2.5]
- [ ] **Validate any proxy on a split it was not fitted to.** [ch. 2.3]
- [ ] **Keep one slot for the package with the best held-out evidence**, even if a replica has a luckier public score.

## Operations

- [ ] **Watchers die with the session.** Put submission schedules where they survive a restart.
- [ ] **One submission per day means a pending submission blocks the next.** Plan the queue backwards from the
      deadline.
