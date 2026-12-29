"""The simple baselines with the rule's switch test (not pre-registered; Sections VII-A2, VII-C5 and VII-E of the article).

In every experiment, never check, always check and retry, and cross-check every call switch tools on a simple test:
price per success alone (the cost of wrong answers is left out), estimated from the last 30 calls, for the rest of the
current task. The rule switches on the break-even line of Section V-B: it also counts the wrong answers a tool lets
through, uses the last 60 calls, and looks up to 50 calls ahead. A gap between the rule and one of these baselines
therefore mixes two things, the checks and the switch test. This script separates them: it gives the three baselines
the rule's switch test and runs them again on the seeds and conditions of the saved experiments. No model is called.

For each experiment it first repeats saved runs of the original baselines (12 of each, or all of them on CostBench and
in the GSM8K agent) and stops if one of them differs.
It also gives, for never check with the rule's switch test, the break-even premium against buying tool B, the split of
the loss into spending and errors, and the share of failed tasks for Fig. 4(a).
Writes results/same_switch_test.json and prints the table of docs/REVISION_ANALYSES.md, section 11.

Run from the repository root:
    python tools/same_switch_test.py                      # all experiments (about 20 minutes on 2 cores)
    python tools/same_switch_test.py --only sim freshqa   # some of them (the JSON file is not written)
The CostBench rows need data/processed/costbench_routes.json (docs/REPRODUCING.md, step 0) and are skipped without it.
"""
import argparse, itertools, json, os, random, subprocess, sys, tempfile
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
for p in (ROOT, os.path.join(ROOT, "experiments")):
    if p not in sys.path:
        sys.path.insert(0, p)
import numpy as np
import reproduce_paper as rp                       # finds the saved results and reruns a saved run

NAMES = {"never": "never check", "always": "always check and retry", "always_x": "cross-check every call"}
RULE = {"anytool": "v6", "boundary": "v6", "detect": "v6", "freshqa": "rho_cap", "fqapi": "rho_cap", "d1power": "v5_cal"}
KEYS = ("sim", "core2", "anytool", "boundary", "drift", "detect", "cb15", "cb5", "fr11", "freshqa", "fqapi", "d1power")
AGENT = {"agent1": "realagent_persist_20261025-004642", "agent2": "realagent_v5_20261119-175229"}
NEW = "+line"                                      # suffix of a baseline that uses the rule's switch test


# --------------------------------------------------------------------------- the three baselines with the rule's line
def variants():
    from ereplan.crosscheck import AlwaysCrossCheck
    from ereplan.strategies import CheckAlways, LeakAwareRule, NeverCheck, REGISTRY
    params = dict(window=60, horizon_mode="session", session_cap=50)
    out = {}
    for key, base in (("never", NeverCheck), ("always", CheckAlways), ("always_x", AlwaysCrossCheck)):
        cls = type(base.__name__ + "RuleLine", (base,), dict(name=base.name + NEW, line=LeakAwareRule.line))
        REGISTRY[cls.name] = cls
        out[key + NEW] = (cls.name, params, "true")
    return out


def register(key):
    """Add the three variants to the strategy table of the experiment's own code."""
    V = variants()
    if key in ("cb15", "cb5", "fr11"):             # CostBench has its own small agents
        from ereplan import costbench_v5 as cb
        from ereplan.costbench_exp import Always, Never
        never = type("NeverRuleLine", (Never,), dict(window=60, leak_aware=True))
        always = type("AlwaysRuleLine", (Always,), dict(window=60, leak_aware=True))
        cb.STRATS = {**{k: cb.STRATS[k] for k in NAMES}, "never" + NEW: lambda w, s: cb._Old(never(w, s)),
                     "always" + NEW: lambda w, s: cb._Old(always(w, s)), "always_x" + NEW: lambda w, s: cb.AlwaysX(always(w, s))}
    elif key == "core2":
        from ereplan import core2_exp
        table = {**core2_exp.strategies(), **V}
        core2_exp.strategies = lambda: table
    elif key in ("freshqa", "fqapi"):
        import run_freshqa_confirm as m; m.STRATS.update(V)
    elif key == "d1power":
        import run_d1power as m; m.d.STRATS.update(V)
    elif key in ("anytool", "boundary", "detect"):
        m = __import__("run_" + key); m.STRATS.update(V)
    else:                                          # sim, drift
        from ereplan import v5_exp; v5_exp.STRATS.update(V)


