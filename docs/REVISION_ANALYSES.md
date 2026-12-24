# Analyses added in revision (December 2026)

None of these analyses was pre-registered, except the run in section 6; each uses only saved model outputs or re-runs saved seeds, and each is produced by the script named in its heading. See also `docs/OBSERVATION_MODEL.md`, `docs/MONITORING_DECOMPOSITION.md` and `docs/PREREG_TIMELINE.md`.

## 1. Repeated false alarms per answer (`tools/persistence_clusters.py`)

Correct answers only, temperature 0.7, every ask a fresh model call on an identical input. Intervals: 95%, from 2,000 resamples of answers (not asks). Lags: flag rate k asks after a flag. Run of 3: share of correct answers flagged on the first three asks, which is what fails a step under check-and-retry with R = 2.

| Checker | answers x asks | f [95%] | re-flag r [95%] | flag after no flag | lag 1..k | run of 3 observed [95%] | f^3 | f r^2 | beta-binomial | implied pi |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:1.5b (GSM8K steps) | 276 x 8 | 0.138 [0.102, 0.176] | 0.880 [0.816, 0.931] | 0.019 [0.011, 0.028] | 0.88 / 0.88 / 0.90 / 0.87 / 0.92 / 0.86 / 0.78 | 0.109 [0.076, 0.145] | 0.0026 | 0.1069 | 0.1133 | 0.860 |
| qwen2.5:3b (GSM8K steps) | 276 x 8 | 0.083 [0.055, 0.115] | 0.841 [0.736, 0.918] | 0.010 [0.004, 0.017] | 0.84 / 0.85 / 0.85 / 0.81 / 0.85 / 0.78 / 0.68 | 0.072 [0.043, 0.105] | 0.0006 | 0.0585 | 0.0703 | 0.826 |
| llama3.1:8b (GSM8K steps) | 276 x 8 | 0.098 [0.070, 0.129] | 0.682 [0.535, 0.798] | 0.026 [0.016, 0.037] | 0.68 / 0.75 / 0.82 / 0.64 / 0.96 / 0.64 / 0.45 | 0.062 [0.036, 0.091] | 0.0009 | 0.0455 | 0.0714 | 0.648 |
| phi4-mini (GSM8K steps) | 276 x 8 | 0.106 [0.074, 0.142] | 0.841 [0.743, 0.913] | 0.015 [0.007, 0.024] | 0.84 / 0.87 / 0.88 / 0.82 / 0.93 / 0.83 / 0.69 | 0.087 [0.054, 0.123] | 0.0012 | 0.0752 | 0.0882 | 0.822 |
| gpt-oss-120b (FreshQA answers) | 576 x 4 | 0.433 [0.395, 0.470] | 0.886 [0.861, 0.910] | 0.083 [0.064, 0.101] | 0.89 / 0.87 / 0.88 | 0.359 [0.321, 0.398] | 0.0813 | 0.3404 | 0.3594 | 0.800 |

Reading: the re-flag rate does not fall from lag 1 to lag 3, as a memory of the last verdict would make it. At lags 6 and 7, where few pairs remain, it is somewhat lower. A model in which each answer has its own flag rate (beta-binomial) predicts the run of three to within 0.01. Persistence here is mainly a checker erring again on the same answer, not serial memory. The implied pi = (r - f)/(1 - f) uses the f measured in the same run (matched temperature).

Changed correct answer (`results/persist_changed_20261204-221916.json`): 27 false alarms by Llama 3.1 8B (temperature 0); 20 of them were on problems with at least one other correct solution, giving 31 ordered pairs; 0 of 31 re-flagged (Wilson upper bound 0.11). One checker, one sample.

## 2. What happens after a flag on real tool pairs (`tools/crosscheck_tables.py`)

Flagged answers of tool X (not loud) and the alternative Y's answer to the same problem. Correct share: the share of these steps that end with a correct answer under each way of handling the flag. At temperature 0 a retry returns the same answer, which is flagged again, so the step fails; cross-check and 'always take Y' give the same final answer on every step (agreeing answers are equal). Intervals: 95%, resampling problems.

