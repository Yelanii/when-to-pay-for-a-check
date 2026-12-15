"""Correction for multiple testing across all experiments (not pre-registered).

Each pre-registered experiment is its own family, with Holm's correction inside it. This script asks what happens
if Holm's correction is applied instead to every hypothesis tested by a p-value, in all experiments together.

It reads the experiment list in docs/EXPERIMENTS.md and every saved report it names, collects each hypothesis with its
verdict and p-value, and prints:
  - the number of hypotheses and confirmations (should match EXPERIMENTS.md: 104 and 76);
  - how many were decided by a p-value and how many by a confidence interval or threshold;
  - how many of the confirmations decided by a p-value stay confirmed under one Holm correction across all of them.

Run from the repository root:  python tools/global_holm.py
The assumption checks of Studies M and M2 (experiments 33 and 34) are not hypotheses and are skipped.
"""
import json
import os
import re

from scipy.stats import fisher_exact

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
VERDICT = re.compile(r"->\s*\**\s*(NOT CONFIRMED|CONFIRMED|NOT MET|MET|NOT ESTIMABLE)")
PVAL = re.compile(r"\bp\s*(?:=|<)\s*([0-9.]+(?:e-?[0-9]+)?)")
SKIP = {33, 34}


def experiments():
    for line in open(os.path.join(ROOT, "docs", "EXPERIMENTS.md"), encoding="utf-8"):
        if re.match(r"\| \d+ \|", line):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            yield int(c[0]), c[5], [p.strip().strip("`") for p in c[7].split(",")]


def fisher_greater(a, n1, b, n2):
    return fisher_exact([[a, n1 - a], [b, n2 - b]], alternative="greater")[1]


def from_json(n, path):
    """Hypotheses whose results are saved as JSON rather than a report."""
    d = json.load(open(path, encoding="utf-8"))
    name = os.path.basename(path)
    if name.startswith("repeat_"):  # experiment 28: re-flag after a flag vs flag after none, one-sided Fisher
        t = d["by_temperature"]["0.7"]
        p = fisher_greater(t["reflags"], t["pairs_after_flag"], t["flags_after_no_flag"], t["pairs_after_no_flag"])
        return [("CONFIRMED" if p < 0.05 else "NOT CONFIRMED", p, name)]
    if name.startswith("persist_changed"):  # experiment 30
        verdict = "CONFIRMED" if str(d["H_C1"]).lower() == "confirmed" else "NOT CONFIRMED"
        return [(verdict, d["pooled"]["fisher_p_one_sided"], name)]
    if name.startswith("freshqa_repeat"):  # experiment 31
        p = d["summary"]["fisher_p_one_sided"]
        return [("CONFIRMED" if p < 0.05 else "NOT CONFIRMED", p, name)]
    raise ValueError(f"no rule for {name}")


def collect():
    hyps = []
    for n, kind, saved in experiments():
        if n in SKIP:
            continue
        for s in saved:
            path = os.path.join(RES, s)
            if os.path.isdir(path):
                for line in open(os.path.join(path, "report.md"), encoding="utf-8"):
                    m = VERDICT.search(line)
                    if m and line.lstrip().startswith("-"):
                        ps = PVAL.findall(line)
                        hyps.append(dict(exp=n, kind=kind, verdict=m.group(1),
                                         p=float(ps[-1]) if ps else None, text=line.strip()))
                        if m.group(1) == "NOT ESTIMABLE":  # one line covers both hypotheses of that checker
                            hyps.append(dict(hyps[-1]))
            else:
                for verdict, p, text in from_json(n, path):
                    hyps.append(dict(exp=n, kind=kind, verdict=verdict, p=p, text=text))
    return hyps


def holm(pvals, alpha=0.05):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    keep = [False] * len(pvals)
    for rank, i in enumerate(order):
        if pvals[i] > alpha / (len(pvals) - rank):
            break
        keep[i] = True
    return keep


def main():
    hyps = collect()
    ok = lambda h: h["verdict"] in ("CONFIRMED", "MET")
    print(f"hypotheses: {len(hyps)}, confirmed: {sum(map(ok, hyps))}")
    tested = [h for h in hyps if h["p"] is not None]
    other = [h for h in hyps if h["p"] is None and h["verdict"] != "NOT ESTIMABLE"]
    keep = holm([h["p"] for h in tested])
    print(f"decided by a p-value: {len(tested)} ({sum(map(ok, tested))} confirmed)")
    print(f"decided by a confidence interval or threshold: {len(other)} ({sum(map(ok, other))} confirmed, unadjusted)")
    kept = sum(ok(h) and k for h, k in zip(tested, keep))
    print(f"confirmations by p-value that stand under one Holm correction across all {len(tested)}: "
          f"{kept} of {sum(map(ok, tested))}")
    for h, k in zip(tested, keep):
        if ok(h) and not k:
            print(f"  no longer confirmed: experiment {h['exp']} ({h['kind']}), p = {h['p']:.2g}: {h['text'][:110]}")
    for kind in ("core", "follow-up"):
        sub = [(h, k) for h, k in zip(tested, keep)] + [(h, True) for h in other]
        sub = [(h, k) for h, k in sub if h["kind"] == kind]
        print(f"{kind}: {sum(ok(h) for h, _ in sub)} confirmed, {sum(ok(h) and k for h, k in sub)} after the correction")


if __name__ == "__main__":
    main()
