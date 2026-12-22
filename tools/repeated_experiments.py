"""Writes docs/REPEATED_EXPERIMENTS.md: the first and the second results of the 14 experiments that were run twice.

Experiments 2 and 4 to 16 of docs/EXPERIMENTS.md repeat earlier runs on fresh seeds, because the check criterion of the
first runs left out the cost of resolving a true catch (preregistration/PREREGISTRATION_netpv.md). The article counts
only the second results. This script reads the verdict on every pre-registered hypothesis from both saved reports and
puts them side by side. No model is called.

Run from the repository root:  python tools/repeated_experiments.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY_START = "20261112-235900"                          # first public commit (docs/PREREG_TIMELINE.md)
# number and name as in docs/EXPERIMENTS.md, kind, seeds and results of the first run, seeds and results of the second
PAIRS = [
    (2, "Label-free rule with real checkers (Study R)", "core",
     "4100-4109", "realagent_v5_20261027-174158", "4300-4309", "realagent_v5_20261119-175229"),
    (4, "Label-free rule", "core",
     "1700-1719", "v5_confirm_20261027-024238", "8200-8219", "v5_confirm_20261117-141451_netpv"),
    (5, "Unreliable comparisons (A3)", "core",
     "1720-1729", "v5_stress_20261027-030335", "8220-8229", "v5_stress_20261117-142756_netpv"),
    (6, "Distance to Bayes-optimal", "core",
     "1820-1839", "bayes_confirm_20261027-030012", "8240-8259", "bayes_confirm_20261117-154016_netpv"),
    (7, "Published methods", "core",
     "2410-2429", "core2_confirm_20261031-213208", "8300-8319", "core2_confirm_20261117-173234_netpv"),
    (8, "CostBench, check at 15%", "core",
     "2000-2017", "costbench_v5_confirm_20261028-162916", "8340-8357", "costbench_v5_confirm_20261117-181237_netpv"),
    (9, "CostBench, check at 5%", "follow-up",
     "2200-2217", "costbench_v5_cheap_20261028-204212", "8360-8377", "costbench_v5_cheap_20261117-182202_netpv"),
    (10, "CostBench, real-checker rates", "core",
     "2800-2817", "fr11_confirm_20261110-202709", "8400-8417", "fr11_confirm_20261117-183020_netpv"),
    (11, "Robustness to A1 and A3", "core",
     "6100-6119", "robustness_confirm_20261115-175519", "8500-8519", "robustness_confirm_20261117-212216_netpv"),
    (12, "FreshQA, two judge families", "core",
     "2700-2719", "freshqa_confirm_20261110-204328", "8600-8619", "freshqa_confirm_20261117-222920_netpv"),
    (13, "Any tool can degrade", "core",
     "5200-5219", "anytool_confirm_20261110-213220", "8700-8719", "anytool_confirm_20261117-225549_netpv"),
    (14, "Monitoring vs. buying", "core",
     "5100-5119", "boundary_confirm_20261110-214056", "8800-8819", "boundary_confirm_20261117-230438_netpv"),
    (15, "Ablation", "core",
     "1800-1819", "ablation_confirm_20261109-202104", "8900-8919", "ablation_confirm_20261118-014709_netpv"),
    (16, "Learning rho", "core",
     "1900-1919", "rho_confirm_20261110-022819", "9000-9019", "rho_confirm_20261118-085301_netpv"),
]
LINE = re.compile(r"^-\s+\**([HR]-[A-Za-z0-9.]+)\**\s+(.*?):\s+(.*?)\s*->\s*\**\s*(NOT CONFIRMED|CONFIRMED|NOT MET|MET)")


def hypotheses(folder):
    """{id: (statement, result, confirmed)} from the hypothesis lines of a saved report."""
    out = {}
    with open(os.path.join(ROOT, "results", folder, "report.md"), encoding="utf-8") as f:
        for line in f:
            m = LINE.match(line.strip())
            if m:
                out[m.group(1)] = (m.group(2), m.group(3), not m.group(4).startswith("NOT"))
    return out


def cell(text):
    return text.replace("**", "").replace("|", "\\|").strip()


def main():
    word = {True: "confirmed", False: "not confirmed"}
    runs, changed, every, n1, n2, n, core, before = [], [], [], 0, 0, 0, 0, 0
    for num, name, kind, s1, d1, s2, d2 in PAIRS:
        a, b = hypotheses(d1), hypotheses(d2)
        assert list(a) == list(b) and a, (num, list(a), list(b))      # the same hypotheses in both reports
        c1, c2 = sum(v[2] for v in a.values()), sum(v[2] for v in b.values())
        n, n1, n2 = n + len(a), n1 + c1, n2 + c2
        core += len(a) * (kind == "core")
        before += re.search(r"\d{8}-\d{6}", d1).group() < HISTORY_START
        runs.append(f"| {num} | {name} | {kind} | {s1}, `{d1}` | {s2}, `{d2}` | {len(a)} | {c1} | {c2} |")
        for h in a:
            row = f"| {num} | {h} {cell(b[h][0])} | {cell(a[h][1])}: {word[a[h][2]]} | {cell(b[h][1])}: {word[b[h][2]]} |"
            every.append(row)
            if a[h][2] != b[h][2]:
                changed.append(row)
    head = ["| # | Hypothesis | First run | Second run |", "|---|---|---|---|"]
    out = ["# The 14 repeated experiments: first and second results", "",
           "Built by `tools/repeated_experiments.py` from the saved reports. No model is called.", "",
           "Experiments 2 and 4 to 16 of [EXPERIMENTS.md](EXPERIMENTS.md) repeat earlier runs. In the first runs, the "
           "rule's check criterion left out the cost of resolving a true catch "
           "([PREREGISTRATION_netpv.md](../preregistration/PREREGISTRATION_netpv.md)). The second runs use the "
           "corrected criterion and fresh seeds, with the same designs and hypotheses "
           "([PREREGISTRATION_corrected_suite.md](../preregistration/PREREGISTRATION_corrected_suite.md), and "
           "[PREREGISTRATION_realtools.md](../preregistration/PREREGISTRATION_realtools.md) for experiment 2). "
           "**The first results had been seen before the second runs. The article counts only the second results.**", "",
           f"Of the same {n} hypotheses ({core} core), the first runs confirmed {n1} and the second runs {n2}.", "",
           "| # | Experiment | Kind | First run: seeds, results | Second run: seeds, results | Hypotheses | Confirmed, first run | Confirmed, second run |",
           "|---|---|---|---|---|---|---|---|", *runs, f"| | **Total** | | | | **{n}** | **{n1}** | **{n2}** |", "",
           f"{before} of the {len(PAIRS)} first runs were made before the public commit history starts (12 November 2026), so "
           "the history does not show the order of plan and run for them. The exception is experiment 11.", "",
           "Before the first run of experiment 2, its analysis was previewed on seeds 4000-4009 with saved answers only "
           "(`realagent_v5_20261027-011947`, 939 answers missing). `PREREGISTRATION_v5.md` reports this preview, and "
           "it is not counted.", "",
           f"## The {len(changed)} verdicts that changed", "", *head, *changed, "",
           "## Every hypothesis", "",
           "Names in the reports: `v5` is the rule (no labels), `v5_told` the same rule told q and f, `v6` the rule with "
           "retesting, `rho_cap` the rule with rho learning, `v4` the retrying rule told q and f, `v4_nocal` the retrying "
           "rule without labels, `v2` an earlier rule, `always_x` cross-checking every call, and `use_B` buying the "
           "reliable tool. `ssv`, `rdecusum` and `glrklucb` are the adapted published methods, and `full`, `nofa`, `noxc`, "
           "`noswitch`, `told` and `nowindow` the ablation variants. In experiment 15 the percentage is the loss of the variant "
           "against the full rule, and the interval that of the full rule against the variant. The plan of the second run of experiment 2 calls R-V1 "
           "and R-V2 R-N1 and R-N2, and decides R-N1 by the test over seeds.", "", *head, *every, ""]
    with open(os.path.join(ROOT, "docs", "REPEATED_EXPERIMENTS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))
    print(f"{n} hypotheses ({core} core): first runs confirmed {n1}, second runs {n2}; {len(changed)} verdicts changed; "
          f"{before} of {len(PAIRS)} first runs before the public history")


if __name__ == "__main__":
    main()
