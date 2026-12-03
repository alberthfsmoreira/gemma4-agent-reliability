# 8. Open questions

What we would test next, roughly in order of expected value per GPU-hour.

1. **"Another way" rails with a hidden budget reserve.** The verifier rejects, the guardian forbids the approach that
   was used, and a fresh executor gets a different one. Independent attempts are the only intervention with a measured
   upper bound (+2.0/37). Can part of it be captured inside one session's budget? [ch. 3.5]
2. **An edit tool that does not require exact copying** for small models: line ranges or fuzzy anchors. Prediction:
   most of the E4B action loops disappear. Open question: does the solve rate move? [ch. 5.4]
3. **Large-volume SFT on re-enacted, oracle-free trajectories** (thousands), with the slowdown paid for in the
   baseline. Is the reported +5/129 reproducible under a clean protocol? [ch. 4.6]
4. **LoRA on one sub-agent only**, for example the executor of a rail. Does it keep most of the gain and pay a fraction
   of the slowdown? [ch. 3, 4]
5. **A "territory check" stage** that compares the issue's names and prescriptions with the code before the plan is
   formed. [ch. 6.4]
6. **Weight editing aimed at exact copying** in small models, measured by consecutive failed edits per session, not at
   reasoning loops. [ch. 5.3]
7. **A benchmark subset with known-wrong prescriptions**, to measure robustness to human error directly. [ch. 6.3]
8. **Earlier divergence points.** The replay says the turn of failure is too late. How early is early enough? Replay
   the first thought, the first search and the first read window, and measure where the outcome becomes fixed.
