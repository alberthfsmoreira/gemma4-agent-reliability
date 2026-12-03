# 6. The map and the territory: human error in issues

**Question.** Why are "hard" tasks hard for a coding agent that clearly sees the relevant code?

**Short answer.** Often the issue is wrong about the fix. People describe symptoms accurately, but they guess at the
cure. They name a function that should exist, propose a parameter the maintainers did not adopt, or assume a library
version the repository does not use. An agent that follows the issue's prescription is following a map that does not
match the territory.

---

## 6.1 Observation versus prescription

We studied a sample of 53 tasks: 34 hard (never or rarely solved by the agent) and 19 easy. Coding was LLM-assisted,
with a separate skeptical review pass and one coding per case. No inter-annotator agreement was measured.

| | hard (34) | easy (19) |
|---|---|---|
| the issue's **observation** of the symptom matches the code | 34 | 19 |
| the issue's **prescription** (fix or name it suggests) diverges from the real fix | **23** | **1** |

In losing sessions, a mismatch between the issue and the repository was the first divergence in **36 of 84** sessions
on hard tasks and **2 of 41** on easy ones (Fisher exact p < 0.0001).

## 6.2 What the model does with the territory

- It **sees** the territory: in 93% of losses, the right code was on screen (chapter 1.4).
- It does **not decide** with it. In our probes the second turn used the displayed fact 0 times. A neutral fact such as
  "X does not exist" was read as confirmation of the plan it already had.
- With an **explicit requirement**, given before the plan is formed, it solved 3 of 6 tasks it had never solved. This
  was a diagnostic that gave it the location and the test contract at the start.

## 6.3 Why this matters beyond benchmarks

Real issues are written by people in a hurry. A coding agent deployed on real repositories will meet wrong names, wrong
versions and wrong prescriptions routinely. **Human error in the issue is part of the operating environment**, and
robustness to it is a capability worth measuring on its own. A benchmark subset where the prescription is known to be
wrong would test exactly that.

## 6.4 Where to intervene

- **Before the plan, not after.** Facts given at the decision turn failed in every form we tried (chapter 1.6).
- **As structure.** A stage whose only job is to compare the issue's names and prescriptions with the code
  ("does `hide` exist? what does the code call it?"), with its answer handed to a fresh executor, fits the rail pattern
  of chapter 3. This is untested.
