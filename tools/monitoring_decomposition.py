"""Where the gap between monitoring (the rule) and buying tool B comes from, in the detectability test.

Re-runs the cells of experiments/run_detect.py in which tool A always degrades (p_deg = 100), on the same seeds
(9200-9219), with the runner's cost counters, and checks every loss against the saved rows. For each cell it splits

    gap per task = (rule loss) - (buy-B loss) = C + S + D - saving,

  saving : premium of B times the calls the rule made on A (what monitoring saves on price),
  C      : paid checks plus extra tool calls (cross-checks, retries) beyond the matched horizon,
  S      : switching costs paid,
  D      : wrong-answer and failed-task costs of the rule minus those of buying B (harm while A was degraded).

It also reports the calls on A, the switch delay (calls from the true rate crossing the line to leaving A) and
false switches, with 95% intervals over seeds, and the break-even premium per seed by linear interpolation.
Writes results/monitoring_decomposition.json and docs/MONITORING_DECOMPOSITION.md.
Run:  python tools/monitoring_decomposition.py   (about 10 minutes on 8 cores)
"""
import os, sys, itertools, json, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiments"))
import run_detect as rd            # sets EREPLAN_FMAX and EREPLAN_NETPV exactly as the test did
from multiprocessing import Pool
import numpy as np
from ereplan import runner

SEEDS = tuple(range(9200, 9220))


def job(a):
    key, det, rho, prem, lm, seed = a
    name, params, told = rd.STRATS[key]
    s = rd.make_setting(det, rho, prem, lm, told)
    r = runner.run(name, dict(params), s, "pdrop_0.60@p100", seed)
    n = s.n_tasks
    tool_spend = (r["spend"] - r["switch_spend_per_task"] * n - r["check_spend_per_task"] * n) / n
    return dict(strategy=key, det=det, rho=rho, premium=prem, leak_mult=lm, seed=seed, loss=r["total_loss_fail"],
                tool_spend=tool_spend, check_spend=r["check_spend_per_task"], switch_spend=r["switch_spend_per_task"],
                harm=r["leak_cost_per_task"] + r["fail_cost_per_task"], calls_on_A=r["calls_on_tool"][0] / n,
                calls_total=r["calls_total"] / n, delay=r["switch_delay"], false_switches=r["false_switches_per_1000"],
                price_A=s.tools[0].price, price_B=s.tools[1].price)


def ci(x):
    x = np.asarray(x, float)
    m = x.mean()
    h = 1.96 * x.std(ddof=1) / math.sqrt(len(x)) if len(x) > 1 else 0.0
    return [round(m, 3), round(m - h, 3), round(m + h, 3)]