# --------------------------------------------------------------------------- one experiment, in its own process
_REDO = None


def _start(key):
    global _REDO
    register(key)
    _REDO = rp._replayer(key)


def _run(row):
    return _REDO(row)


def _run_costbench(row):
    """One CostBench condition returns every policy at once."""
    from ereplan import costbench_v5 as cb
    if "profile" in row:
        import run_fr11 as m
        return m.job((row["profile"], row["drop"], row["leak_mult"], row["gap"], row["check_frac"], row["seed"]))
    c = (row["drop"], row["q"], row["f"], row["pi"], row["leak_mult"], row["gap"], row["seed"])
    return cb._job(c + ((row["check_frac"],) if row.get("check_frac") is not None else ()))


def saved_rows(key):
    rows = json.load(open(os.path.join(rp._folder(*rp.SPECS[key][1:3]), "rows.json")))
    return rows["rows"] if isinstance(rows, dict) else rows


def experiment(key, procs):
    rows = saved_rows(key)
    same = lambda a, b: a["loss"] == b["loss"]
    with Pool(procs, initializer=_start, initargs=(key,)) as pool:
        if key in ("cb15", "cb5", "fr11"):
            new = [r for rs in pool.map(_run_costbench, [r for r in rows if r["strategy"] == "never"], chunksize=8) for r in rs]
            cond = [k for k in ("strategy", "profile", "drop", "q", "f", "pi", "leak_mult", "gap", "check_frac", "seed") if k in new[0]]
            ident = lambda r: tuple(r[k] for k in cond)
            old = {ident(r): r for r in rows}
            checked = [same(r, old[ident(r)]) for r in new if ident(r) in old]
            new = [r for r in new if r["strategy"].endswith(NEW)]
        else:
            base = [k for k in NAMES if any(r["strategy"] == k for r in rows)]
            sample = [r for k in base or ["fix_B"] for r in random.Random(0).sample([r for r in rows if r["strategy"] == k], 12)]
            checked = [same(a, b) for a, b in zip(pool.map(_run, sample), sample)]
            jobs = [dict(r, strategy=r["strategy"] + NEW) for r in rows if r["strategy"] in base]
            if key == "detect":                    # never checking was not part of this test; it does not depend on the checker
                jobs = [dict(r, strategy="never" + NEW) for r in rows if r["strategy"] == "fix_B" and r["det"] == "high"]
            new = pool.map(_run, jobs, chunksize=8)
    if not all(checked):
        sys.exit(f"{key}: {checked.count(False)} of {len(checked)} saved runs were not reproduced")
    return rows + new, len(checked)


def agent(key):
    """GSM8K agent: never checking needs no checker, so no verdict is missing from the saved answers."""
    from ereplan import realagent as ra
    X = json.load(open(os.path.join("results", AGENT[key], "rows.json")))
    rows = [dict(r, loss=r["total_loss"]) for r in X["rows"]]
    tasks = json.load(open(os.path.join(ra.OUT, "gsm8k_plans_qwen2.5_1.5b.json")))["tasks"]
    S = {"never": ra.STRATS["never"], "never" + NEW: variants()["never" + NEW][:2]}
    cond = ("judge_model", "T", "drop", "leak_mult", "seed")
    old = {tuple(r[k] for k in cond): r["loss"] for r in rows if r["strategy"] == "never"}
    new = []
    for c, loss in old.items():
        jm, T, drop, lm, seed = c
        ps = X["setup"][f"{jm}|T={T:g}"]
        q, f = ps.get("q_calibrated", ps.get("q_assumed")), ps.get("f_calibrated", ps.get("f_assumed"))
        judge = ra.Judge(ra.LLM(jm), "recompute") if T == 0 else ra.Judge(ra.LLM(jm), "recompute", temperature=T, seed=1)
        for k in S:
            r = ra.run_one(tasks, judge, k, seed, drop, q, 0.15, lm, f_assumed=f, strats=S)
            if k == "never" and r["total_loss"] != loss:
                sys.exit(f"{key}: a saved run was not reproduced: {c}")
            if k != "never":
                new.append(dict(zip(cond, c), strategy=k, loss=r["total_loss"], seed=seed))
    return rows + new, len(old)


