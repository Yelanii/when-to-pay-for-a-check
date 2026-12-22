# The 14 repeated experiments: first and second results

Built by `tools/repeated_experiments.py` from the saved reports. No model is called.

Experiments 2 and 4 to 16 of [EXPERIMENTS.md](EXPERIMENTS.md) repeat earlier runs. In the first runs, the rule's check criterion left out the cost of resolving a true catch ([PREREGISTRATION_netpv.md](../preregistration/PREREGISTRATION_netpv.md)). The second runs use the corrected criterion and fresh seeds, with the same designs and hypotheses ([PREREGISTRATION_corrected_suite.md](../preregistration/PREREGISTRATION_corrected_suite.md), and [PREREGISTRATION_realtools.md](../preregistration/PREREGISTRATION_realtools.md) for experiment 2). **The first results had been seen before the second runs. The article counts only the second results.**

Of the same 51 hypotheses (48 core), the first runs confirmed 39 and the second runs 38.

| # | Experiment | Kind | First run: seeds, results | Second run: seeds, results | Hypotheses | Confirmed, first run | Confirmed, second run |
|---|---|---|---|---|---|---|---|
| 2 | Label-free rule with real checkers (Study R) | core | 4100-4109, `realagent_v5_20261027-174158` | 4300-4309, `realagent_v5_20261119-175229` | 2 | 1 | 0 |
| 4 | Label-free rule | core | 1700-1719, `v5_confirm_20261027-024238` | 8200-8219, `v5_confirm_20261117-141451_netpv` | 7 | 6 | 5 |
| 5 | Unreliable comparisons (A3) | core | 1720-1729, `v5_stress_20261027-030335` | 8220-8229, `v5_stress_20261117-142756_netpv` | 1 | 0 | 1 |
| 6 | Distance to Bayes-optimal | core | 1820-1839, `bayes_confirm_20261027-030012` | 8240-8259, `bayes_confirm_20261117-154016_netpv` | 3 | 3 | 3 |
| 7 | Published methods | core | 2410-2429, `core2_confirm_20261031-213208` | 8300-8319, `core2_confirm_20261117-173234_netpv` | 6 | 6 | 6 |
| 8 | CostBench, check at 15% | core | 2000-2017, `costbench_v5_confirm_20261028-162916` | 8340-8357, `costbench_v5_confirm_20261117-181237_netpv` | 5 | 3 | 3 |
| 9 | CostBench, check at 5% | follow-up | 2200-2217, `costbench_v5_cheap_20261028-204212` | 8360-8377, `costbench_v5_cheap_20261117-182202_netpv` | 3 | 3 | 3 |
| 10 | CostBench, real-checker rates | core | 2800-2817, `fr11_confirm_20261110-202709` | 8400-8417, `fr11_confirm_20261117-183020_netpv` | 3 | 3 | 3 |
| 11 | Robustness to A1 and A3 | core | 6100-6119, `robustness_confirm_20261115-175519` | 8500-8519, `robustness_confirm_20261117-212216_netpv` | 3 | 3 | 3 |
| 12 | FreshQA, two judge families | core | 2700-2719, `freshqa_confirm_20261110-204328` | 8600-8619, `freshqa_confirm_20261117-222920_netpv` | 4 | 1 | 1 |
| 13 | Any tool can degrade | core | 5200-5219, `anytool_confirm_20261110-213220` | 8700-8719, `anytool_confirm_20261117-225549_netpv` | 5 | 3 | 3 |
| 14 | Monitoring vs. buying | core | 5100-5119, `boundary_confirm_20261110-214056` | 8800-8819, `boundary_confirm_20261117-230438_netpv` | 2 | 1 | 1 |
| 15 | Ablation | core | 1800-1819, `ablation_confirm_20261109-202104` | 8900-8919, `ablation_confirm_20261118-014709_netpv` | 5 | 4 | 4 |
| 16 | Learning rho | core | 1900-1919, `rho_confirm_20261110-022819` | 9000-9019, `rho_confirm_20261118-085301_netpv` | 2 | 2 | 2 |
| | **Total** | | | | **51** | **39** | **38** |

13 of the 14 first runs were made before the public commit history starts (12 November 2026), so the history does not show the order of plan and run for them. The exception is experiment 11.

Before the first run of experiment 2, its analysis was previewed on seeds 4000-4009 with saved answers only (`realagent_v5_20261027-011947`, 939 answers missing). `PREREGISTRATION_v5.md` reports this preview, and it is not counted.

