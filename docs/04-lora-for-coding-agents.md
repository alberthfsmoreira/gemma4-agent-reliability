# 4. LoRA for coding agents: what we learned the hard way

**Question.** Can a small adapter, trained on a few hundred to a few thousand agent trajectories, make Gemma 4 a more
reliable coding agent?

**Short answer.** Not at the scale we could afford. Every adapter changed *something*, and usually the targeted
behaviour moved. But the change came with a side effect that cancelled it: the model edited too early, stopped
thinking, read too long, or ran 10–30% slower inside a fixed clock. Before an adapter can help, the infrastructure has
to be proven, the data has to be clean, and the target has to be a behaviour that exists.

---

## 4.1 First, prove the plumbing ("gate 0")

Before training anything we checked that an adapter is loaded, applied and served as expected. A broken pipeline looks
exactly like a useless adapter.

| check | how | what we found |
|---|---|---|
| it loads through the official route | serve a zero-initialised adapter (`lora_zero`) | identical to the base model, with deviation 0.0 and the same greedy output |
| every targeted module matters | perturb each family (q, o, gate, up, down) separately | all five change the output |
| the scale is visible | small random perturbations | σ ≤ 0.004 is lost in bf16 rounding; use σ ≥ 0.01 for the test |
| speed | decode with and without the adapter | **−10% to −12% tokens/s** on 4×L4 (−15% on one large GPU); KV cache from 36.7k to 27.7k tokens |
| parity between training and serving | compare log-probs of the same tokens in the trainer (HF) and in vLLM | required before trusting any bench; one of our adapters degenerated in serving (turns hitting the 8,192-token cap) |

**Pitfalls.**

- Asking vLLM for `prompt_logprobs` on a ~4.6k-token prompt with a 262k vocabulary took down the server. Every request
  after that failed, including the baseline. Measure log-probs offline instead.
- The serving stack caps the LoRA rank, at 16 in our case. Train at the rank you can serve.

## 4.2 Data: provenance decides what the model learns

1. **Licence.** Use only outputs of open-weight models whose licence permits training derivatives, or the model's own
   outputs. API terms of closed models generally forbid using their outputs to train other models. We used the agent's
   own sessions and NVIDIA Open-SWE-Traces (CC-BY-4.0, generated with an open model) on SWE-rebench-V2 tasks.
2. **Oracle leakage.** In the public trajectory set, the teacher could see the **hidden tests** in its repository, as
   well as an "interfaces" section that our agent never receives. About 80% of trajectories read or ran test-patch
   files. We discarded them, and also discarded any trajectory that used an interface before seeing it. From 7,240
   candidates, 606 survived the first sieve.
3. **Re-enact, do not copy.** We re-executed each surviving trajectory inside *our* harness, so that the model learns
   from the observations it will actually see. For example, `read_file` returns a 150-line window, not the whole file.
   2,756 re-enactments failed because the teacher edited text it had never displayed in our window. Relaxing that rule
   would teach the model to edit unseen code. Final set: **3,411 trajectories, 1,445 instances, 331 repositories,
   46.9M tokens, of which 3.25M are target tokens.**
4. **Contamination by old tools.** A distillation set built from our own archive still contained 5 sessions from old
   agents that had a `run_skill_script` tool. The adapter learned to call a tool that does not exist in the package.
   Filter the training traces by the exact tool list of the target package.
5. **Loss weighting.** When loss is averaged per sample, a short "edit now" target in a paralysis sample weighs as much
   as a whole repair. In one of our sets, 69–80% of the gradient said "edit now", and the repair itself was about 14%.
   Decide explicitly between per-token and per-sample weighting.

## 4.3 What each adapter did

| adapter | data | what happened |
|---|---|---|
| **"pace"** (edit earlier) | turns where the model should have edited | first edit at call 6 instead of 12, then it **submitted too early**: 3 fewer tasks solved |
| **"no-thought"** | own sessions with the thinking stripped | 532 of 549 turns had empty thinking: it **taught the model not to think** |
| **own wins, small** | 37 winning sessions, 23 repositories | 18 / 40 vs 19 / 40 base: no effect |
| **own wins, larger** | 108 winning sessions, 49 tasks, 2 main repositories | 15 / 40 vs 19 / 40: worse (narrow distribution) |
| **open trajectories, checkpoint 600** | 600 of the 3,411 re-enacted trajectories, loss only on tool calls | 0.12 / 0.12 on the two splits, with a shorter clock forced by the slowdown |
| **open trajectories, full (1,800)** | 1,800 trajectories | 0.06 / 0.12: degenerate turns, decoding 27% slower |
| **distillation into E4B** | 170 sessions of the 31B, top-20 logits, KL loss | KL to the teacher on held-out sessions **−31%**, cross-entropy −17%, and the bench got **worse** (5 / 30 vs 8 / 30) |

## 4.4 The distillation lesson

The distilled 4B model learned the 31B's **style**: read a lot before editing. 58% of the target turns were reads and
tests. A 4B model with the same clock cannot afford that style.

- **Calls:** median 23.5 vs 8.5 for the control.
- **First edit:** at call 8 instead of 4.5.
- **Budget overruns:** 16 of 30 sessions vs 0 of 30.

A better validation loss measured "speaks like the teacher", not "solves the task".

**Practical rules for distillation into a smaller agent:**

- weight the decision and edit turns, not the exploration;
- make the teacher's behaviour fit the student's budget, or give the student the budget;
- validate on the task metric, not only on KL or cross-entropy.

Recipe notes that worked mechanically:

- **Logit mixing.** Mixing in a large one-hot cross-entropy term (0.5) washed out the signal of the non-argmax teacher
  tokens. A weight of 0.1 kept it.
- **Temperature.** A distillation temperature ≥ 1.5 over the full vocabulary leaks 30–92% of the probability mass to
  junk tokens. Apply temperature only inside the top-k.

## 4.5 Why decision-turn training has little to learn from

The replay in [chapter 1](01-capability-without-reliability.md) found 0–1 correct decisions in 208 samples at the
failure turn. Self-training at that turn has almost no positive examples. Generating positives by *instructing* the
model at that turn also failed: generic, neutral and concrete instructions all failed blind reading. The model complied
without a reason of its own, so the "positive" examples would teach it to switch names arbitrarily.

## 4.6 When LoRA probably does help

The evidence we trust points in one direction: **many verified, complete trajectories** in the exact harness format,
with clean provenance and a training cost in the hundreds of GPU-dollars. Other practitioners reported going from about
12 to 17 of 129 tasks with 2,377 trajectories. And the slowdown has to be paid for: one team reported +29% time per
step. A LoRA only on the sub-agent that needs it (for example the executor of a rail) is an untested way to pay less.

## 4.7 Checklist before training a LoRA for an agent

- [ ] The zero adapter is identical to the base model in the real serving stack.
- [ ] Log-prob parity between trainer and server on the same tokens.
- [ ] The slowdown is measured, and the clock and thinking budget are adjusted *in the baseline too*, for a fair
      comparison.
- [ ] Every training trajectory is re-executed in the target harness: same tools, same windows, no oracle files.
- [ ] Tool list filter: no tool the package does not have.
- [ ] The licence of each data source is recorded.
- [ ] The target behaviour exists naturally (positives > 0) and does not break a neighbour behaviour. Check the
      first-edit call, the submit call, thinking length and overruns.
- [ ] The decision rule for "goes to submission" is written before the bench runs.
