# Pre-registration: the rule on FreshQA with a large API-served checker (gpt-oss-120b)

**Written:** 7 December 2026, before any run of the rule with this checker's verdicts (seeds 9800-9819 never used).

## Why
The paper's FreshQA test (seeds 8600-8619, corrected criterion) used two small judges (Phi-4 Mini, Llama 3.1 8B)
that separate fresh from stale answers weakly (catch minus false-alarm rate about 0.25), and buying the fresher tool
beat the rule by 12.3%. Test B (PREREGISTRATION_persist_freshqa_api.md) collected the verdicts of a much larger
checker, gpt-oss-120b via the Groq API, on the same FreshQA answers. This test asks whether the rule does better when
its checker is stronger. It is a follow-up designed after the earlier FreshQA result had been seen.

## What is known before the run (stated honestly)
- The checker's rates from its first ask, computed by `measure` (design information, not an outcome of this test):
  mixed stream q = 0.867 (83 stale answers), f = 0.409; news stream q = 0.917 (72), f = 0.802. So separation is
  about 0.46 on the mixed stream (better than the small judges) and about 0.11 on the news stream (worse).
- The code was checked only with the fake `stub` judge (seeds 9990-9991); no run used the gpt-oss-120b verdicts.

## Frozen design (identical to the paper's FreshQA test except the checker and the seeds)
- **Verdicts:** `data/processed/freshqa_judge_groq_openai_gpt-oss-120b_plain.json`, built by
  `python experiments/run_freshqa_api.py build` from `results/freshqa_repeat_groq_openai_gpt-oss-120b_20261207-223302.json`:
  the FIRST of the four asks (seed 1, temperature 0.7) for each answer. Where the old and the new answer are identical
  the new answer's verdict is used for both. The cross-check comparison ('same') is Phi-4 Mini's, as in the paper.
- **Code:** `experiments/run_freshqa_confirm.py` unchanged, run through `experiments/run_freshqa_api.py confirm`
  with `EREPLAN_NETPV=1` (the corrected check criterion) and `EREPLAN_FMAX` unset, as in `run_corrected_suite.py`.
- **Strategies:** never, use_B, always_x, v4, v5, rho_cap (the proposed rule), rho_noaudit. Nothing re-tuned.
- **Conditions per seed (12):** stream {news, mixed} x tool A stale in {100, 50, 25}% of runs x B price {24, 30}.
  Wrong answer = 3 tasks.
- **Seeds:** 9800-9819 (20, never used). Run once.
- **Unit and tests:** the seed (mean over the 12 conditions); one-sided Wilcoxon; 95% bootstrap CI; Holm over
  H-A1 to H-A3. (In the script's report these appear as H-F1 to H-F4.)

## Hypotheses
- **H-A1:** rho_cap has lower total loss than use_B (buying the fresher tool).
- **H-A2:** rho_cap has lower total loss than never checking.
- **H-A3:** rho_cap has lower total loss than v5.
- **H-A4 (secondary, alone at alpha 0.05):** where tool A goes stale in only 25% of runs, rho_cap is below use_B.

## Descriptive (no test)
The rule's loss relative to use_B, per stream, compared with the small judges' result on seeds 8600-8619. Different
seeds, so only the direction is compared.

## Reading the outcomes
- H-A1 confirmed: with a stronger checker the rule beats buying the fresher tool on FreshQA; the paper's FreshQA
  negative result is then tied to weak checkers, which agrees with the detectability analysis.
- H-A1 not confirmed: reported as a negative result; buying the fresher tool stays better on FreshQA even with a
  120B checker. No re-run with other prices, staleness rates or asks.

## Stated limits
- One sampled verdict per answer is reused on every check of that answer, so the testbed's repeat rate is 1, while
  test B measured 0.887; this slightly understates what a retry could achieve.
- The comparator is Phi-4 Mini, not the 120B model. Staleness timing, question order and timeouts are simulated.
- The checker's training data may predate April 2026, which may explain its high false-alarm rate on news questions.
