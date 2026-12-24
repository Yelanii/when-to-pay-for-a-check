# The 35 pre-registered experiments of the article

This file maps every pre-registered experiment reported in the article to its plan, seeds, hypotheses and saved
results. It matches the article version with **35 experiments, 104 hypotheses (76 confirmed)** and release **v1.5.2**.
[PREREG_TIMELINE.md](PREREG_TIMELINE.md) shows, for each experiment, when its pre-registration was committed relative to
its run, with a hash of its saved results.

- **Core** (60 hypotheses, 46 confirmed): the hypotheses were fixed before the first run of their experiment.
- **Follow-up** (44 hypotheses, 30 confirmed; two not estimable, counted as not confirmed): the test was designed after
  related results had been seen. Each was still pre-registered before its own run, on fresh seeds or unseen data, but the
  choice to run it was informed by earlier data.
- **Repeated** (experiments 2 and 4 to 16, of both kinds): these repeat earlier runs with the corrected check criterion and
  fresh seeds, after the first results had been seen. The table gives the second results.
  [REPEATED_EXPERIMENTS.md](REPEATED_EXPERIMENTS.md) shows both. The first runs confirmed 39 of the same 51 hypotheses, and
  the second runs 38.
- Studies M and M2 also report nine pre-registered checks of the cross-check assumptions (all met); they are
  checks against thresholds, not hypotheses, and are not counted in the 104.

Section numbers refer to the article. Pre-registration `x` is `preregistration/PREREGISTRATION_x.md`; saved results
are in `results/`; commands are in [REPRODUCING.md](REPRODUCING.md).

| # | Experiment | Testbed | Seeds or items | Hypotheses (confirmed) | Kind | Pre-registration | Saved results | Section |
|---|---|---|---|---|---|---|---|---|
| 1 | Repeated verdicts with real checkers | GSM8K agent | 4000-4009 | 2 (2) | core | `persistence (E3)` | `realagent_persist_20261025-004642` | VII-B1 |
| 2 | Label-free rule with real checkers (Study R) | GSM8K agent | 4300-4309 | 2 (0) | core | `realtools` | `realagent_v5_20261119-175229` | VII-C1 |
| 3 | Corrected against earlier criterion | Simulator | 8100-8119 | 3 (2) | core | `netpv` | `netpv_confirm_20261116-231543` | V-C |
| 4 | Label-free rule | Simulator | 8200-8219 | 7 (5) | core | `corrected_suite (v5)` | `v5_confirm_20261117-141451_netpv` | VII-B1, VII-C1 |
| 5 | Unreliable comparisons (A3) | Simulator | 8220-8229 | 1 (1) | core | `corrected_suite (v5 C)` | `v5_stress_20261117-142756_netpv` | VII-C3 |
| 6 | Distance to Bayes-optimal | Simulator (small) | 8240-8259 | 3 (3) | core | `corrected_suite (v5 B)` | `bayes_confirm_20261117-154016_netpv` | VII-C2 |
| 7 | Published methods | Simulator | 8300-8319 | 6 (6) | core | `corrected_suite (core2)` | `core2_confirm_20261117-173234_netpv` | VII-C2 |
| 8 | CostBench, check at 15% | CostBench | 8340-8357 | 5 (3) | core | `corrected_suite (costbench_v5)` | `costbench_v5_confirm_20261117-181237_netpv` | VII-C1 |
| 9 | CostBench, check at 5% | CostBench | 8360-8377 | 3 (3) | follow-up | `corrected_suite (costbench_v5_part2)` | `costbench_v5_cheap_20261117-182202_netpv` | VII-C1 |
| 10 | CostBench, real-checker rates | CostBench | 8400-8417 | 3 (3) | core | `corrected_suite (fr11_realcheckers)` | `fr11_confirm_20261117-183020_netpv` | VII-C1 |
| 11 | Robustness to A1 and A3 | Simulator | 8500-8519 | 3 (3) | core | `corrected_suite (robustness)` | `robustness_confirm_20261117-212216_netpv` | VII-C3 |
| 12 | FreshQA, two judge families | FreshQA | 8600-8619 | 4 (1) | core | `corrected_suite (freshqa)` | `freshqa_confirm_20261117-222920_netpv` | VII-A3 |
| 13 | Any tool can degrade | Simulator | 8700-8719 | 5 (3) | core | `corrected_suite (anytool)` | `anytool_confirm_20261117-225549_netpv` | VII-A1 |
| 14 | Monitoring vs. buying | Simulator | 8800-8819 | 2 (1) | core | `corrected_suite (boundary)` | `boundary_confirm_20261117-230438_netpv` | VII-A1 |
| 15 | Ablation | Simulator | 8900-8919 | 5 (4) | core | `corrected_suite (ablation_v51)` | `ablation_confirm_20261118-014709_netpv` | VII-C5 |
| 16 | Learning rho | Simulator | 9000-9019 | 2 (2) | core | `corrected_suite (rho)` | `rho_confirm_20261118-085301_netpv` | VII-C5 |
| 17 | Decision-value symmetry | Simulator | 9100-9119 | 2 (2) | core | `dvsym` | `dvsym_confirm_20261119-231137` | V-C |
| 18 | Detectability and the boundary | Simulator | 9200-9219 | 3 (3) | core | `detect` | `detect_confirm_20261120-230307` | VII-A2 |
| 19 | Live tools, natural degradation | Live services | 7100-7119 | 3 (1) | follow-up | `D1` | `d1_confirm_20261121-021314` | VII-D |
| 20 | Live tools, calibrated prior | Live services | 7200-7219 | 2 (0) | follow-up | `d1cal` | `d1cal_confirm_20261121-103616` | VII-D |
| 21 | Exact step cost | Simulator | 9300-9319 | 2 (2) | core | `exactline` | `exactline_confirm_20261121-120338` | V-B |
| 22 | Prior fix, simulator | Simulator | 9400-9419 | 2 (2) | follow-up | `priorfix` | `priorfix_sim_confirm_20261121-171041` | VII-C6 |
| 23 | Prior fix, live tools | Live services | 7300-7319 | 3 (2) | follow-up | `priorfix` | `priorfix_live_confirm_20261121-151854` | VII-C6 |
| 24 | Prior fix, CostBench | CostBench | 9500-9517 | 3 (3) | follow-up | `priorfix` | `priorfix_cb_confirm_20261121-153037` | VII-C6 |
| 25 | Live tools, 200 seeds | Live services | 7400-7599 | 4 (4) | follow-up | `d1power` | `d1power_confirm_20261121-175005` | VII-D |
| 26 | Gradual decline, changing checker | Simulator | 9600-9619 | 5 (5) | follow-up | `drift` | `drift_confirm_20261121-195725` | VII-C4 |
| 27 | Model family or accuracy (Study F) | GSM8K | problems 201-500 | 2 (1) | follow-up | `family` | `family_confirm_20261121-223532` | VII-B2 |
| 28 | Larger local checkers repeat | GSM8K steps | 276 steps x 8 asks | 2 (2) | follow-up | `persist_larger` | `repeat_llama3.1_8b_20261126-020224.json, repeat_phi4-mini_20261126-065520.json` | VII-B1 |
| 29 | Published methods given the cross-check | Simulator | 9700-9719 | 3 (3) | follow-up | `core2x` | `core2x_confirm_20261126-144830` | VII-C2 |
| 30 | False alarm on a changed correct answer | GSM8K (saved verdicts) | problems 1-500 | 1 (0) | follow-up | `persist_changed` | `persist_changed_20261204-221916.json` | VII-B1 |
| 31 | gpt-oss-120b repeats on FreshQA | FreshQA | 659 answers x 4 asks | 1 (1) | follow-up | `persist_freshqa_api` | `freshqa_repeat_groq_openai_gpt-oss-120b_20261207-223302.json` | VII-B1 |
| 32 | FreshQA with the gpt-oss-120b checker | FreshQA | 9800-9819 | 4 (1) | follow-up | `freshqa_api` | `freshqa_confirm_20261207-230450_api` | VII-A3 |
| 33 | A1-A3 on real tools (Study M) | GSM8K, FreshQA | problems 1-200; 574 pairs | 5 checks (5) | core | `realtools` | `assumptions_confirm_20261118-131727` | VII-B2 |
| 34 | A1 and A2 on new problems (Study M2) | GSM8K | problems 201-500 | 4 checks (4) | core | `assumptions_ext` | `assumptions_ext_confirm_20261119-234258` | VII-B2 |
| 35 | False alarm on a different correct answer, three more checkers (Study C) | GSM8K (cached solutions) | problems 1-500 | 6 (2; 2 not estimable) | follow-up | `changed_checkers` | `changed_checkers_confirm_20261214-234457` | VII-B1 |

