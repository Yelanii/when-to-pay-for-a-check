# Pre-registration: does a checker repeat a false alarm when the correct answer changes?

Written and committed to the repository before the analysis below is computed. The checker verdicts it uses were collected earlier (Study M, Study M2 and the live-tool test) for other purposes; this analysis of them has not been run.

## Why

Every persistence measurement in the paper shows the checker exactly the same input on a re-check, so the measured persistence is persistence on an identical input. Reviewers asked whether a checker also repeats a false alarm when the correct answer it sees is different, as happens when a retry produces a new solution. This test answers that with verdicts already collected.

## Data

- **Problems 1–200** (Study M, `results/assumptions_confirm_20261118-131727/rows.json`, part 1): worked solutions from Qwen2.5 1.5B and Qwen2.5 3B, each judged by Llama 3.1 8B.
- **Problems 201–500** (live-tool test, `data/processed/d1_table.json`): worked solutions from Qwen2.5 3B, Qwen2.5 1.5B and Phi-4 Mini, each judged by Llama 3.1 8B.
- Checker: Llama 3.1 8B, temperature 0, prompt `JUDGE_SOLUTION` in `ereplan/tools_live.py`. A flag means the checker said the final answer is not correct.
- A solution counts if its final number is correct, it is not loud (it has a usable final number) and it has a verdict. Different solvers write different solutions, so two correct solutions to one problem show the checker the same problem with a different correct answer text.

## Measures

Over ordered pairs (x, y) of different counted solutions to the same problem:
- **Re-flag rate after a false alarm:** P(y flagged | x flagged).
- **Flag rate after no false alarm:** P(y flagged | x not flagged).
- The false-alarm rate on counted solutions; the number of false alarms that have at least one other counted solution; and, among problems with at least two counted solutions and at least one false alarm, the share in which every counted solution was flagged.
- Results are given for both data sets pooled, and for each separately (descriptive).

## Hypothesis

- **H-C1:** the re-flag rate after a false alarm exceeds the flag rate after no false alarm.
- It is **confirmed** only if both hold: a one-sided Fisher exact test on the pair counts gives p < 0.05, **and** a problem-level bootstrap (10,000 resamples of problems, seed 0) gives a 95% interval for the difference of the two rates that lies above zero. The bootstrap is required because pairs from one problem are not independent.
- H-C1 is tested only if there are at least 20 false alarms with at least one other counted solution. Otherwise it is reported as not estimable.

## What the outcomes would mean

- **Confirmed, with a high re-flag rate:** false alarms are tied to the problem, not only to one answer text, so a retry that produces a new correct solution is still likely to be flagged. The persistence result then extends beyond identical inputs.
- **Not confirmed, or a re-flag rate close to the flag rate after no false alarm:** false alarms are tied to the specific answer text. A retry that changes the answer could escape a false alarm, and the paper narrows its persistence claim to retries that repeat the same answer (as with temperature-0 tools).

## Sample size (counted before the analysis)

A code check with the verdicts shuffled at random (which keeps the totals and hides the result) counted 885 counted solutions on 500 problems, 27 false alarms, 20 of them with another counted solution, and 32 ordered pairs after a false alarm. The test therefore has low power: it can detect only a large difference, and a non-confirmed result does not show that there is no effect.

## Limits

The two solutions come from different models, not from a retry of the same model, so they may differ more than retried solutions would. One checker (Llama 3.1 8B at temperature 0), one task type (GSM8K worked solutions). This is a secondary analysis of verdicts collected for other tests; only the analysis is fixed here, not the data collection.

## Command

```
python tools/persist_changed.py
```
