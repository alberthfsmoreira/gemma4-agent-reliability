# 3. Sub-agents and rails: what structure buys

**Question.** A single agent ignores rules written in its prompt. Can we get the behaviour we want by giving the work a
fixed shape: several sub-agents in a fixed order, each with a narrow job and only the tools it needs?

**Short answer.** Yes for **obedience**, not automatically for **solving**. A sub-agent that receives exactly one item,
in a fresh context, does that item as its first action 97–99% of the time, on the 31B and on the 4B. That is the
highest compliance we measured with anything. But structure costs budget, every long stage must be bounded by structure
rather than by an instruction, and on a small model a perfectly obeyed process still lacks the capability to write the
fix.

---

## 3.1 Text rules versus structure

![rules vs structure](../figures/fig7_rules_vs_structure.svg)

- **Rules about form are followed** (output format, which tool to call first).
- **Rules about judgement or pacing are not.** After a rejected tool call, 440 of 621 retries (71%) were the identical
  call, despite an explicit rule. "Edit by call N", "check the clock" and "think more" produced no measurable change.
- **A sub-agent with one item and a fresh context obeys.** In our rails, the executor did the assigned item as its
  first action in 97–99% of turns, on 31B and E4B.

The mechanism, as far as we can tell, is that compliance is cheap when the *only* thing in the context is the
instruction. It is expensive when the instruction competes with a long history that already contains a plan.

## 3.2 The building blocks (Google ADK agent config)

```yaml
# agent.yaml: a rail = fixed order of stages
name: rail6
agent_class: SequentialAgent
sub_agents:
  - config_path: sub_agents/planner.yaml      # no tools; writes state["keys"]
  - config_path: sub_agents/loop.yaml         # guardian -> executor -> verifier, up to N rounds
  - config_path: sub_agents/finalizer.yaml    # submits a non-empty diff if nobody did
```

```yaml
# sub_agents/loop.yaml
name: loop
agent_class: LoopAgent
max_iterations: 6
sub_agents:
  - config_path: sub_agents/guardian.yaml
  - config_path: sub_agents/executor.yaml
  - config_path: sub_agents/verifier.yaml
```

```yaml
# sub_agents/executor.yaml
name: executor
model: gemma-4-e4b-it-qat-w4a16-ct
include_contents: none        # fresh context every turn: no inherited, stuck history
instruction: !include ../prompts/executor.md   # the prompt reads {item?} from shared state
output_key: report            # the reply becomes state["report"] for the next stage
tools: [run_command, read_file, edit_file, write_file, get_status]
```

| ADK feature | what it does | how we used it |
|---|---|---|
| `SequentialAgent` | runs sub-agents in a fixed order | the rail itself |
| `LoopAgent` + `max_iterations` | repeats a group until it escalates or hits the cap | guardian → executor → verifier cycles |
| `include_contents: none` | the sub-agent sees only its instruction, not the conversation | fresh executor and verifier contexts |
| `output_key` | stores the reply in shared state | hand-off between stages |
| `{key?}` in the instruction | injects a state value (empty if missing) | the guardian reads `{report?}` and `{verdict?}` |
| per-agent `tools` | narrows what each stage can do | the reader cannot edit, the verifier cannot edit, the guardian has no tools |

Complete packages are in [`../examples/agents`](../examples/agents).

## 3.3 Rails we built, and what each taught us

```mermaid
flowchart LR
  P[planner<br/>no tools<br/>writes 3 search keys] --> G
  subgraph L[loop, max 6]
    G[guardian<br/>no tools<br/>hands ONE item] --> E[executor<br/>fresh context<br/>does the item first]
    E --> V[verifier<br/>diff + one test<br/>SUBMIT or REJECT with the exact error]
    V --> G
  end
  L --> F[finalizer<br/>submits a non-empty diff]
```

| rail | design | result | lesson |
|---|---|---|---|
| duo | agent A decides, agent B claims | 0.13 | splitting one long session in two halves the budget of each |
| rail 1 ("phone number" contract) | reader writes a numbered list of small items, guardian hands one at a time, new executor per item | 12 / 40 (fast guardian) and 9 / 40 (normal), vs 16 / 40 single agent | the executor obeyed 97–99%, but the **reader** used 65–73% of the time and ignored its 8-call limit |
| rail 2 | the proven single agent works first, unchanged; then a verifier checks and an executor tries the missing change or "another way" | 16 / 40 vs 17 / 40, no task damaged | "another way" works when it runs (NEXT: 9 tries → 3 solved; OTHER WAY: 2 → 1), but the first agent usually spends the whole call budget before the verifier gets a turn |
| rail 6 (E4B) | only the executor has tools; its first action is the search | 9 / 80 vs 8–10 / 80 for the best public E4B packages | the small model followed the whole structure: reader within 5 calls, verifier every time. It still could not write the fix |
| reviewer (E4B) | solver, then a reviewer in a clean context | the reviewer obeyed 29 / 29 | the second attempt never found the fix: capability, not process |

**Design rules we extracted.**

1. **Bound every long stage by structure** (`max_iterations`, a separate sub-agent with few calls, an eval budget), never
   by a sentence like "use at most 8 calls".
2. **Give the executor one small item in a fresh context.** Big items, or an inherited stuck context, bring back the
   single-agent behaviour. This is why our October multi-agent designs failed.
3. **Put the strong solver first** and add structure only *after* it. Rail 2 never damaged a task that the single agent
   solved.
4. **The verifier should check requirements, not only tests.** Running the module's tests flags only 19% of losing
   patches. The verifier must compare the diff against every explicit name, signature, default and error message in
   the issue.
5. **Structure costs budget.** Every hand-off is a full model call with its own prompt. On the 31B, a rail that also
   leaves room for a second attempt does not fit in about 5 minutes per task.

## 3.4 Things that did not work at all

- **Callbacks** (`before_model_callback` and similar) were ignored by the evaluator's runner.
- **Skill scripts as a central piece.** Reports of 0.00 on the evaluator, and our own local runs did not execute them.
- **Two different models in one package.** Not allowed by the harness. A "small fast guardian" therefore means the
  same model with a near-zero thinking budget, not a smaller model.
- **A router that classifies the task and picks a prompt.** It tied with the single agent. Routing between real rails
  is untested.

## 3.5 The idea we would test next

**"Try another way" after the first failure.** The replay study (chapter 1) shows that repeating the same path repeats
the error, while independent attempts diverge (+2.0/37 upper bound). One rail design follows from that:

1. the reader writes 2–3 distinct approaches;
2. when the verifier rejects one, the guardian forbids it and hands over the next.

The limit is budget: half of the 31B sessions hit the clock, so a second approach only fits if the first one fails
early. A hidden reserve of calls would help: the eval config allows more calls than the prompt announces.