## The 3 verdicts that changed

| # | Hypothesis | First run | Second run |
|---|---|---|---|
| 2 | R-V1 v5 below v4 | 75.3 vs 75.8 (-0.7%); 160 pairs p = 0.00089; per seed 8 of 10 lower, p = 0.032: confirmed | 74.8 vs 75.8 (-1.2%); 160 pairs p = 0.014; per seed 7 of 10 lower, p = 0.08: not confirmed |
| 4 | H-V6 v5 learns f without labels | median \|f_hat - f\| at the end of a run = 0.028 (need <= 0.03): confirmed | median \|f_hat - f\| at the end of a run = 0.041 (need <= 0.03): not confirmed |
| 5 | H-C1 at e = 0.1, v5 below v4 | 150.4 vs 151.2, p = 0.38 over 10 seeds: not confirmed | 149.7 vs 152.5, p = 0.00098 over 10 seeds: confirmed |

## Every hypothesis

Names in the reports: `v5` is the rule (no labels), `v5_told` the same rule told q and f, `v6` the rule with retesting, `rho_cap` the rule with rho learning, `v4` the retrying rule told q and f, `v4_nocal` the retrying rule without labels, `v2` an earlier rule, `always_x` cross-checking every call, and `use_B` buying the reliable tool. `ssv`, `rdecusum` and `glrklucb` are the adapted published methods, and `full`, `nofa`, `noxc`, `noswitch`, `told` and `nowindow` the ablation variants. In experiment 15 the percentage is the loss of the variant against the full rule, and the interval that of the full rule against the variant. The plan of the second run of experiment 2 calls R-V1 and R-V2 R-N1 and R-N2, and decides R-N1 by the test over seeds.

