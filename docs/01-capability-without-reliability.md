# 1. Capability without reliability

**Question.** A coding agent built on Gemma 4 31B solves a task in one run and fails it in the next. Where does that
"sometimes" come from, and can anything at the moment of failure change it?

**Short answer.** The losing decision is almost never a coin flip at the moment it is made. If you rebuild the exact
context of a failure turn and sample again, the model repeats the failure or makes another wrong move. The outcome was
shaped earlier in the trajectory, by small things: which traceback line it copied into its first thought, which file
`grep | head` listed first, or a read window that stopped 19 lines short of the faulty function.

---

## 1.1 The shape of reliability

![always / sometimes / never](../figures/fig4_always_sometimes_never.svg)

- **Identical submissions.** Nine submissions of one unchanged agent package scored between 0.15 and 0.24 on the public
  split. That is 9 to 14 of 58 tasks, with a standard deviation of about 1.6 tasks. On the held-out split the same
  package scored between 0.12 and 0.17 (see [chapter 2](02-measuring-agents-under-noise.md)).
- **Local bench G37** (37 tasks from repositories never used for training, 5 runs per task): 6 tasks are always
  solved, 6 sometimes and 25 never.
- **"Never" is not zero.** Across all our recorded data, a task that failed five times succeeds 4.2% of the time on
  the next run.

A mean pass rate hides all of this. Reliability metrics such as **pass^k** (the probability of succeeding in *all* of k
trials, from τ-bench) make it visible. A developer experiences pass^k, not pass@1.

## 1.2 Data

We pooled 854 valid sessions of the same agent family on 222 distinct tasks. These were 40 of the provided tasks plus
182 tasks we imported, with their own test environments, from open-licence repositories. We excluded 27 sessions lost
to infrastructure and 30 duplicates. A "sometimes" task has at least one winning and one losing session of the same
agent.

## 1.3 Where a losing session first diverges

For each of the 121 losing sessions in the 36 "sometimes" tasks, we compared it turn by turn with winning sessions of
the same task and labelled the first point where the paths separate.

![first divergence](../figures/fig5_first_divergence.svg)

| type | losses | what happened |
|---|---|---|
| paralysis | 54 | read and searched, never edited in time (37 by call budget, 17 by clock) |
| wrong fix | 31 | same location as the winners, different and incorrect change |
| scope | 12 | changed fewer or more places than needed |
| wrong place | 11 | edited another file, often after reading the right one |
| verification | 4 | did not run the existing test, or undid a correct change |
| not a decision | 9 | generation never returned (5), edit rejected by the tool format (4) |

**112 of 121 are decisions taken by the model**, not infrastructure.

## 1.4 Seeing is not using

We fixed a set of losing sessions in advance: 223 sessions in 52 tasks whose official fix touches pre-existing code. A
session "saw" the fix region if any tool output displayed the lines the official patch modifies.

- **208 of 223 (93%)** saw them, and 187 (84%) did so within their first eight calls.
- **All 125 winning sessions** in the same tasks saw them.

In most failures the right code was on screen. The model then wrote a wrong change, did not change it in time, or
changed another place.

## 1.5 Replaying the failure decision

If losing were a coin flip at the decision, re-sampling that turn should sometimes produce the winning choice. We tested
that directly.

**Method.**

1. **Points.** We took every content decision (wrong place, wrong fix, verification) whose context could be rebuilt
   exactly: before the first compaction, or from a logged request. That gave 19 candidates. Manual reading *before any
   sampling* dropped 4 of them. Two verification points from a task with no winning session were kept only as
   measurements. That leaves **13 points in 10 tasks**.
2. **Context.** We rendered each context with the chat template, system prompt and tool schemas of the logged request,
   and checked that the prompt token count matched the logged one exactly. The difference was 0 for all 15 points, and
   0 again for every one of the 480 served requests. No hint was added.
3. **Sampling.** We drew 16 one-turn continuations per point at T 0.2 (the deployment setting) and 16 at T 1.0, with
   top-p 0.95.
4. **Judge.** Before sampling, we wrote for each point a rule that encodes what separates winners from losers. One
   example: decoding a byte stream per line instead of decoding a chunk with `errors='replace'`. Each rule was
   calibrated on the recorded sessions: every recorded winning call passes, the losing call fails, and the official fix
   passes.