**Total:** 35 experiments; 104 hypotheses, 76 confirmed (core 60/46, follow-up 44/30; two not estimable, counted as not confirmed); plus 9 assumption checks (9 met).

As pre-registered, each experiment is its own family, with Holm's correction inside it. A check that was not
pre-registered (`python tools/global_holm.py`) applies one Holm correction across all experiments to the 76
hypotheses decided by a p-value: 52 of their 55 confirmations stand (two ablation hypotheses of experiment 15 and
H-F4 of experiment 23 fall). The other 21 confirmations rest on unadjusted 95% confidence intervals.

Analyses reported in the article that were not pre-registered (problem-level resampling and the loss-weight grid on
the live tools) are listed in section 4 of
[REPRODUCING.md](REPRODUCING.md) and are not counted above.

## Pre-registered tests that are not counted among the 35

- **gpt-oss-120b on GSM8K arithmetic steps** (`PREREGISTRATION_persist_api.md`): the free daily limit stopped the run at
  1,088 of 1,104 asks. It raised no false alarm, so its hypothesis could not be tested. The article reports it.
- **A simulation test of repeated false alarms** with an earlier version of the rule (`PREREGISTRATION_persistence.md`,
  parts E1 and E2, results `persist_confirm_20261024-234247`): four of eight hypotheses were confirmed. The report prints
  H-E8a as confirmed, but the plan's outcome section corrects this to not confirmed. The article mentions the test.
- **Seven plans for earlier versions of the rule and the agent**: `confirm_leak`, `confirm_always`, `v2`, `costbench`,
  `selfcal`, `falsealarm` and `realagent`. Their results are superseded by the experiments above (see
  [preregistration/README.md](../preregistration/README.md)).
- **The first runs of the 14 repeated experiments** ([REPEATED_EXPERIMENTS.md](REPEATED_EXPERIMENTS.md)).