| Study | Pair X -> Y | flagged | Y loud | agree, both right | agree, both wrong | disagree, only X right | disagree, only Y right | disagree, both wrong | net gain per disagreement [95%] | correct: keep / retry / cross |
|---|---|---|---|---|---|---|---|---|---|---|
| M (1-200) | qwen1.5b -> phi4 | 40 | 2 | 3 | 0 | 1 | 28 | 6 | 0.77 [0.60, 0.91] | 0.100 / 0.000 / 0.775 |
| M (1-200) | qwen3b -> phi4 | 39 | 3 | 6 | 1 | 1 | 25 | 3 | 0.83 [0.66, 0.97] | 0.179 / 0.000 / 0.795 |
| M (1-200) | qwen1.5b -> qwen3b | 40 | 0 | 3 | 2 | 1 | 18 | 16 | 0.49 [0.29, 0.66] | 0.100 / 0.000 / 0.525 |
| M2 (201-500) | qwen1.5b -> phi4 | 64 | 4 | 8 | 0 | 1 | 43 | 8 | 0.81 [0.69, 0.92] | 0.141 / 0.000 / 0.797 |
| M2 (201-500) | qwen3b -> phi4 | 62 | 5 | 6 | 1 | 0 | 41 | 9 | 0.82 [0.70, 0.92] | 0.097 / 0.000 / 0.758 |
| M2 (201-500) | qwen1.5b -> qwen3b | 64 | 2 | 6 | 1 | 2 | 34 | 19 | 0.58 [0.42, 0.73] | 0.141 / 0.000 / 0.641 |
| pooled | qwen1.5b -> phi4 | 104 | 6 | 11 | 0 | 2 | 71 | 14 | 0.79 [0.69, 0.89] | 0.125 / 0.000 / 0.788 |
| pooled | qwen3b -> phi4 | 101 | 8 | 12 | 2 | 1 | 66 | 12 | 0.82 [0.72, 0.91] | 0.129 / 0.000 / 0.772 |
| pooled | qwen1.5b -> qwen3b | 104 | 2 | 9 | 3 | 3 | 52 | 35 | 0.54 [0.42, 0.66] | 0.125 / 0.000 / 0.596 |

The pre-registered A2 criterion (alternative right in more than half of flagged disagreements) was met for both cross-family pairs in both studies and not for the same-family pair (52/90 pooled), although there too the alternative alone was right far more often than the flagged answer alone (52 against 3).

## 3. No leakage from Study M2 into the live-tool test

The live-tool priors and told rates are constants in `ereplan/agent_live.py`: advertised accuracies {'A': 0.66, 'B': 0.85}, told q = 68/151 = 0.450 and f = 11/239 = 0.046, rho = 0.1. These are the Study M (problems 1-200) numbers of `results/assumptions_confirm_20261118-131727/report.md` (q: 36/89 + 32/62; f: 4/107 + 7/132). No Study M2 number enters the live test, which runs on problems 201-500. The test's loss weights were chosen from Study M accuracies, and its first pre-registration was committed after the Study M2 report had been seen; the article discloses this.

## 4. Live tools: seed-level and problem-level intervals

Seed level: `results/d1power_confirm_20261121-175005/report.md` (200 seeds, pre-registered). Problem level: `results/live_problems_20261126-144831/report.md` (100 replicates of 300 problems drawn with replacement, 10 seeds each; not pre-registered). The article's Table of the four comparisons copies both.

## 5. Cheapest policy by loss weight on the live tools

`results/live_weights_20261125-230704/report.md` lists, for 24 settings (L = 50, 100, 200, 400; F = 1, 2, 4 service prices; B priced 45 or 62), the cheapest and second-cheapest policy and every policy's loss. Summary: never checking or CUSUM where L <= 100; cross-checking every call (B at 62) or buying B (B at 45) where L = 200; buying B where L = 400. The rule was cheapest in none.

## 6. The gpt-oss-120b arithmetic run

`results/repeat_partial_groq_openai_gpt-oss-120b_20261208-142138.json` summarizes a run of gpt-oss-120b on the 276 arithmetic steps that the free daily limit stopped after 272 steps (1,088 asks, no false alarm). It was pre-registered (`preregistration/PREREGISTRATION_persist_api.md`), but without a false alarm its hypothesis could not be tested, so it is not counted among the 35 experiments.

## 7. Distinct steps behind the re-flag counts in the GSM8K agent (`tools/distinct_steps.py`)

After a false alarm on a correct step, the agent runs the step again and asks the checker again. The counts of experiment 1 replay saved verdicts on the same 100 problems in every run, so they come from a few dozen distinct steps. In the last column every saved answer (step and attempt) counts once. The per-answer rates of section 1 are the better measure.

| Checker | temperature | flagged again / rechecks | rate | distinct steps | rate, every saved answer once |
|---|---|---|---|---|---|
| qwen2.5:1.5b | 0 | 2,867 / 2,867 | 100.0% | 36 | 100.0% (71 answers) |
| qwen2.5:1.5b | 0.7 | 2,552 / 2,774 | 92.0% | 41 | 89.3% (75 answers) |
| qwen2.5:3b | 0 | 2,124 / 2,124 | 100.0% | 21 | 100.0% (42 answers) |
| qwen2.5:3b | 0.7 | 2,123 / 2,573 | 82.5% | 32 | 77.2% (57 answers) |

## 8. Failed tasks on the live tools, by cause (`tools/failures_by_cause.py`)

Percent of tasks, over the 200 seeds and four conditions of experiment 25. On these tools a retry returns the same answer and the same verdict, so a flag that is not cross-checked fails the task. Most failures of the retrying rule follow correct flags on wrong answers, not false alarms. Cross-checking fails a flagged task only when the second service fails loudly at every attempt.