def main():
    jobs = list(itertools.product(rd.STRATS, rd.DET, rd.RHOS, rd.PREMIUMS, rd.LEAKS, SEEDS))
    with Pool(os.cpu_count() or 2) as pool:
        rows = pool.map(job, jobs, chunksize=4)
    saved = {(r["strategy"], r["det"], r["rho"], r["premium"], r["leak_mult"], r["seed"]): r["loss"]
             for r in json.load(open("results/detect_confirm_20261120-230307/rows.json")) if r["p_deg"] == 100}
    worst = max(abs(saved[(r["strategy"], r["det"], r["rho"], r["premium"], r["leak_mult"], r["seed"])] - r["loss"]) for r in rows)
    assert worst < 1e-9, worst
    by = {(r["strategy"], r["det"], r["rho"], r["premium"], r["leak_mult"], r["seed"]): r for r in rows}
    cells, md = [], []
    for det, rho in itertools.product(rd.DET, rd.RHOS):
        for prem in rd.PREMIUMS:
            comp = {k: [] for k in ("gap", "saving", "C", "S", "D", "calls_on_A", "delay", "false_sw")}
            for lm, sd in itertools.product(rd.LEAKS, SEEDS):
                v, b = by[("v6", det, rho, prem, lm, sd)], by[("fix_B", det, rho, prem, lm, sd)]
                saving = (v["price_B"] - v["price_A"]) * v["calls_on_A"]
                extra_calls = v["tool_spend"] - b["tool_spend"] + saving     # tool spend beyond A-for-B substitution
                comp["gap"].append(v["loss"] - b["loss"]); comp["saving"].append(saving)
                comp["C"].append(v["check_spend"] - b["check_spend"] + extra_calls)
                comp["S"].append(v["switch_spend"] - b["switch_spend"]); comp["D"].append(v["harm"] - b["harm"])
                comp["calls_on_A"].append(v["calls_on_A"]); comp["false_sw"].append(v["false_switches"])
                if not math.isnan(v["delay"]):
                    comp["delay"].append(v["delay"])
            cells.append(dict(det=det, rho=rho, premium=prem, **{k: ci(x) if x else None for k, x in comp.items()}))
    # break-even premium per seed (mean over the two wrong-answer costs), by linear interpolation
    be = {}
    for det, rho in itertools.product(rd.DET, rd.RHOS):
        vals = []
        for sd in SEEDS:
            g = [np.mean([by[("v6", det, rho, p, lm, sd)]["loss"] / by[("fix_B", det, rho, p, lm, sd)]["loss"] - 1
                          for lm in rd.LEAKS]) for p in rd.PREMIUMS]
            x = None
            for (p0, g0), (p1, g1) in zip(zip(rd.PREMIUMS, g), zip(rd.PREMIUMS[1:], g[1:])):
                if g0 >= 0 > g1:
                    x = p0 + (p1 - p0) * g0 / (g0 - g1); break
            vals.append(x)
        found = [v for v in vals if v is not None]
        be[f"{det}|{rho}"] = dict(seeds_with_crossing=len(found), median=float(np.median(found)) if found else None,
                                  q10_q90=[float(np.percentile(found, 10)), float(np.percentile(found, 90))] if found else None,
                                  seeds_rule_always_cheaper=sum(1 for sd, v in zip(SEEDS, vals) if v is None and
                                      by[("v6", det, rho, rd.PREMIUMS[0], 1.0, sd)]["loss"] < by[("fix_B", det, rho, rd.PREMIUMS[0], 1.0, sd)]["loss"]))
    json.dump(dict(cells=cells, break_even=be, replay_max_abs_diff=worst), open("results/monitoring_decomposition.json", "w"), indent=1)
    md += ["# Monitoring against buying: where the gap comes from", "",
           "Built by `tools/monitoring_decomposition.py` from the detectability test (seeds 9200-9219), cells in which tool A "
           f"always degrades. Every loss was re-computed and matched the saved rows (largest difference {worst:.1e}). "
           "Per task, averaged over the two wrong-answer costs; 95% intervals over the 40 seed-and-cost runs.", "",
           "gap = C + S + D - saving. saving: B's premium times calls on A. C: paid checks and extra tool calls "
           "(cross-checks, retries). S: switching costs. D: wrong-answer and failed-task cost of the rule minus that of "
           "buying B. Negative gap: the rule (monitoring) is cheaper.", "",
           "| Checker | rho | B premium | gap | saving | C | S | D | calls on A | switch delay |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for c in cells:
        f = lambda v: f"{v[0]:.1f} [{v[1]:.1f}, {v[2]:.1f}]" if v else "-"
        md.append(f"| {c['det']} | {c['rho']} | +{c['premium']}% | {f(c['gap'])} | {c['saving'][0]:.1f} | {c['C'][0]:.1f} | "
                  f"{c['S'][0]:.2f} | {c['D'][0]:.1f} | {c['calls_on_A'][0]:.2f} | {f(c['delay'])} |")
    md += ["", "Break-even premium per seed (linear interpolation between tested premiums; mean over the two costs):", "",
           "| Checker, rho | seeds with a crossing | median | 10th-90th percentile |", "|---|---|---|---|"]
    for k, v in be.items():
        md.append(f"| {k} | {v['seeds_with_crossing']}/20 | {v['median'] and round(v['median'])}% | "
                  f"{v['q10_q90'] and [round(x) for x in v['q10_q90']]} |")
    open("docs/MONITORING_DECOMPOSITION.md", "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