def timeouts_before_leaving(rows):
    """FreshQA: the calls on tool A, and the timeouts among them, that never check with the rule's line sees before it leaves A."""
    import run_freshqa_confirm as m
    from ereplan.strategies import REGISTRY
    name, params, told = variants()["never" + NEW]
    log = []

    class Spy(REGISTRY[name]):
        calls = timeouts = 0
        left = False

        def observe(self, k, checked, failure_seen, kind=None):
            if k == 0 and not self.left:
                self.calls += 1
                self.timeouts += bool(failure_seen)
            super().observe(k, checked, failure_seen, kind)

        def switch_to(self, ctx):
            if ctx["cur"] == 0 and not self.left:
                self.left = True
                log[-1] = (self.calls, self.timeouts)
            return super().switch_to(ctx)

    REGISTRY["never_spy"] = Spy
    m.STRATS["spy"] = ("never_spy", params, told)
    saved = [r for r in rows if r["strategy"] == "never"]
    for r in saved:
        log.append(None)
        m.job(("spy", r["judge"], r["stream"], r["p_stale"], r["b_price"], r["seed"]))
    summary = lambda x: dict(runs=len(x), runs_that_left_A=len([v for v in x if v]), median_calls=float(np.median([v[0] for v in x if v])),
                             median_timeouts=float(np.median([v[1] for v in x if v])),
                             range_timeouts=[min(v[1] for v in x if v), max(v[1] for v in x if v)])
    return dict(all=summary(log), **{f"A goes stale in {s}% of runs": summary([v for v, r in zip(log, saved) if r["p_stale"] == s]) for s in (100, 50, 25)})


# --------------------------------------------------------------------------- summary
def seed_means(rows, strategy, **where):
    by = {}
    for r in rows:
        if r["strategy"] == strategy and all(r[k] == v for k, v in where.items()):
            by.setdefault(r["seed"], []).append(r["loss"])
    return np.array([np.mean(by[s]) for s in sorted(by)])


def compare(rows, rule, base, **where):
    from scipy.stats import wilcoxon
    base_where = {k: v for k, v in where.items() if k != "det"}
    a, b = seed_means(rows, rule, **where), seed_means(rows, base + NEW, **base_where)
    i = np.random.default_rng(0).integers(0, len(a), (10000, len(a)))
    lo, hi = np.percentile(100 * (a[i].mean(1) / b[i].mean(1) - 1), [2.5, 97.5])
    old = seed_means(rows, base, **base_where)
    return dict(policy=base, rule=rule, where=where, seeds=len(a), rule_loss=round(float(a.mean()), 6),
                baseline_loss=round(float(old.mean()), 6) if len(old) else None,
                baseline_loss_rule_switch_test=round(float(b.mean()), 6),
                rule_vs_it_pct=round(float(100 * (a.mean() / b.mean() - 1)), 2), ci95=[round(float(lo), 2), round(float(hi), 2)],
                wilcoxon_two_sided_p=float(f"{wilcoxon(a, b).pvalue:.2g}"), seeds_rule_cheaper=int((a < b).sum()))


PREMIUMS = (10, 20, 35, 50, 100)


