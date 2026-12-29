"""Writes docs/REVISION_ANALYSES.md from the saved outputs of the analyses added in revision (December 2026):
results/persistence_clusters.json (tools/persistence_clusters.py), results/crosscheck_tables.json
(tools/crosscheck_tables.py), results/distinct_steps.json (tools/distinct_steps.py), results/failures_by_cause.json
(tools/failures_by_cause.py), results/gsm8k_failures.json (tools/gsm8k_failures.py), results/break_even_intervals.json
(tools/break_even_intervals.py), results/same_switch_test.json (tools/same_switch_test.py), the live-tool reports and
the agent_live constants. No model is called.
Run:  python tools/revision_report.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ereplan import agent_live as d
from same_switch_test import table as switch_table

L = ["# Analyses added in revision (December 2026)", "",
     "None of these analyses was pre-registered, except the run in section 6; each uses only saved model outputs or "
     "re-runs saved seeds, and each is produced by the script named in its heading. See also `docs/OBSERVATION_MODEL.md`, "
     "`docs/MONITORING_DECOMPOSITION.md` and `docs/PREREG_TIMELINE.md`.", "",
     "## 1. Repeated false alarms per answer (`tools/persistence_clusters.py`)", "",
     "Correct answers only, temperature 0.7, every ask a fresh model call on an identical input. Intervals: 95%, "
     "from 2,000 resamples of answers (not asks). Lags: flag rate k asks after a flag. Run of 3: share of correct "
     "answers flagged on the first three asks, which is what fails a step under check-and-retry with R = 2.", "",
     "| Checker | answers x asks | f [95%] | re-flag r [95%] | flag after no flag | lag 1..k | run of 3 observed [95%] | f^3 | f r^2 | beta-binomial | implied pi |",
     "|---|---|---|---|---|---|---|---|---|---|---|"]
for o in json.load(open("results/persistence_clusters.json")):
    c = lambda v, ci: f"{v:.3f} [{ci[0]:.3f}, {ci[1]:.3f}]"
    L.append(f"| {o['checker']} | {o['items']} x {o['asks']} | {c(o['f'], o['f_ci'])} | {c(o['r'], o['r_ci'])} | "
             f"{c(o['flag_after_no_flag'], o['g_ci'])} | {' / '.join(f'{x:.2f}' for x in o['reflag_by_lag'])} | "
             f"{c(o['run_of_3_observed'], o['run_of_3_ci'])} | {o['run_of_3_independent']:.4f} | {o['run_of_3_markov']:.4f} | "
             f"{o['run_of_3_betabinomial']:.4f} | {o['implied_pi']:.3f} |")
L += ["", "Reading: the re-flag rate does not fall from lag 1 to lag 3, as a memory of the last verdict would make it. At "
      "lags 6 and 7, where few pairs remain, it is somewhat lower. A model in which each answer has its own flag rate "
      "(beta-binomial) predicts the run of three to within 0.01. Persistence here is mainly a checker erring again on the "
      "same answer, not serial memory. The implied pi = "
      "(r - f)/(1 - f) uses the f measured in the same run (matched temperature).", "",
      "Changed correct answer (`results/persist_changed_20261204-221916.json`): 27 false alarms by Llama 3.1 8B "
      "(temperature 0); 20 of them were on problems with at least one other correct solution, giving 31 ordered "
      "pairs; 0 of 31 re-flagged (Wilson upper bound 0.11). One checker, one sample.", "",
      "## 2. What happens after a flag on real tool pairs (`tools/crosscheck_tables.py`)", "",
      "Flagged answers of tool X (not loud) and the alternative Y's answer to the same problem. Correct share: the "
      "share of these steps that end with a correct answer under each way of handling the flag. At temperature 0 "
      "a retry returns the same answer, which is flagged again, so the step fails; cross-check and 'always take Y' "
      "give the same final answer on every step (agreeing answers are equal). Intervals: 95%, resampling problems.", "",
      "| Study | Pair X -> Y | flagged | Y loud | agree, both right | agree, both wrong | disagree, only X right | disagree, only Y right | disagree, both wrong | net gain per disagreement [95%] | correct: keep / retry / cross |",
      "|---|---|---|---|---|---|---|---|---|---|---|"]
for o in json.load(open("results/crosscheck_tables.json")):
    k = o["categories"]; g = o["net_benefit_on_disagreement"]; cs = o["correct_share"]
    L.append(f"| {o['study']} | {o['pair']} | {o['flagged']} | {k.get('Y loud', 0)} | {k.get('agree, both right', 0)} | "
             f"{k.get('agree, both wrong', 0)} | {k.get('disagree, only X right', 0)} | {k.get('disagree, only Y right', 0)} | "
             f"{k.get('disagree, both wrong', 0)} | {g[0]:.2f} [{g[1]:.2f}, {g[2]:.2f}] | {cs['keep']:.3f} / {cs['retry']:.3f} / {cs['cross']:.3f} |")
L += ["", "The pre-registered A2 criterion (alternative right in more than half of flagged disagreements) was met for "
      "both cross-family pairs in both studies and not for the same-family pair (52/90 pooled), although there too the "
      "alternative alone was right far more often than the flagged answer alone (52 against 3).", "",
      "## 3. No leakage from Study M2 into the live-tool test", "",
      f"The live-tool priors and told rates are constants in `ereplan/agent_live.py`: advertised accuracies {d.ADV}, "
      f"told q = 68/151 = {d.TOLD_Q:.3f} and f = 11/239 = {d.TOLD_F:.3f}, rho = {d.RHO}. These are the Study M "
      "(problems 1-200) numbers of `results/assumptions_confirm_20261118-131727/report.md` (q: 36/89 + 32/62; "
      "f: 4/107 + 7/132). No Study M2 number enters the live test, which runs on problems 201-500. The test's "
      "loss weights were chosen from Study M accuracies, and its first pre-registration was committed after the "
      "Study M2 report had been seen; the article discloses this.", "",
      "## 4. Live tools: seed-level and problem-level intervals", "",
      "Seed level: `results/d1power_confirm_20261121-175005/report.md` (200 seeds, pre-registered). Problem level: "
      "`results/live_problems_20261126-144831/report.md` (100 replicates of 300 problems drawn with replacement, "
      "10 seeds each; not pre-registered). The article's Table of the four comparisons copies both.", "",
      "## 5. Cheapest policy by loss weight on the live tools", "",
      "`results/live_weights_20261125-230704/report.md` lists, for 24 settings (L = 50, 100, 200, 400; F = 1, 2, 4 "
      "service prices; B priced 45 or 62), the cheapest and second-cheapest policy and every policy's loss. "
      "Summary: never checking or CUSUM where L <= 100; cross-checking every call (B at 62) or buying B (B at 45) "
      "where L = 200; buying B where L = 400. The rule was cheapest in none.", "",
      "## 6. The gpt-oss-120b arithmetic run", "",
      "`results/repeat_partial_groq_openai_gpt-oss-120b_20261208-142138.json` summarizes a run of gpt-oss-120b on "
      "the 276 arithmetic steps that the free daily limit stopped after 272 steps (1,088 asks, no false alarm). "
      "It was pre-registered (`preregistration/PREREGISTRATION_persist_api.md`), but without a false alarm its "
      "hypothesis could not be tested, so it is not counted among the 35 experiments.", ""]
L += ["## 7. Distinct steps behind the re-flag counts in the GSM8K agent (`tools/distinct_steps.py`)", "",
      "After a false alarm on a correct step, the agent runs the step again and asks the checker again. The counts of "
      "experiment 1 replay saved verdicts on the same 100 problems in every run, so they come from a few dozen distinct "
      "steps. In the last column every saved answer (step and attempt) counts once. The per-answer rates of section 1 "
      "are the better measure.", "",
      "| Checker | temperature | flagged again / rechecks | rate | distinct steps | rate, every saved answer once |",
      "|---|---|---|---|---|---|"]
for o in json.load(open("results/distinct_steps.json")):
    L.append(f"| {o['checker']} | {o['temperature']:g} | {o['flagged_again']:,} / {o['rechecks']:,} | "
             f"{100 * o['flagged_again'] / o['rechecks']:.1f}% | {o['distinct_steps']} | "
             f"{100 * o['flagged_again_of_distinct'] / o['distinct_answers']:.1f}% ({o['distinct_answers']} answers) |")
L += ["", "## 8. Failed tasks on the live tools, by cause (`tools/failures_by_cause.py`)", "",
      "Percent of tasks, over the 200 seeds and four conditions of experiment 25. On these tools a retry returns the "
      "same answer and the same verdict, so a flag that is not cross-checked fails the task. Most failures of the "
      "retrying rule follow correct flags on wrong answers, not false alarms. Cross-checking fails a flagged task only "
      "when the second service fails loudly at every attempt.", "",
      "| Policy | failed | loud answer | correct flag on a wrong answer | false alarm | tasks on service B |",
      "|---|---|---|---|---|---|"]
for o in json.load(open("results/failures_by_cause.json")):
    c = o["percent_of_tasks"]
    L.append(f"| {o['name']} | {o['failed_percent']:.1f}% | {c['loud']:.1f}% | {c['correct flag']:.1f}% | {c['false alarm']:.1f}% | "
             f"{100 * o['tasks_on_b'] / o['tasks']:.0f}% |")
L += ["", "## 9. Failed tasks in the GSM8K agent, by cause (`tools/gsm8k_failures.py`)", "",
      "Percent of tasks in experiment 1, 4,800 tasks per row. A task fails when all three attempts at one of its steps "
      "fail loudly or are flagged. Each failed task is counted under its last answer. All 480 runs were repeated from the "
      "answer cache and matched their saved losses. Always checking and retrying failed mostly on false alarms: 87 to 96% "
      "of its failed tasks ended on one, and 97 to 99% had at least one on the failed step.", "",
      "| Checker | Temperature | Policy | failed | loud answer | correct flag on a wrong answer | false alarm | "
      "failures that ended on a false alarm |",
      "|---|---|---|---|---|---|---|---|"]
for o in json.load(open("results/gsm8k_failures.json")):
    c, n = o["failed_by_last_answer"], o["tasks"]
    L.append(f"| {o['checker']} | {o['temperature']:g} | {o['name']} | {100 * o['failed'] / n:.1f}% | "
             f"{100 * c['loud'] / n:.1f}% | {100 * c['correct flag'] / n:.1f}% | {100 * c['false alarm'] / n:.1f}% | "
             f"{c['false alarm']:,} of {o['failed']:,} ({100 * c['false alarm'] / o['failed']:.0f}%) |")
be = json.load(open("results/break_even_intervals.json"))
rates = {"high": "0.95, 0.15", "mid": "0.85, 0.35", "low": "0.80, 0.55"}
L += ["", "## 10. How sure the break-even premiums are (`tools/break_even_intervals.py`)", "",
      "Experiment 18, tool A always degrades. The break-even premium is the extra price of tool B above which the rule is "
      "cheaper than buying B. It is read off the mean losses of the 20 seeds, with a straight line between the tested "
      "premiums. Intervals: 95%, from 20,000 resamples of the 20 seeds, the same seeds for every setting. They describe "
      "these seeds and this grid. The spread between single seeds is wider and is given in "
      "[MONITORING_DECOMPOSITION.md](MONITORING_DECOMPOSITION.md).", "",
      "| Checker (q, f) | Share of loud failures | Break-even premium | 95% interval |",
      "|---|---|---|---|"]
for o in be["settings"]:
    L.append(f"| {o['detectability']} ({rates[o['detectability']]}) | {o['rho']:g} | +{o['break_even']:.1f}% | "
             f"{o['ci95'][0]:.1f} to {o['ci95'][1]:.1f} |")
L += ["", "| Paired difference on the same seeds | Points | 95% interval |", "|---|---|---|"]
for o in be["paired_differences"]:
    L.append(f"| {o['meaning']} | {o['difference']:.1f} | {o['ci95'][0]:.1f} to {o['ci95'][1]:.1f} |")
L += ["", "Reading: every interval of a difference lies above zero, so the order holds on these seeds: a weaker checker "
      "raises the premium, and losing the loud failures raises it more. In the last setting (low, no loud failures) "
      f"{be['settings'][-1]['resamples_above_the_grid']} of the {be['resamples']:,} resamples had no break-even below the "
      "largest tested premium (+100%) and were counted as 100.", ""]
sst = json.load(open("results/same_switch_test.json"))["tests"]
leave = next(x for x in sst if x["key"] == "freshqa")["never_check_leaves_tool_A"]["all"]
L += ["## 11. The simple baselines with the rule's switch test (`tools/same_switch_test.py`)", "",
      "In every experiment, never check, always check and retry, and cross-check every call switch tools on price per "
      "success alone. They leave out the cost of wrong answers, use the last 30 calls, and look only at the rest of the "
      "current task. The rule's switch line (Section V-B of the article) counts wrong answers, uses the last 60 calls, and "
      "looks up to 50 calls ahead. A gap between the rule and one of these baselines therefore mixes the checks with the "
      "switch test. Here the baselines use the rule's switch line, window, and horizon, on the same seeds and conditions "
      "(on CostBench, the same line and window). The rule and the retrying rules were not rerun. Not pre-registered. "
      "Intervals: 95%, from 10,000 resamples of the seeds. Negative: the rule is cheaper.", "",
      switch_table(sst), "",
      "Break-even premium against buying tool B, for the rule with retesting and for never check with the rule's switch test "
      "(two wrong-answer costs; 95% interval from 20,000 resamples of the seeds; the tested premiums are +10 to +100%):", "",
      "| Test | Runs in which tool A degrades | The rule | Never check with the rule's switch test |", "|---|---|---|---|"]
pct = lambda v: f"{v:.1f}%" if isinstance(v, float) else v + "%"
of = lambda k: next(x for x in sst if x["key"] == k)
for k, name in (("boundary", "Monitoring vs buying, Fig. 3 (8800-8819)"), ("detect", "Detectability, Table 6 (9200-9219), good checker")):
    for o in of(k)["break_even"]:
        w = o["where"]
        cells = [f"{pct(o[c]['break_even_pct'])} [{pct(o[c]['ci95'][0])}, {pct(o[c]['ci95'][1])}]" for c in ("rule", "never_check_rule_switch_test")]
        loud = "" if "rho" not in w else ", half of failures loud" if w["rho"] else ", no failures loud"
        L.append(f"| {name}{loud} | {w['p_deg']}% | {cells[0]} | {cells[1]} |")
L += ["", "Spending against the cost of wrong answers and failed tasks (Section VII-E):", "",
      "| Test | Policy | Loss | Spending | Wrong answers and failed tasks | The rule cuts this by |", "|---|---|---|---|---|---|"]
for k, name in (("sim", "Simulator (8200-8219)"), ("fr11", "CostBench, real-checker rates (8400-8417)")):
    for c, policy in (("rule", "the rule"), ("never_check", "never check"), ("never_check_rule_switch_test", "never check with the rule's switch test")):
        o = of(k)["loss_split"][c]
        L.append(f"| {name} | {policy} | {o['loss']:.1f} | {o['spending']:.1f} | {o['errors']:.1f} | " + (f"{o['rule_cuts_errors_by_pct']:.1f}% |" if c != "rule" else "- |"))
L += ["",
      "Reading: with the same switch test, never checking costs about as much as the rule without retesting on the simulator "
      "(a difference of 0.6% or less) and as the rule on FreshQA (not significant), and 1.0 to 1.8% more on CostBench. The "
      "rule with retesting costs 1.8 to 3.6% more than never checking in the three simulator tests that use it, except where "
      "no failure is loud. On the simulator and on FreshQA, the gain of the rule over never checking in the article therefore "
      "comes from its switch test, not from paid checks. On FreshQA, never checking with this test left tool "
      f"A in {leave['runs_that_left_A']} of {leave['runs']} runs, after a median of {leave['median_timeouts']:.0f} timeouts "
      f"({leave['range_timeouts'][0]} to {leave['range_timeouts'][1]}), whether or not its answers were stale. Paid checks lowered the loss where no failure was loud "
      "(188.3 to 196.1 against 214.9). The break-even premiums of the article (Table 6) are those of the rule. When tool A always "
      "degrades and half of the failures are loud, never checking with this test breaks even much earlier, so paid checks are "
      "not needed there; without loud failures, buying wins at every tested premium. In experiment 1, the rule that assumes independent verdicts costs more than never "
      "checking with both checkers, as Prediction 3 of the article expects. On the live tools the rule's switch test made "
      "all three baselines worse, so the comparisons in the article are the harder ones for the rule there.", ""]
open("docs/REVISION_ANALYSES.md", "w", encoding="utf-8").write("\n".join(L))
print("\n".join(L[:30]))