5. **Blind reading.** We read all judge-positive samples blind, mixed with 30 random controls. Two of the three
   positives were malformed calls the harness would have refused.

![replay](../figures/fig6_failure_replay.svg)

**Result: 0 of 208 correct at T 0.2 and 1 of 208 at T 1.0.** At 6 of the 13 points the model repeated the exact losing
call in most samples. Of the 255 in-rule samples that did not repeat it:

- 129 deferred the decision (one more read or command);
- 122 wrote a different wrong edit;
- 3 made no tool call;
- 1 was correct.

**Interpretation.** In these contexts, re-sampling does not recover the failure, even at high temperature. This is
consistent with the trajectory, not the turn, deciding the outcome. Hand-read winner/loser pairs show how small the
earlier differences are. They illustrate the mechanism; they do not prove causality.

**Practical consequence.** There are almost no natural positive examples at the failure turn. Training a "decision-turn"
adapter on the model's own corrected decisions has nothing to learn from (see [chapter 4](04-lora-for-coding-agents.md)).

## 1.6 Interventions aimed at the decision turn

| intervention | what we measured | effect |
|---|---|---|
| prompt rules about pacing, judgement and repetition | 440 of 621 retries after a rejected call were the identical call | none |
| a generic warning at the decision turn ("issue authors may use wrong names") | 8 samples per point, 3 channels | none |
| a neutral repository fact at the decision turn | the model read "X does not exist" as confirmation of its plan | none |
| a **concrete** instruction taken from the official fix | tool output 0/8; system prompt 1/8; user message 4/8, all rejected by blind reading because the model switched names without a reason or claimed the issue said so | none |
| more time (10 min instead of 8) | one submission, 0.15 | within noise |
| smaller model (12B) | 3 of 58 | worse |
| small LoRA adapters | see [chapter 4](04-lora-for-coding-agents.md) | moved the target behaviour, broke another |

## 1.7 What acts on the whole trajectory

- **A second, independent attempt.** We paired two recorded sessions per task as an offline upper bound. A perfect
  selector adds **+2.0 tasks per 37**. A selector that does not use the answer recovers **+0.8 per 37**: prefer a patch
  that edits source, was submitted, and was tested after the last edit. Under the 31B time budget two full attempts do
  not fit, so this is a ceiling, not a recipe.
- **Volume of training data.** Other practitioners report gains from supervised fine-tuning on thousands of verified
  trajectories, for example a local score going from about 12 to 17 of 129 tasks with 2,377 trajectories. Our own
  partial attempt is in [chapter 4](04-lora-for-coding-agents.md).

## 1.8 Implications

1. **Report reliability.** A single score of 0.18 hides that the same package also scores 0.16 or 0.24. Report
   always / sometimes / never per task, or pass^k.
2. **The decision turn is too late.** Everything we aimed at the turn of failure failed. What has effect acts on the
   whole trajectory: independent attempts with selection, or training on many complete trajectories.
3. **Turn facts into consequences, not text.** The model does not act on facts placed in its context. Structure, such
   as a sub-agent that receives one item, works better (chapter 3). Even automatic checks are weak verdicts, though:
   running the existing tests of the edited module flags 19% of losing patches, 7% of winning ones, and 20% of official
   fixes.

## Limitations

- **Small samples.** The local bench has 37 tasks, and one submission has a spread of about 1.6 to 1.9 tasks.
- **Replay coverage.** The replay covers 13 points in 10 tasks: those whose context could be rebuilt before
  compaction.
- **Judging.** Judges were written by us, and the blind reading was done by one person.
- **Scope.** All numbers concern one model family and one harness.

## References

1. Jimenez et al. *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?* ICLR 2024.
2. Yao et al. *τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains.* 2024 (pass^k).
3. Xia et al. *Agentless: Demystifying LLM-based Software Engineering Agents.* 2024.
4. Pan et al. *Training Software Engineering Agents and Verifiers with SWE-Gym.* 2024.
5. Yang et al. *SWE-smith: Scaling Data for Software Engineering Agents.* 2025.