| # | Hypothesis | First run | Second run |
|---|---|---|---|
| 2 | R-V1 v5 below v4 | 75.3 vs 75.8 (-0.7%); 160 pairs p = 0.00089; per seed 8 of 10 lower, p = 0.032: confirmed | 74.8 vs 75.8 (-1.2%); 160 pairs p = 0.014; per seed 7 of 10 lower, p = 0.08: not confirmed |
| 2 | R-V2 v5's learned f within 0.05 of the calibrated f | median error 0.080: not confirmed | median error 0.067: not confirmed |
| 4 | H-V1 v5 below v4 by >= 3% | 145.5 vs 147.1 (-1.0%, 95% CI -1.4% to -0.6%), Wilcoxon p = 0.00035 over 20 seeds, Holm ok: not confirmed | 144.8 vs 145.8 (-0.7%, 95% CI -1.1% to -0.2%), Wilcoxon p = 0.0036 over 20 seeds, Holm ok: not confirmed |
| 4 | H-V2 v5 below v4_nocal by >= 5% | 145.5 vs 165.1 (-11.8%, 95% CI -12.4% to -11.2%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed | 144.8 vs 165.8 (-12.7%, 95% CI -13.5% to -11.9%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed |
| 4 | H-V3 v5 below always_x by >= 0% | 145.5 vs 156.8 (-7.2%, 95% CI -8.2% to -6.3%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed | 144.8 vs 157.5 (-8.1%, 95% CI -8.9% to -7.2%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed |
| 4 | H-V4 v5 (no labels) within 3% of v5_told (told q and f) | 145.5 vs 146.2 (-0.4%, 95% CI upper +0.3%): confirmed | 144.8 vs 144.0 (+0.5%, 95% CI upper +1.2%): confirmed |
| 4 | H-V5 persistence barely matters for v5 | loss(pi = 1) - loss(pi = 0) = +0.00 (0.0% of its loss; need <= 2%), vs v4 +3.23 (v5 smaller: p = 9.5e-07): confirmed | loss(pi = 1) - loss(pi = 0) = +0.12 (0.1% of its loss; need <= 2%), vs v4 +3.00 (v5 smaller: p = 9.5e-07): confirmed |
| 4 | H-V6 v5 learns f without labels | median \|f_hat - f\| at the end of a run = 0.028 (need <= 0.03): confirmed | median \|f_hat - f\| at the end of a run = 0.041 (need <= 0.03): not confirmed |
| 4 | H-V7 v5 below v4 told wrong values | 145.5 vs 149.1 (-2.4%), p = 9.5e-07: confirmed | 144.8 vs 148.1 (-2.2%), p = 1.9e-06: confirmed |
| 5 | H-C1 at e = 0.1, v5 below v4 | 150.4 vs 151.2, p = 0.38 over 10 seeds: not confirmed | 149.7 vs 152.5, p = 0.00098 over 10 seeds: confirmed |
| 6 | H-B1 (sanity) Bayes has the lowest mean loss among never, always, cusum, v4 | never 34.10, always 28.62, cusum 28.82, v4 27.49 vs Bayes 26.91: confirmed | never 34.58, always 28.70, cusum 28.77, v4 27.37 vs Bayes 26.82: confirmed |
| 6 | H-B2 v4 within 5% of Bayes-optimal | regret +2.2% (95% CI +1.7% to +2.7%): confirmed | regret +2.0% (95% CI +1.5% to +2.5%): confirmed |
| 6 | H-B3 v4 captures >= 80% of the achievable saving over never-check | 92%: confirmed | 93%: confirmed |
| 7 | H-O1 v5 < ssv | 145.5 vs 174.2 (-16.4%, 95% CI -17.3% to -15.5%), Wilcoxon p = 9.5e-07, Holm ok: confirmed | 147.6 vs 175.5 (-15.9%, 95% CI -17.4% to -14.6%), Wilcoxon p = 9.5e-07, Holm ok: confirmed |
| 7 | H-O2 v5 < rdecusum | 145.5 vs 157.2 (-7.4%, 95% CI -8.1% to -6.7%), Wilcoxon p = 9.5e-07, Holm ok: confirmed | 147.6 vs 159.6 (-7.6%, 95% CI -8.6% to -6.6%), Wilcoxon p = 9.5e-07, Holm ok: confirmed |
| 7 | H-O3 v5 < glrklucb | 145.5 vs 175.0 (-16.8%, 95% CI -17.4% to -16.2%), Wilcoxon p = 9.5e-07, Holm ok: confirmed | 147.6 vs 175.3 (-15.8%, 95% CI -16.7% to -14.9%), Wilcoxon p = 9.5e-07, Holm ok: confirmed |
| 7 | H-O4.1 v4 < ssv | 146.5 vs 174.2 (-15.9%, 95% CI -16.9% to -14.9%), Wilcoxon p = 9.5e-07, Holm ok: confirmed | 148.7 vs 175.5 (-15.3%, 95% CI -16.6% to -14.0%), Wilcoxon p = 9.5e-07, Holm ok: confirmed |
| 7 | H-O4.2 v4 < rdecusum | 146.5 vs 157.2 (-6.8%, 95% CI -7.5% to -6.2%), Wilcoxon p = 9.5e-07, Holm ok: confirmed | 148.7 vs 159.6 (-6.8%, 95% CI -7.7% to -6.0%), Wilcoxon p = 9.5e-07, Holm ok: confirmed |
| 7 | H-O4.3 v4 < glrklucb | 146.5 vs 175.0 (-16.3%, 95% CI -16.9% to -15.7%), Wilcoxon p = 9.5e-07, Holm ok: confirmed | 148.7 vs 175.3 (-15.2%, 95% CI -16.0% to -14.3%), Wilcoxon p = 9.5e-07, Holm ok: confirmed |
| 8 | H-CB1 v5 below v4_nocal | 111.0 vs 110.3 (+0.6%, 95% CI -0.1% to +1.3%), Wilcoxon p = 0.96 over 18 seeds, Holm fail: not confirmed | 111.7 vs 110.2 (+1.4%, 95% CI +0.6% to +2.2%), Wilcoxon p = 1 over 18 seeds, Holm fail: not confirmed |
| 8 | H-CB2 v5 below always_x | 111.0 vs 124.7 (-11.0%, 95% CI -12.0% to -10.0%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed | 111.7 vs 124.9 (-10.6%, 95% CI -11.5% to -9.7%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed |
| 8 | H-CB3 v5 below v4 | 111.0 vs 110.9 (+0.0%, 95% CI -0.3% to +0.3%), Wilcoxon p = 0.75 over 18 seeds, Holm fail: not confirmed | 111.7 vs 111.4 (+0.3%, 95% CI +0.0% to +0.5%), Wilcoxon p = 0.98 over 18 seeds, Holm fail: not confirmed |
| 8 | H-CB4 v4 below v2 | 110.9 vs 120.6 (-8.0%, 95% CI -8.9% to -7.1%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed | 111.4 vs 121.0 (-8.0%, 95% CI -8.9% to -7.0%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed |
| 8 | H-CB5 v5 (no labels) within 3% of v5_told | 111.0 vs 110.0 (+0.9%, 95% CI upper +1.3%): confirmed | 111.7 vs 110.5 (+1.1%, 95% CI upper +1.6%): confirmed |
| 9 | H-CC1 v5 below v4_nocal | 110.7 vs 116.7 (-5.2%, 95% CI -6.1% to -4.2%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed | 109.9 vs 115.7 (-5.0%, 95% CI -6.5% to -3.6%), Wilcoxon p = 7.6e-06 over 18 seeds, Holm ok: confirmed |
| 9 | H-CC3 v5 below always_x | 110.7 vs 116.4 (-4.9%, 95% CI -6.1% to -3.7%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed | 109.9 vs 115.9 (-5.1%, 95% CI -6.2% to -4.1%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed |
| 9 | H-CC2 v5 (no labels) equivalent to v4 told q and f, within +/-3% | 110.7 vs 111.0 (-0.3%, 95% CI -0.8% to +0.1%): confirmed | 109.9 vs 110.0 (-0.1%, 95% CI -0.4% to +0.2%): confirmed |
| 10 | H-RC1 v5 below v4_nocal | 111.0 vs 128.1 (-13.3%, 95% CI -14.2% to -12.4%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed | 111.4 vs 128.2 (-13.1%, 95% CI -14.1% to -11.8%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed |
| 10 | H-RC3 v5 below always_x | 111.0 vs 147.2 (-24.6%, 95% CI -25.6% to -23.5%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed | 111.4 vs 144.1 (-22.7%, 95% CI -24.0% to -21.3%), Wilcoxon p = 3.8e-06 over 18 seeds, Holm ok: confirmed |
| 10 | H-RC2 v5 equivalent to v4 told q and f, within +/-3% | 111.0 vs 110.9 (+0.1%, 95% CI -0.2% to +0.4%): confirmed | 111.4 vs 111.4 (+0.0%, 95% CI -0.3% to +0.3%): confirmed |
| 11 | H-S1 v5 at sigma 0.9 within +2% of sigma 0 (e = 0) | 161.6 vs 161.8 (-0.1%, 95% CI -0.2% to +0.0%): confirmed | 161.4 vs 161.4 (+0.0%, 95% CI -0.1% to +0.1%): confirmed |
| 11 | H-S2 worst cell, v5 below v4 without labels | 162.5 vs 205.1 (-20.8%, 95% CI -22.5% to -18.8%), p = 9.5e-07: confirmed | 164.4 vs 202.3 (-18.7%, 95% CI -20.3% to -17.0%), p = 9.5e-07: confirmed |
| 11 | H-S3 worst cell, v5 within +3% of v4 told | 162.5 vs 162.3 (+0.1%, 95% CI -0.6% to +0.9%): confirmed | 164.4 vs 165.1 (-0.4%, 95% CI -1.3% to +0.6%): confirmed |
| 12 | H-F1 rho_cap below use_B | 154.5 vs 142.4 (+8.5%, 95% CI +4.1% to +13.2%), Wilcoxon p = 1 over 20 seeds, Holm fail: not confirmed | 160.0 vs 142.4 (+12.3%, 95% CI +8.4% to +16.3%), Wilcoxon p = 1 over 20 seeds, Holm fail: not confirmed |
| 12 | H-F2 rho_cap below never | 154.5 vs 194.1 (-20.4%, 95% CI -24.3% to -16.6%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed | 160.0 vs 214.1 (-25.3%, 95% CI -29.8% to -20.2%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed |
| 12 | H-F3 rho_cap below v5 | 154.5 vs 152.3 (+1.5%, 95% CI -1.1% to +4.2%), Wilcoxon p = 0.91 over 20 seeds, Holm fail: not confirmed | 160.0 vs 159.6 (+0.3%, 95% CI -4.0% to +4.3%), Wilcoxon p = 0.71 over 20 seeds, Holm fail: not confirmed |
| 12 | H-F4 (secondary) where tool A goes stale in only 25% of runs, rho_cap below use_B | 140.5 vs 142.4 (-1.3%, 95% CI -5.9% to +3.7%), p = 0.27: not confirmed | 146.0 vs 142.4 (+2.5%, 95% CI -3.2% to +7.9%), p = 0.86: not confirmed |
| 13 | H-N1a v6 below fixed tool A | 148.6 vs 175.5 (-15.3%, 95% CI -18.6% to -11.5%), Wilcoxon p = 9.5e-06 over 20 seeds, Holm ok: confirmed | 146.8 vs 170.0 (-13.6%, 95% CI -18.0% to -8.8%), Wilcoxon p = 0.00043 over 20 seeds, Holm ok: confirmed |
| 13 | H-N1b v6 below fixed tool B | 148.6 vs 199.3 (-25.4%, 95% CI -29.9% to -20.8%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed | 146.8 vs 187.9 (-21.9%, 95% CI -26.1% to -16.6%), Wilcoxon p = 6.7e-06 over 20 seeds, Holm ok: confirmed |
| 13 | H-N1c v6 below fixed tool C | 148.6 vs 203.2 (-26.9%, 95% CI -31.0% to -22.3%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed | 146.8 vs 222.4 (-34.0%, 95% CI -39.0% to -28.2%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed |
| 13 | H-N2 v6 below never checking | 148.6 vs 149.1 (-0.3%, 95% CI -2.4% to +1.6%), Wilcoxon p = 0.52 over 20 seeds, Holm fail: not confirmed | 146.8 vs 147.4 (-0.4%, 95% CI -2.3% to +1.5%), Wilcoxon p = 0.51 over 20 seeds, Holm fail: not confirmed |
| 13 | H-N3 on any_recover, v6 below v5 | 141.3 vs 141.2 (+0.1%, 95% CI -0.5% to +0.7%), Wilcoxon p = 0.61 over 20 seeds, Holm fail: not confirmed | 143.1 vs 141.9 (+0.9%, 95% CI -0.7% to +2.8%), Wilcoxon p = 0.73 over 20 seeds, Holm fail: not confirmed |
| 14 | H-B1 monitoring region (B +50% or more, A degrades in 50% of runs or fewer) | v6 below fixed B: 152.6 vs 209.9 (-27.3%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed | v6 below fixed B: 153.5 vs 208.6 (-26.4%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed |
| 14 | H-B2 buying region (B +20% or less, A degrades in 75% of runs or more) | fixed B below v6: 148.3 vs 150.0 (-1.2%), Wilcoxon p = 0.077 over 20 seeds, Holm fail: not confirmed | fixed B below v6: 148.9 vs 148.6 (+0.2%), Wilcoxon p = 0.59 over 20 seeds, Holm fail: not confirmed |
| 15 | H-A1 full below nofa | 131.9 vs 134.9 (+2.3%, 95% CI -2.7% to -1.8%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed | 131.5 vs 132.0 (+0.4%, 95% CI -0.7% to -0.1%), Wilcoxon p = 0.0086 over 20 seeds, Holm ok: confirmed |
| 15 | H-A2 full below noxc | 131.9 vs 132.2 (+0.2%, 95% CI -0.5% to +0.1%), Wilcoxon p = 0.0086 over 20 seeds, Holm ok: confirmed | 131.5 vs 132.0 (+0.4%, 95% CI -0.7% to -0.1%), Wilcoxon p = 0.0021 over 20 seeds, Holm ok: confirmed |
| 15 | H-A3 full below noswitch | 131.9 vs 156.1 (+18.3%, 95% CI -16.1% to -14.9%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed | 131.5 vs 154.5 (+17.5%, 95% CI -15.6% to -14.0%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed |
| 15 | H-A4 full below told | 131.9 vs 131.7 (-0.1%, 95% CI -0.2% to +0.4%), Wilcoxon p = 0.92 over 20 seeds, Holm fail: not confirmed | 131.5 vs 131.3 (-0.1%, 95% CI -0.1% to +0.4%), Wilcoxon p = 0.68 over 20 seeds, Holm fail: not confirmed |
| 15 | H-A5 full below nowindow | 131.9 vs 135.8 (+3.0%, 95% CI -3.3% to -2.5%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed | 131.5 vs 134.4 (+2.2%, 95% CI -3.0% to -1.1%), Wilcoxon p = 0.00035 over 20 seeds, Holm ok: confirmed |
| 16 | H-R1 rho_cap below fixed (wrong, constant 0.5) | 145.5 vs 150.4 (-3.2%, 95% CI -4.0% to -2.5%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed | 145.8 vs 152.5 (-4.4%, 95% CI -5.2% to -3.6%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok: confirmed |
| 16 | H-R2 rho_cap within 5% of told (oracle) | 145.5 vs 147.4 (-1.2%, 95% CI upper -0.4%): confirmed | 145.8 vs 146.3 (-0.4%, 95% CI upper +0.6%): confirmed |
