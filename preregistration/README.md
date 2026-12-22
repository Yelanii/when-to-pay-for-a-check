# Pre-registrations

Each file is the plan of one confirmatory experiment: its hypotheses, conditions, seeds, metrics and analysis. Every
file was written **before** its confirmatory run. The public commit history starts on 12 November 2026. It shows this
order for every reported experiment except experiment 1 ([docs/PREREG_TIMELINE.md](../docs/PREREG_TIMELINE.md)). It cannot
show it for the runs made before that date: experiment 1, the first runs of 13 of the 14 repeated experiments, and the
earlier stages listed at the end.

The files are kept exactly as they were written, including their dates, because they are the record that each plan
came before its run. Notes added later inside a file (amendments and run records) are marked as such. The commands
in these files give the scripts' location at the time they were written; the experiment scripts are now in
`experiments/` (see [docs/REPRODUCING.md](../docs/REPRODUCING.md)).

## Reported in the paper

| File | Experiment |
|---|---|
| `PREREGISTRATION_persistence.md` | Repeated false alarms of real checkers in the GSM8K agent (part E3). Parts E1 and E2, a simulation test with an earlier version of the rule and baselines from the literature, are not counted among the 35 experiments: four of their eight hypotheses were confirmed |
| `PREREGISTRATION_netpv.md` | Corrected check criterion (net protection value) against the earlier criterion |
| `PREREGISTRATION_corrected_suite.md` | Re-run, with the corrected criterion and fresh seeds, of every confirmatory experiment that involves the rule. The designs and hypotheses are those of the original plans listed below |
| `PREREGISTRATION_realtools.md` | Study R (the corrected rule with real checkers in the GSM8K agent) and Study M (cross-check assumptions on real tools) |
| `PREREGISTRATION_assumptions_ext.md` | Study M2 (cross-check assumptions on 300 further GSM8K problems) |
| `PREREGISTRATION_family.md` | Study F (model family or accuracy of the second tool) |
| `PREREGISTRATION_dvsym.md` | Decision-value symmetry |
| `PREREGISTRATION_detect.md` | Detectability and the boundary between monitoring and buying |
| `PREREGISTRATION_D1.md` | Live model-backed tools with natural degradation |
| `PREREGISTRATION_exactline.md` | Exact step cost in the switch line |
| `PREREGISTRATION_d1cal.md` | Live tools, with a labeled calibration as the checker prior |
| `PREREGISTRATION_priorfix.md` | Why the learned false-alarm rate is biased (shrinkage to the prior), and a corrected prior: simulator, live tools and CostBench |
| `PREREGISTRATION_d1power.md` | Live tools on 200 seeds, with the sample size set by a power analysis |
| `PREREGISTRATION_drift.md` | Gradual decline, and a checker whose error rates change during a run |
| `PREREGISTRATION_core2x.md` | The published baselines given the rule's cross-check |
| `PREREGISTRATION_persist_larger.md` | Whether larger local checkers (Llama 3.1 8B, Phi-4 Mini) repeat their false alarms |
| `PREREGISTRATION_persist_api.md` | Whether an API-served 120B checker (gpt-oss-120b on Groq's free plan) repeats its false alarms. The free daily limit stopped the run at 1,088 of 1,104 asks with no false alarm, so its hypothesis could not be tested; it is reported but not counted among the 35 experiments |
| `PREREGISTRATION_persist_changed.md` | Whether a false alarm carries over to a different correct answer to the same problem (Llama 3.1 8B, saved verdicts) |
| `PREREGISTRATION_persist_freshqa_api.md` | Whether gpt-oss-120b repeats its false alarms on FreshQA answers |
| `PREREGISTRATION_freshqa_api.md` | The FreshQA test of the rule repeated with gpt-oss-120b as the checker |
| `PREREGISTRATION_changed_checkers.md` | Study C: whether three more checkers re-flag a different correct answer to the same problem |

Original plans of the experiments re-run by the corrected suite. The first results had been seen before the second runs,
and [docs/REPEATED_EXPERIMENTS.md](../docs/REPEATED_EXPERIMENTS.md) shows both:

| File | Experiment |
|---|---|
| `PREREGISTRATION_v5.md` | Label-free rule, distance to the Bayes-optimal policy (part B) and unreliable comparisons (part C) |
| `PREREGISTRATION_core2.md` | Baselines adapted from published methods |
| `PREREGISTRATION_costbench_v5.md`, `PREREGISTRATION_costbench_v5_part2.md` | CostBench with checks at 15% and 5% of a tool call |
| `PREREGISTRATION_fr11_realcheckers.md` | CostBench with the error rates of real checkers |
| `PREREGISTRATION_robustness.md` | Robustness to broken cross-check assumptions (A1 and A3) |
| `PREREGISTRATION_freshqa.md` | FreshQA with two real judge families |
| `PREREGISTRATION_anytool.md` | Any tool can degrade |
| `PREREGISTRATION_boundary.md` | Monitoring against buying the better tool |
| `PREREGISTRATION_ablation_v51.md` | Ablation of the rule's ingredients |
| `PREREGISTRATION_rho.md` | Learning the share of loud failures (rho) |

## Earlier stages of the project

These seven plans tested earlier versions of the rule (v2 to v4) and of the agent. Their results are in `results/` and
are superseded by the experiments above. They are not counted among the 35 experiments and are kept for completeness.

| File | Experiment |
|---|---|
| `PREREGISTRATION_confirm_leak.md`, `PREREGISTRATION_confirm_always.md` | Rule v2 against CUSUM and against always checking |
| `PREREGISTRATION_v2.md` | Revised rule v2 |
| `PREREGISTRATION_costbench.md` | First evaluation on CostBench tasks |
| `PREREGISTRATION_selfcal.md` | False reassurance and the self-calibrating rule v3 |
| `PREREGISTRATION_falsealarm.md` | Checker false alarms and rule v4 |
| `PREREGISTRATION_realagent.md` | First test with a real model as the agent |
