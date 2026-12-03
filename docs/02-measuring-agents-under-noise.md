# 2. Measuring agents under noise

**Question.** One run of an agent is one draw from a distribution. How wide is that distribution, and can a cheap
signal tell a lucky draw from a good package?

**Short answer.** The distribution is wide. A one-task difference is noise, and so is a two-task one. A proxy that fits
one split can run backwards on another. Select on many runs and on held-out data, never on the best single score.

---

## 2.1 The same package, nine times

We resubmitted one agent package, unchanged, ten times. One run failed on the platform and one run produced almost no
output; the rest were healthy. Every run was scored on two disjoint task splits: a "public" one (58 tasks) and a
held-out one.

![identical replicas](../figures/fig1_identical_replicas.svg)

| | public split | held-out split |
|---|---|---|
| healthy runs | 8 | 8 |
| mean | 0.178 | 0.144 |
| standard deviation | 0.028 (≈ 1.6 tasks) | 0.019 |
| range | 0.15 – 0.24 | 0.12 – 0.17 |

The **best public run (0.24) was the worst held-out run (0.12)**. Nothing in the package differed. The 0.24 was the
upper tail of the public distribution.

## 2.2 Across packages, the two splits agree only loosely

![public vs private](../figures/fig2_public_vs_private.svg)

Across all 26 healthy 31B submissions, the Pearson correlation between splits is **0.59**. Most of that comes from the
large differences between families: early prompts near 0.10, the v3 family near 0.15–0.20, LoRA and smaller models
lower. **Within** a family, where the real decisions are made, the splits barely agree. The one variant that looked
clearly better on both splits (`v3en`: the problem statement repeated verbatim at the end of the system prompt, 0.20 /
0.20) was a single run.

## 2.3 A proxy that fails

Each run also reports its total output size. Among healthy replicas this proxy correlated **+0.91 with the public
score** and **−0.59 with the held-out score** (n = 8).

![output size](../figures/fig3_output_size_proxy.svg)

The only thing the proxy reliably did was separate a broken run (31 kB, score 0.00–0.01) from healthy ones (93–126 kB).
Within healthy runs it tracked whatever made the public split lucky. With n = 8, a high correlation on one split is easy
to get by chance. A proxy needs to be validated on data it was not fitted to.

## 2.4 How noisy is a local bench?

- **Determinism.** The judge is deterministic: the same patch gets the same verdict. All noise comes from generation.
- **Run-to-run variance.** On a 37-task bench, one run differs from the next by 1–3 tasks. On a 40-task bench run twice
  (80 sessions), arms that differ by 2–3 of 80 are not distinguishable.
- **Calibrate the local harness.** Before trusting a local GPU (Colab, RTX PRO 6000) as a stand-in for the evaluator
  (4×L4), we replayed the same package on both and required per-task agreement. We got 37 of 40 identical verdicts.
- **Test dependencies.** The provided sandbox lacked test-only packages. Without them, 38 of 129 provided tasks failed
  even with the official fix. A bench that cannot pass its own gold patches measures the environment, not the agent.
- **An evaluator bug worth knowing.** The reset of test files before judging used a single `git checkout` with several
  pathspecs. If any pathspec did not exist, the whole command aborted and nothing was reset. Check that your judge
  actually restores what it claims to restore.

## 2.5 Rules we would follow next time

1. **Estimate the noise first.** Run the same package at least 3–5 times before comparing anything. Write the standard
   deviation next to every score.
2. **Pre-register the decision rule** before the result arrives: "arm B goes to submission if it beats A by ≥ k tasks
   over n sessions".
3. **Select on the mean of several runs, on held-out tasks.** Never select on the maximum of single runs. The maximum
   of k noisy draws is biased upward by about σ·√(2 ln k).
4. **Validate any proxy** (output size, runtime, number of edits) on a split it was not fitted on, and report its
   correlation on both.
5. **Keep a broken-run detector separate from a quality signal.** They are different problems.

Data: [`../data/submissions.csv`](../data/submissions.csv). Figures: `python scripts/make_figures.py`.
