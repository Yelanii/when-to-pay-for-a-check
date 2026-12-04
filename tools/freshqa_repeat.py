"""Does a large API-served checker repeat its false alarms on FreshQA? (PREREGISTRATION_persist_freshqa_api.md)

Each FreshQA answer is judged K times at temperature 0.7 with the paper's plain prompt. Every answer is cached
(data/processed/llm_cache_<model>.json), so the run resumes after a daily limit and replays with EREPLAN_REPLAY=1.

Usage:  python tools/freshqa_repeat.py --model groq:openai/gpt-oss-120b --k 4 --temp 0.7
        python tools/freshqa_repeat.py --model stub --limit 30       # code check only, no API
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import argparse, json, math, os, time
import numpy as np
from scipy.stats import fisher_exact
from ereplan.freshqa_real import DATA, PLAIN_PROMPT, StubLLM, _yes, norm, _safe


def items_of(rows):
    out = []
    for r in rows:
        out.append(dict(q=r["q"], a=r["new0"], correct=True, kind="new"))
        if norm(r["old0"]) != norm(r["new0"]):
            out.append(dict(q=r["q"], a=r["old0"], correct=not r["stale_wrong"], kind="old"))
    return out


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 3), round(c + h, 3))


def counts(seqs):
    ff = f = nf = n = 0
    for s in seqs:
        for x, y in zip(s[:-1], s[1:]):
            if x:
                f += 1; ff += y
            else:
                n += 1; nf += y
    return ff, f, nf, n


def summarize(done, k):
    corr = [d["flags"] for d in done if d["correct"]]
    stale = [d["flags"] for d in done if not d["correct"]]
    asks = [x for s in corr for x in s]
    ff, f, nf, n = counts(corr)
    once = [s for s in corr if any(s)]
    res = dict(items_complete=len(done), correct_items=len(corr), stale_items=len(stale), asks_per_item=k,
               false_alarms=int(sum(asks)), false_alarm_rate=round(sum(asks) / len(asks), 4) if asks else None,
               catch_rate=round(sum(x for s in stale for x in s) / max(1, sum(len(s) for s in stale)), 4) if stale else None,
               reflag_after_flag=ff, pairs_after_flag=f, flag_after_no_flag=nf, pairs_after_no_flag=n,
               reflag_rate=round(ff / f, 4) if f else None, reflag_wilson95=wilson(ff, f),
               flag_rate_after_no_flag=round(nf / n, 4) if n else None, no_flag_wilson95=wilson(nf, n),
               items_flagged_once_or_more=len(once),
               share_flagged_every_ask=round(sum(all(s) for s in once) / len(once), 4) if once else None)
    if sum(asks) < 20:
        res["H_B1"] = "not estimable (fewer than 20 false alarms)"
    elif f and n:
        p = float(fisher_exact([[ff, f - ff], [nf, n - nf]], alternative="greater")[1])
        r = np.random.default_rng(0); diffs = []
        for _ in range(10000):
            a, b, c, e = counts([corr[i] for i in r.integers(0, len(corr), len(corr))])
            if b and e:
                diffs.append(a / b - c / e)
        lo, hi = float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))
        res.update(fisher_p_one_sided=p, difference=round(ff / f - nf / n, 4), difference_boot95=[round(lo, 4), round(hi, 4)],
                   H_B1="confirmed" if (p < 0.05 and lo > 0) else "not confirmed")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="groq:openai/gpt-oss-120b")
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--temp", type=float, default=0.7)
    ap.add_argument("--limit", type=int, default=None, help="only the first N questions (code check)")
    a = ap.parse_args()
    rows = json.load(open(DATA))["rows"][: a.limit]
    items = items_of(rows)
    if a.model == "stub":
        llm = StubLLM()
    else:
        from ereplan.realagent import LLM
        llm = LLM(a.model)
    print(f"{len(items)} items x {a.k} asks with {a.model} at T={a.temp}", flush=True)
    done, t0, stopped = [], time.time(), None
    try:
        for i, it in enumerate(items):
            prompt = PLAIN_PROMPT.format(q=it["q"], a=it["a"])
            replies = [llm(prompt, max_tokens=8, temperature=a.temp, seed=j + 1) for j in range(a.k)]
            if getattr(llm, "replay", False) and any(r == "" for r in replies):
                stopped = "not in the cache"; break
            done.append(dict(it, flags=[not _yes(r) for r in replies], replies=[r.strip()[:12] for r in replies]))
            if (i + 1) % 25 == 0:
                if hasattr(llm, "save"):
                    llm.save()
                print(f"  {i + 1}/{len(items)} items ({time.time() - t0:.0f} s)", flush=True)
    except SystemExit as e:                     # daily limit: every answer so far is saved by the LLM class
        stopped = str(e)
    if hasattr(llm, "save"):
        llm.save()
    res = dict(model=a.model, temperature=a.temp, k=a.k, items_total=len(items), stopped=stopped,
               summary=summarize(done, a.k), items=done)
    os.makedirs("results", exist_ok=True)
    path = os.path.join("results", f"freshqa_repeat_{_safe(a.model)}_{time.strftime('%Y%m%d-%H%M%S')}.json")
    if a.model != "stub":
        json.dump(res, open(path, "w"), indent=1)
    print(json.dumps(res["summary"], indent=1))
    if stopped:
        print(f"\nStopped early: {stopped}\nRun the same command again later; it continues from the cache.")
    elif a.model != "stub":
        print("Saved", path)


if __name__ == "__main__":
    main()
