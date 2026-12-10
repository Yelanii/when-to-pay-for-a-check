"""Repeated false alarms analysed per answer (item), with item-cluster bootstrap intervals.

Uses only saved verdicts; it makes no model or API calls.
  - Four local checkers on 276 correct GSM8K calculator steps, 8 asks each at temperature 0.7. The verdicts are
    re-read from the saved answer cache in replay mode, in the same order as `realagent repeat`, and the summary is
    checked against the saved result file.
  - gpt-oss-120b on the 576 correct FreshQA answers, 4 asks each at temperature 0.7 (saved per answer).

For each checker it reports: items, false-alarm rate f, re-flag rate after a flag r, flag rate after no flag, with
95% intervals from resampling items (answers), not asks; the re-flag rate at lags 1..k-1 (under serial memory it
should fall with the lag; if the checker simply errs on the same answers it stays flat); and the share of correct
answers flagged on R+1 = 3 asks in a row (what fails a step under check-and-retry with R = 2), against three models:
independent asks f^3, a Markov chain f r^2, and a beta-binomial model of answer-level flag propensity fitted to the
asks.  Writes results/persistence_clusters.json.   Run:  python tools/persistence_clusters.py
"""
import json, os, sys
os.environ["EREPLAN_REPLAY"] = "1"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from scipy import optimize, special
from ereplan import realagent as ra

B = 2000
rng = np.random.default_rng(20261209)


def local_matrix(judge, saved):
    llm = ra.LLM(judge)
    P = json.load(open(os.path.join(ra.OUT, "gsm8k_plans_qwen2.5_1.5b.json")))
    exprs = ra._cal_exprs(P, 300)
    F = np.array([[bool(ra.Judge(llm, "recompute", temperature=0.7, seed=j + 1).says_wrong(e, v, "ok"))
                   for j in range(8)] for e, v in exprs])
    s = json.load(open(saved))["by_temperature"]["0.7"]
    assert len(exprs) == 276 and abs(F.mean() - s["false_alarm_rate"]) < 1e-12, judge
    prev, nxt = F[:, :-1].ravel(), F[:, 1:].ravel()
    assert int(nxt[prev].sum()) == s["reflags"] and int(prev.sum()) == s["pairs_after_flag"], judge
    return F


def stats(F):
    prev, nxt = F[:, :-1].ravel(), F[:, 1:].ravel()
    r = nxt[prev].mean() if prev.any() else np.nan
    g = nxt[~prev].mean() if (~prev).any() else np.nan
    return F.mean(), r, g, r - g


def lag_rates(F):
    k = F.shape[1]
    out = []
    for lag in range(1, k):
        a, b = F[:, :-lag].ravel(), F[:, lag:].ravel()
        out.append(float(b[a].mean()) if a.any() else None)
    return out


def betabin_fit(F):
    n, k = F.shape[0], F.shape[1]
    x = F.sum(axis=1)

    def nll(t):
        al, be = np.exp(t)
        return -np.sum(special.betaln(x + al, k - x + be) - special.betaln(al, be))
    t = optimize.minimize(nll, [np.log(0.5), np.log(3.0)], method="Nelder-Mead").x
    return np.exp(t)


def run_prob(F, m):
    return float(F[:, :m].all(axis=1).mean())


def analyse(name, F, R=2):
    m = R + 1
    f, r, g, d = stats(F)
    al, be = betabin_fit(F)
    pred_bb = float(np.exp(special.betaln(al + m, be) - special.betaln(al, be)))
    boot = []
    for _ in range(B):
        Fb = F[rng.integers(0, F.shape[0], F.shape[0])]
        fb, rb, gb, db = stats(Fb)
        boot.append((fb, rb, gb, db, run_prob(Fb, m)))
    lo, hi = np.nanpercentile(np.array(boot), [2.5, 97.5], axis=0)
    obs = run_prob(F, m)
    res = dict(checker=name, items=int(F.shape[0]), asks=int(F.shape[1]),
               items_flagged_once=int(F.any(axis=1).sum()), items_flagged_every_ask=int(F.all(axis=1).sum()),
               f=f, f_ci=[lo[0], hi[0]], r=r, r_ci=[lo[1], hi[1]], flag_after_no_flag=g, g_ci=[lo[2], hi[2]],
               difference=d, difference_ci=[lo[3], hi[3]], reflag_by_lag=lag_rates(F),
               run_of_3_observed=obs, run_of_3_ci=[lo[4], hi[4]], run_of_3_independent=f ** m,
               run_of_3_markov=f * r ** R, run_of_3_betabinomial=pred_bb, betabinomial_alpha_beta=[al, be],
               implied_pi=(r - f) / (1 - f))
    return {k: (round(v, 4) if isinstance(v, float) else [round(x, 4) if isinstance(x, float) else x for x in v]
                if isinstance(v, list) else v) for k, v in res.items()}


if __name__ == "__main__":
    out = []
    for judge, saved in [("qwen2.5:1.5b", "repeat_qwen2.5_1.5b_20261126-134933.json"),
                         ("qwen2.5:3b", "repeat_qwen2.5_3b_20261126-093207.json"),
                         ("llama3.1:8b", "repeat_llama3.1_8b_20261126-020224.json"),
                         ("phi4-mini", "repeat_phi4-mini_20261126-065520.json")]:
        out.append(analyse(f"{judge} (GSM8K steps)", local_matrix(judge, os.path.join("results", saved))))
    d = json.load(open("results/freshqa_repeat_groq_openai_gpt-oss-120b_20261207-223302.json"))
    F = np.array([it["flags"] for it in d["items"] if it["correct"]], dtype=bool)
    assert F.shape == (576, 4) and F.sum() == d["summary"]["false_alarms"]
    out.append(analyse("gpt-oss-120b (FreshQA answers)", F))
    json.dump(out, open("results/persistence_clusters.json", "w"), indent=1)
    for o in out:
        print(json.dumps(o))
