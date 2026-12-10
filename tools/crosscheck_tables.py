"""What happens after a flag on real tools: Study M (problems 1-200) and M2 (201-500), saved answers only.

For each pair (flagged tool X, alternative Y) and each study, among X's answers that were not loud and that the
checker (Llama 3.1 8B) flagged, it counts how Y's answer relates to X's: Y loud; agree (both right or both wrong);
disagree with only X right, only Y right, or both wrong. It then compares, on the same flagged steps, the share of
correct final answers under four ways of handling a flag:
  keep   : keep X's answer (what never checking does);
  retry  : ask X again; at temperature 0 the same answer comes back and is flagged again, so the step fails;
  take Y : always use Y's answer (X's if Y is loud);
  cross  : the cross-check: keep X if they agree, use Y if they disagree, retry (here: keep X) if Y is loud.
At temperature 0, cross and take Y give the same final answer on every step (when the answers agree they are equal);
the cross-check differs in what it learns: an agreement is a label for a false alarm.
Intervals: 95% bootstrap over problems (each problem has one step per tool). Writes results/crosscheck_tables.json.
Run:  python tools/crosscheck_tables.py
"""
import json
import numpy as np

rng = np.random.default_rng(20261209)
M = json.load(open("results/assumptions_confirm_20261118-131727/rows.json"))["part1"]
M2 = json.load(open("results/assumptions_ext_confirm_20261119-234258/rows.json"))["new"]
PAIRS = [("qwen1.5b", "phi4"), ("qwen3b", "phi4"), ("qwen1.5b", "qwen3b")]


def classify(r, x, y):
    X, Y = r[x], r[y]
    if X["loud"] or not X.get("flag"):
        return None
    if Y["loud"]:
        return "Y loud"
    if X["value"] == Y["value"]:
        return "agree, both right" if X["correct"] else "agree, both wrong"
    if X["correct"]:
        return "disagree, only X right"
    return "disagree, only Y right" if Y["correct"] else "disagree, both wrong"


def outcomes(r, x, y):
    X, Y = r[x], r[y]
    return dict(keep=X["correct"], retry=False, takeY=(X["correct"] if Y["loud"] else Y["correct"]),
                cross=(X["correct"] if Y["loud"] else Y["correct"]))


def boot(vals):
    v = np.asarray(vals, float)
    b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(2000)]
    return [round(float(v.mean()), 3), round(float(np.percentile(b, 2.5)), 3), round(float(np.percentile(b, 97.5)), 3)]


out = []
for study, rows in (("M (1-200)", M), ("M2 (201-500)", M2), ("pooled", M + M2)):
    for x, y in PAIRS:
        flagged = [r for r in rows if classify(r, x, y)]
        cats = {}
        for r in flagged:
            c = classify(r, x, y); cats[c] = cats.get(c, 0) + 1
        dis = [r for r in flagged if classify(r, x, y).startswith("disagree")]
        net = [int(r[y]["correct"]) - int(r[x]["correct"]) for r in dis]
        o = [outcomes(r, x, y) for r in flagged]
        gain = [int(a["cross"]) - int(a["keep"]) for a in o]
        out.append(dict(study=study, pair=f"{x} -> {y}", flagged=len(flagged), categories=cats,
                        disagreements=len(dis), net_benefit_on_disagreement=boot(net) if dis else None,
                        correct_share={k: round(float(np.mean([a[k] for a in o])), 3) for k in ("keep", "retry", "takeY", "cross")},
                        cross_minus_keep=boot(gain) if gain else None))
json.dump(out, open("results/crosscheck_tables.json", "w"), indent=1)
for d in out:
    print(json.dumps(d))