def crossing(gap):
    """The premium of tool B at which the gap to buying B falls to zero, with a straight line between the tested premiums
    (as in tools/break_even_intervals.py). 0: already cheaper than buying at +10%. 999: still more expensive at +100%."""
    if gap[0] <= 0:
        return 0.0
    for i in range(len(PREMIUMS) - 1):
        if gap[i] > 0 >= gap[i + 1]:
            return PREMIUMS[i] + (PREMIUMS[i + 1] - PREMIUMS[i]) * gap[i] / (gap[i] - gap[i + 1])
    return 999.0


def break_even(rows, **where):
    """Break-even premium of the rule and of never check with the rule's switch test, 95% interval from 20,000 resamples of the seeds."""
    word = lambda v: "below 10" if v < PREMIUMS[0] else "above 100" if v > PREMIUMS[-1] else round(float(v), 1)
    seeds = sorted({r["seed"] for r in rows})
    draws = np.random.default_rng(20261224).integers(0, len(seeds), (20000, len(seeds)))

    def losses(strategy):
        cell = {}
        for r in rows:
            if r["strategy"] == strategy and all(r[k] == v for k, v in where.items() if k != "det" or strategy != "never" + NEW):
                cell.setdefault((r["seed"], r["premium"]), []).append(r["loss"])
        return np.array([[np.mean(cell[s, p]) for p in PREMIUMS] for s in seeds])

    buy, res = losses("fix_B"), dict(where=where)
    for name, strategy in (("rule", "v6"), ("never_check_rule_switch_test", "never" + NEW)):
        x = losses(strategy)
        lo, hi = np.percentile([crossing(g) for g in x[draws].mean(1) / buy[draws].mean(1) - 1], [2.5, 97.5])
        res[name] = dict(break_even_pct=word(crossing(x.mean(0) / buy.mean(0) - 1)), ci95=[word(lo), word(hi)],
                         loss=[round(float(v), 2) for v in x.mean(0)], buying_B=[round(float(v), 2) for v in buy.mean(0)])
    return res


def loss_split(rows):
    """Spending against the cost of wrong answers and failed tasks (as in tools/loss_breakdown.py)."""
    out = {}
    for name, strategy in (("rule", "v5"), ("never_check", "never"), ("never_check_rule_switch_test", "never" + NEW)):
        R = [r for r in rows if r["strategy"] == strategy]
        loss, spend = np.mean([r["loss"] for r in R]), np.mean([r["spend"] for r in R])
        out[name] = dict(loss=round(float(loss), 6), spending=round(float(spend), 6), errors=round(float(loss - spend), 6))
    for name in ("never_check", "never_check_rule_switch_test"):
        out[name]["rule_cuts_errors_by_pct"] = round(100 * (1 - out["rule"]["errors"] / out[name]["errors"]), 2)
    return out


def child(key, out, procs):
    rows, n = agent(key) if key in AGENT else experiment(key, procs)
    rule = RULE.get(key, "v4_ind" if key == "agent1" else "v5")
    if key == "detect":
        res = [compare(rows, rule, "never", rho=rho, det=det) for rho, det in itertools.product((0.5, 0.0), ("high", "mid", "low"))]
    elif key == "drift":
        res = [compare(rows, rule, b, part=p) for p in "GD" for b in ("never", "always_x")]
    elif key == "agent1":                          # the rule that assumes independent verdicts, by checker (Prediction 3)
        res = [compare(rows, rule, "never", judge_model=j, T=t) for j, t in itertools.product(("qwen2.5:1.5b", "qwen2.5:3b"), (0.0, 0.7))]
    else:
        res = [compare(rows, rule, b) for b in NAMES if any(r["strategy"] == b + NEW for r in rows)]
    title = rp.SPECS[key][0] if key in rp.SPECS else {"agent1": "GSM8K agent, first experiment (4000-4009)", "agent2": "GSM8K agent (4300-4309)"}[key]
    extra = {}
    if key == "freshqa":
        register(key)
        extra["never_check_leaves_tool_A"] = timeouts_before_leaving(rows)
    if key == "boundary":
        extra["break_even"] = [break_even(rows, p_deg=d) for d in (50, 100)]
    if key == "detect":
        extra["break_even"] = [break_even(rows, p_deg=100, rho=rho, det="high") for rho in (0.5, 0.0)]
    if key in ("sim", "fr11"):
        extra["loss_split"] = loss_split(rows)
    if key == "core2":
        extra["failed_tasks_pct"] = {k: round(100 * float(np.mean([r["fail_rate"] for r in rows if r["strategy"] == k])), 1) for k in ("never", "never" + NEW)}
    json.dump(dict(key=key, experiment=title, saved_runs_reproduced=n, comparisons=res, **extra), open(out, "w"))


