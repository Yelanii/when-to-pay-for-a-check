# Pre-registration: Study C — do checkers repeat a false alarm when the correct answer changes?

Written and committed to the repository **before** the confirmatory run below. No verdict of the three new checkers on these solutions has been collected.

## Why

Every persistence measurement in the article shows the checker an identical answer on a re-check. The one test with a *different* correct answer (`PREREGISTRATION_persist_changed.md`, `tools/persist_changed.py`) used one checker, Llama 3.1 8B, and only 31 cases: after a false alarm it flagged a different correct solution to the same problem in 0 of 31 cases. Reviewers called this evidence thin. If false alarms are tied to the answer rather than the problem, an agent can escape a false alarm by producing a new answer, which is cheaper than a second tool; if they carry over, it cannot. This study repeats the test with three more checkers.

## Data (nothing is generated except the new verdicts)

- **Problems:** the first 500 GSM8K problems of the fixed shuffle used by Studies M, M2 and F (`load_gsm8k(500, seed=11)`).
- **Solutions:** worked solutions already written by four solver models and cached in `data/processed/d1_cache_*.json`: Qwen2.5 1.5B, Qwen2.5 3B and Phi-4 Mini on problems 1–500, and Llama 3.2 3B on problems 201–500 (Study F). These caches are only read, never written.
- **Counted solution:** its final number equals the GSM8K answer and it is not loud. Only counted solutions are judged, because only false alarms matter here.
- **New checkers:** Qwen2.5 1.5B, Qwen2.5 3B and Phi-4 Mini, through Ollama at temperature 0, with the `JUDGE_SOLUTION` prompt of `ereplan/tools_live.py`, the same prompt as Studies M and M2. A flag means the checker said the final answer is not correct, so every flag here is a false alarm. A checker never judges solutions written by its own model.
- **Existing checker (descriptive only):** the Llama 3.1 8B verdicts already collected, read without new calls; they reproduce the earlier 0/31 result.
- New verdicts are cached in `data/processed/changed_cache_<model>.json`.

Expected size (from a stub run with random verdicts): about 1,000, 950 and 860 counted solutions for the three checkers, about 2,800 checks in total.

## Measures (per checker)

Over ordered pairs (x, y) of different counted solutions to the same problem, judged by the same checker:
- **Re-flag rate on a different answer:** P(y flagged | x flagged).
- **Flag rate after no false alarm:** P(y flagged | x not flagged).
- The false-alarm rate f; the number of false alarms that have at least one other counted solution.
- Intervals: problem-level bootstrap (10,000 resamples of problems, seed 0), because pairs from one problem are not independent.

## Hypotheses

A checker is tested only if it has at least **20** false alarms with another counted solution; otherwise it is reported as not estimable.

- **H-C2 (carry-over above baseline), per checker:** the re-flag rate on a different answer exceeds the flag rate after no false alarm. **Confirmed** if a one-sided Fisher exact test on the pair counts gives p < 0.05 after Holm correction over the tested checkers, **and** the bootstrap 95% interval of the difference lies above zero.
- **H-C3 (false alarms are mostly tied to the answer), per checker:** the re-flag rate on a different answer is below 0.5. **Confirmed** if the upper end of its bootstrap 95% interval is below 0.5. For comparison, on an identical answer these checkers re-flag 100% of false alarms at temperature 0 and 84–88% at temperature 0.7 (Table 7 of the article).

H-C2 and H-C3 are not opposites: a checker can carry over more than its baseline (H-C2) and still re-flag a different answer far less often than an identical one (H-C3).

## What the outcomes would mean

- **H-C3 confirmed for most checkers:** a false alarm is mostly tied to the answer text. Producing a different correct answer usually escapes it, whereas retrying the same answer does not. This supports regenerating an answer as a cheap alternative to a second tool, which the article will state as an implication, not as a tested policy.
- **H-C3 not confirmed:** false alarms carry over to new answers, so only a second tool (cross-check) escapes them, and the article's claim is narrowed accordingly.
- **H-C2 confirmed:** some problems attract false alarms whatever the answer (problem difficulty), which is reported alongside H-C3.
- Every outcome will be reported in the article.

## Limits

The different answers come from different models, not from the same model regenerating, so they may differ more than a regenerated answer would. One task type (GSM8K worked solutions), temperature 0 only. The three checkers are small models (1.5B to 3.8B). The flag rate after no false alarm is also the checker's false-alarm rate on a related answer, so H-C2 mixes persistence with problem difficulty.

## Commands

```
python experiments/measure_changed_checkers.py dev       # 10 problems, pipeline check (not results)
python experiments/measure_changed_checkers.py confirm   # the pre-registered run
```
