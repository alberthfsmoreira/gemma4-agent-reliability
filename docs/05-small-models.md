# 5. Small models (Gemma 4 E4B): process is not the bottleneck

**Question.** Can a 4B-class model become a usable coding agent if the process is made easy enough for it?

**Short answer.** The E4B followed structure better than the 31B did. It still solved about a tenth of what the 31B
solves on the same tasks. Its typical failure is mechanical: it cannot reproduce a code fragment exactly enough for
`edit_file`, and it retries the same failing edit. Removing "repetition" from its weights would not fix that.

---

## 5.1 How far behind

| configuration | result |
|---|---|
| the 31B single agent, unchanged, on E4B | 0 of 16 local tasks that the 31B solves about 7.7 times on average (including 4 the 31B always solves); 0.03 on the public split |
| best E4B packages (three arms × 40 tasks × 2 runs) | 8 to 10 of 80 |
| E4B rail with a perfectly obeyed structure | 9 of 80 |
| thinking budget 0 (faster, more turns) | 9 of 30 on a mini-bench, which was exactly our pre-registered "stop" threshold |
| the same package on 12B | 3 of 58 |

## 5.2 Anatomy of the failures

We read 240 E4B sessions (3 arms × 80) and measured two kinds of loop.

![small model loops](../figures/fig8_small_model_loops.svg)

- **Reasoning loops are rare.** Only 2 of 213 failures contain a thought of 20,000 characters or more. The longest
  thought per session has quantiles 50/90/99 of 6.3k / 12.6k / 17.1k characters, and no session ran out of time while
  thinking.
- **Action loops are common.** 34–37% of failures contain one, with a strict criterion: three or more *consecutive
  failed* `edit_file` calls, or the same read or command three or more times in a row. Almost all of them are
  `edit_file` failing because `old_string` was not found: 15–19 sessions per arm. There are 8–11 same-read or
  same-command loops per arm. A loop also appears in 1–2 of the 8–10 *solved* sessions.

**Reading.** The small model does not get stuck *thinking*; it gets stuck *copying*. It has located the code, but its
reproduction of the exact original lines (indentation, quotes, a trailing comma) is not precise enough for an
exact-match edit tool.

## 5.3 Weight editing as a fix?

Recent work shows that removing a single "repetition" direction from a few MLP layers can cure reasoning loops in small
models, and raise math accuracy dramatically without any training. We checked whether that targets our failure. It does
not:

- the loop that weight editing removes (long repetitive thinking) occurs in 1% of our failures;
- our loop is a precision failure, so removing the urge to repeat would not make `old_string` match. At best the model
  would stop retrying and still not have the right edit.

If anything, the direction worth finding is the one that degrades **exact copying**. The mechanical signal to measure
it is already there: consecutive failed edits per session.

## 5.4 What would probably help a small agent

1. **Change the tool, not the model.** A line-range edit (`replace lines 120–134 with …`) or a fuzzy-match edit removes
   the exact-copy requirement. The harness here fixed the tool set, so we could not test it. In an open setting this is
   the first thing to try.
2. **Mechanical steps as tools.** When the harness allows it, give the small model ready-made actions for the parts it
   does badly: "show function X with line numbers", "apply this diff".
3. **Distillation that fits its budget.** Teach the decision and edit turns and leave out the long exploration
   ([chapter 4.4](04-lora-for-coding-agents.md)).
4. **Do not spend on process.** Our rails made the E4B obey completely and did not raise its score.
