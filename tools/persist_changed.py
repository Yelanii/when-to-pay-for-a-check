"""Does a checker repeat a false alarm when the correct answer changes? (PREREGISTRATION_persist_changed.md)

Uses verdicts already collected (no model is called): Llama 3.1 8B judging worked GSM8K solutions from different
solvers. Two correct solutions to one problem show the checker the same problem with a different correct answer.

Usage:  python tools/persist_changed.py            # the pre-registered analysis
        python tools/persist_changed.py --dry      # code check only: verdicts shuffled at random, no real result
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse, json, math, os, time
import numpy as np
from scipy.stats import fisher_exact

STUDY_M = os.path.join("results", "assumptions_confirm_20261118-131727", "rows.json")
D1 = os.path.join("data", "processed", "d1_table.json")


def load():
    """Per problem: the verdicts (True = flagged) on its counted solutions, and the data set it came from."""
    probs = []
    for r in json.load(open(STUDY_M))["part1"]:                      # problems 1-200
        v = [r[k]["flag"] for k in ("qwen1.5b", "qwen3b")
             if k in r and r[k].get("correct") and not r[k].get("loud") and r[k].get("flag") is not None]
        probs.append(("study_m", v))
    t = json.load(open(D1))                                          # problems 201-500
    for i in range(len(t["truth"])):
        v = [t["out"][k][i]["flag"] for k in ("A_before", "A_after", "B")
             if t["out"][k][i]["correct"] and not t["out"][k][i]["loud"] and t["out"][k][i]["flag"] is not None]
        probs.append(("live_tools", v))
    return probs


def pair_counts(probs):
    ff = f = nf = n = 0
    for _, v in probs:
        for a in range(len(v)):
            for b in range(len(v)):
                if a == b:
                    continue
                if v[a]:
                    f += 1; ff += v[b]
                else:
                    n += 1; nf += v[b]
    return ff, f, nf, n


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 3), round(c + h, 3))


def summarize(probs, boot=10000):
    ff, f, nf, n = pair_counts(probs)
    sols = [x for _, v in probs for x in v]
    fa_with_other = sum(sum(v) for _, v in probs if len(v) >= 2)
    multi = [v for _, v in probs if len(v) >= 2 and any(v)]
    out = dict(problems=len(probs), counted_solutions=len(sols), false_alarms=int(sum(sols)),
               false_alarm_rate=round(sum(sols) / len(sols), 4) if sols else None,
               false_alarms_with_other_solution=int(fa_with_other),
               pairs_after_flag=f, reflag_after_flag=ff, pairs_after_no_flag=n, flag_after_no_flag=nf,
               reflag_rate=round(ff / f, 4) if f else None, reflag_wilson95=wilson(ff, f),
               flag_rate_after_no_flag=round(nf / n, 4) if n else None, no_flag_wilson95=wilson(nf, n),
               problems_with_fa_and_2plus=len(multi),
               share_all_flagged=round(sum(all(v) for v in multi) / len(multi), 4) if multi else None)
    if f and n:
        out["fisher_p_one_sided"] = float(fisher_exact([[ff, f - ff], [nf, n - nf]], alternative="greater")[1])
        r = np.random.default_rng(0)
        idx = np.arange(len(probs)); diffs = []
        for _ in range(boot):
            ff2, f2, nf2, n2 = pair_counts([probs[i] for i in r.choice(idx, len(idx))])
            if f2 and n2:
                diffs.append(ff2 / f2 - nf2 / n2)
        out["difference"] = round(ff / f - nf / n, 4)
        out["difference_boot95"] = [round(float(np.percentile(diffs, 2.5)), 4), round(float(np.percentile(diffs, 97.5)), 4)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="shuffle verdicts at random to check the code")
    a = ap.parse_args()
    probs = load()
    if a.dry:
        r = np.random.default_rng(123)
        allv = np.array([x for _, v in probs for x in v]); r.shuffle(allv); it = iter(allv.tolist())
        probs = [(s, [bool(next(it)) for _ in v]) for s, v in probs]
    res = {"pooled": summarize(probs)}
    for s in ("study_m", "live_tools"):
        res[s] = summarize([p for p in probs if p[0] == s], boot=2000)
    P = res["pooled"]
    if P["false_alarms_with_other_solution"] < 20:
        res["H_C1"] = "not estimable (fewer than 20 false alarms with another counted solution)"
    else:
        ok = P.get("fisher_p_one_sided", 1) < 0.05 and P["difference_boot95"][0] > 0
        res["H_C1"] = "confirmed" if ok else "not confirmed"
    res["dry_run"] = a.dry
    print(json.dumps(res, indent=1))
    if not a.dry:
        os.makedirs("results", exist_ok=True)
        path = os.path.join("results", f"persist_changed_{time.strftime('%Y%m%d-%H%M%S')}.json")
        json.dump(res, open(path, "w"), indent=1)
        print("Saved", path)


if __name__ == "__main__":
    main()
