"""How sure the break-even premiums of the detectability test are (experiment 18, Table 6, Section VII-A2).

The break-even premium is the extra price of the reliable tool B above which the rule is cheaper than buying B, when
tool A always degrades. It is read off the mean losses of the 20 seeds, as in the report of the test: the ratio of the
rule's mean loss to the mean loss of buying B, with a straight line between the tested premiums. This script resamples
the 20 seeds with replacement (20,000 times). Every setting uses the same seeds, so each resample gives one value for
every setting and a paired difference between any two of them. No simulation is run.

Writes results/break_even_intervals.json.  Run from the repository root:  python tools/break_even_intervals.py
(a few seconds)
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
import numpy as np  # noqa: E402

SAVED = "results/detect_confirm_20261120-230307/rows.json"
PREMIUMS, LEAKS, SEEDS = (10, 20, 35, 50, 100), (1.0, 3.0), tuple(range(9200, 9220))
SETTINGS = [(d, rho) for rho in (0.5, 0.0) for d in ("high", "mid", "low")]         # rho: share of loud failures
PAIRS = [(("low", 0.5), ("high", 0.5), "weak checker instead of a good one, with loud failures"),
         (("high", 0.0), ("high", 0.5), "no loud failures instead of half of them, good checker"),
         (("high", 0.0), ("low", 0.5), "no loud failures (good checker) against a weak checker (with loud failures)"),
         (("low", 0.0), ("high", 0.0), "weak checker instead of a good one, without loud failures")]
B = 20000


def crossing(gap):
    """The premium at which the relative gap (rule against buying B) falls to zero, None if it never does."""
    for i in range(len(PREMIUMS) - 1):
        if gap[i] > 0 >= gap[i + 1]:
            return PREMIUMS[i] + (PREMIUMS[i + 1] - PREMIUMS[i]) * gap[i] / (gap[i] - gap[i + 1])
    return None


def main():
    loss = {(r["strategy"], r["det"], r["rho"], r["premium"], r["leak_mult"], r["seed"]): r["loss"]
            for r in json.load(open(SAVED)) if r["p_deg"] == 100}
    table = {(k, d, rho): np.array([[np.mean([loss[k, d, rho, p, lm, s] for lm in LEAKS]) for p in PREMIUMS] for s in SEEDS])
             for k in ("v6", "fix_B") for d, rho in SETTINGS}

    def premium(setting, seeds=slice(None)):
        return crossing(table[("v6",) + setting][seeds].mean(0) / table[("fix_B",) + setting][seeds].mean(0) - 1)

    draws = np.random.default_rng(20261224).integers(0, len(SEEDS), (B, len(SEEDS)))
    boot, out = {}, dict(resamples=B, settings=[], paired_differences=[])
    for st in SETTINGS:
        x = [premium(st, i) for i in draws]
        boot[st] = np.array([100.0 if v is None else v for v in x])          # still above zero at the largest tested premium
        lo, hi = np.percentile(boot[st], [2.5, 97.5])
        out["settings"].append(dict(detectability=st[0], rho=st[1], break_even=round(float(premium(st)), 1),
                                    ci95=[round(float(lo), 1), round(float(hi), 1)],
                                    resamples_above_the_grid=sum(v is None for v in x)))
    for a, b, what in PAIRS:
        d = boot[a] - boot[b]
        lo, hi = np.percentile(d, [2.5, 97.5])
        out["paired_differences"].append(dict(first=list(a), second=list(b), meaning=what,
                                              difference=round(float(premium(a) - premium(b)), 1),
                                              ci95=[round(float(lo), 1), round(float(hi), 1)]))
    for r in out["settings"] + out["paired_differences"]:
        print(r)
    json.dump(out, open("results/break_even_intervals.json", "w", newline="\n"), indent=1)


if __name__ == "__main__":
    main()