RULES = {"v5": "no labels", "v6": "with retesting", "rho_cap": "learns rho", "v5_cal": "label-light", "v4_ind": "retries, assumes independent verdicts"}
CHECKERS = {"high": "(0.95, 0.15)", "mid": "(0.85, 0.35)", "low": "(0.80, 0.55)"}


def label(w):
    if "part" in w:
        return ", gradual decline" if w["part"] == "G" else ", checker changes"
    if "det" in w:
        return f", {'half of' if w['rho'] else 'no'} failures loud, checker {CHECKERS[w['det']]}"
    return f", {w['judge_model']}, temperature {w['T']:g}" if "judge_model" in w else ""


def table(tests):
    L = ["| Experiment (seeds) | Baseline | Own switch test (article) | Rule's switch test | The rule | Rule against the baseline with its switch test [95%] | two-sided p | Rule cheaper on |",
         "|---|---|---|---|---|---|---|---|"]
    for t in tests:
        f = lambda x: "-" if x is None else f"{x:.2f}" if t["key"] == "d1power" else f"{x:.1f}"
        for c in t["comparisons"]:
            L.append(f"| {t['experiment']}{label(c['where'])} | {NAMES[c['policy']]} | {f(c['baseline_loss'])} | {f(c['baseline_loss_rule_switch_test'])} | "
                     f"{f(c['rule_loss'])} ({RULES[c['rule']]}) | {c['rule_vs_it_pct']:+.1f}% [{c['ci95'][0]:+.1f}, {c['ci95'][1]:+.1f}] | "
                     f"{c['wilcoxon_two_sided_p']:.2g} | {c['seeds_rule_cheaper']} of {c['seeds']} seeds |")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=None)
    ap.add_argument("--procs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--child", nargs=2, default=None)
    a = ap.parse_args()
    if a.child:
        return child(*a.child, a.procs)
    tests = []
    with tempfile.TemporaryDirectory() as tmp:
        for key in a.only or KEYS + tuple(AGENT):
            if key in rp.COSTBENCH_KEYS and not os.path.exists(rp.COSTBENCH_ROUTES):
                print(f"skipped {key}: needs {rp.COSTBENCH_ROUTES} (docs/REPRODUCING.md, step 0)"); continue
            out = os.path.join(tmp, key + ".json")
            env = dict(os.environ, EREPLAN_NETPV="1", EREPLAN_REPLAY="1", EREPLAN_FMAX=rp.SPECS[key][3] if key in rp.SPECS else "0.5")
            subprocess.run([sys.executable, os.path.abspath(__file__), "--child", key, out, "--procs", str(a.procs)], env=env, check=True)
            tests.append(json.load(open(out)))
            print(f"{key}: {tests[-1]['saved_runs_reproduced']} saved runs reproduced exactly", flush=True)
    if a.only is None and len(tests) == len(KEYS) + len(AGENT):
        json.dump(dict(note="Simple baselines rerun with the rule's switch test, on the seeds and conditions of the saved experiments. "
                            "Not pre-registered. Built by tools/same_switch_test.py.", tests=tests),
                  open(os.path.join("results", "same_switch_test.json"), "w"), indent=1)
    print("\n" + table(tests))


if __name__ == "__main__":
    main()