| Policy | failed | loud answer | correct flag on a wrong answer | false alarm | tasks on service B |
|---|---|---|---|---|---|
| the retrying rule told q and f | 21.2% | 3.8% | 15.2% | 2.2% | 17% |
| always check and retry | 10.7% | 5.1% | 4.9% | 0.7% | 77% |
| cross-check every call | 4.5% | 3.1% | 1.5% | 0.0% | 0% |
| never check | 3.2% | 3.2% | 0.0% | 0.0% | 3% |

## 9. Failed tasks in the GSM8K agent, by cause (`tools/gsm8k_failures.py`)

Percent of tasks in experiment 1, 4,800 tasks per row. A task fails when all three attempts at one of its steps fail loudly or are flagged. Each failed task is counted under its last answer. All 480 runs were repeated from the answer cache and matched their saved losses. Always checking and retrying failed mostly on false alarms: 87 to 96% of its failed tasks ended on one, and 97 to 99% had at least one on the failed step.

| Checker | Temperature | Policy | failed | loud answer | correct flag on a wrong answer | false alarm | failures that ended on a false alarm |
|---|---|---|---|---|---|---|---|
| qwen2.5:1.5b | 0 | always check and retry | 31.0% | 2.2% | 1.9% | 26.8% | 1,288 of 1,486 (87%) |
| qwen2.5:1.5b | 0 | the retrying rule that expects repeats | 0.8% | 0.2% | 0.1% | 0.5% | 26 of 38 (68%) |
| qwen2.5:1.5b | 0 | the retrying rule that assumes independent verdicts | 4.9% | 0.4% | 0.4% | 4.2% | 202 of 236 (86%) |
| qwen2.5:1.5b | 0.7 | always check and retry | 26.8% | 1.2% | 1.6% | 23.9% | 1,146 of 1,284 (89%) |
| qwen2.5:1.5b | 0.7 | the retrying rule that expects repeats | 0.6% | 0.1% | 0.0% | 0.5% | 24 of 28 (86%) |
| qwen2.5:1.5b | 0.7 | the retrying rule that assumes independent verdicts | 4.4% | 0.3% | 0.3% | 3.8% | 183 of 212 (86%) |
| qwen2.5:3b | 0 | always check and retry | 17.6% | 0.6% | 0.4% | 16.6% | 796 of 844 (94%) |
| qwen2.5:3b | 0 | the retrying rule that expects repeats | 1.3% | 0.1% | 0.0% | 1.2% | 56 of 64 (88%) |
| qwen2.5:3b | 0 | the retrying rule that assumes independent verdicts | 5.7% | 0.3% | 0.2% | 5.2% | 250 of 274 (91%) |
| qwen2.5:3b | 0.7 | always check and retry | 17.2% | 0.3% | 0.3% | 16.6% | 798 of 828 (96%) |
| qwen2.5:3b | 0.7 | the retrying rule that expects repeats | 1.0% | 0.1% | 0.0% | 0.9% | 43 of 49 (88%) |
| qwen2.5:3b | 0.7 | the retrying rule that assumes independent verdicts | 5.9% | 0.2% | 0.1% | 5.5% | 265 of 281 (94%) |

## 10. How sure the break-even premiums are (`tools/break_even_intervals.py`)

Experiment 18, tool A always degrades. The break-even premium is the extra price of tool B above which the rule is cheaper than buying B. It is read off the mean losses of the 20 seeds, with a straight line between the tested premiums. Intervals: 95%, from 20,000 resamples of the 20 seeds, the same seeds for every setting. They describe these seeds and this grid. The spread between single seeds is wider and is given in [MONITORING_DECOMPOSITION.md](MONITORING_DECOMPOSITION.md).

| Checker (q, f) | Share of loud failures | Break-even premium | 95% interval |
|---|---|---|---|
| high (0.95, 0.15) | 0.5 | +33.3% | 20.7 to 42.0 |
| mid (0.85, 0.35) | 0.5 | +40.4% | 27.3 to 50.4 |
| low (0.80, 0.55) | 0.5 | +43.2% | 30.0 to 53.7 |
| high (0.95, 0.15) | 0 | +67.3% | 58.6 to 75.3 |
| mid (0.85, 0.35) | 0 | +75.4% | 67.1 to 82.4 |
| low (0.80, 0.55) | 0 | +83.8% | 74.7 to 92.9 |

| Paired difference on the same seeds | Points | 95% interval |
|---|---|---|
| weak checker instead of a good one, with loud failures | 9.9 | 5.4 to 15.3 |
| no loud failures instead of half of them, good checker | 34.0 | 25.0 to 46.5 |
| no loud failures (good checker) against a weak checker (with loud failures) | 24.1 | 12.2 to 37.0 |
| weak checker instead of a good one, without loud failures | 16.5 | 9.0 to 24.6 |

Reading: every interval of a difference lies above zero, so the order holds on these seeds: a weaker checker raises the premium, and losing the loud failures raises it more. In the last setting (low, no loud failures) 13 of the 20,000 resamples had no break-even below the largest tested premium (+100%) and were counted as 100.
