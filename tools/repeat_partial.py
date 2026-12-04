"""Summarise a repeat (persistence) run that stopped early, e.g. at a free API's daily limit.

Uses only the answers already saved in the cache: it makes no model or API calls. It asks the same questions
as `python -m ereplan.realagent repeat ...`, in the same order, and stops at the first step that does not have
all K saved answers. The statistics are those of cmd_repeat, over the complete steps only.

Example (same options as the run):
    python tools/repeat_partial.py --model qwen2.5:1.5b --judge-model groq:openai/gpt-oss-120b --cal-n 300 --k 4 --temps 0.7
"""
import argparse, json, os, sys, time
os.environ["EREPLAN_REPLAY"] = "1"                     # answer only from the saved cache
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from ereplan import realagent as ra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen2.5:1.5b")
    ap.add_argument("--judge-model", dest="judge_model", required=True)
    ap.add_argument("--cal-n", dest="cal_n", type=int, default=300)
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--temps", default="0.7")
    a = ap.parse_args()
    llm = ra.LLM(a.judge_model)
    P = json.load(open(os.path.join(ra.OUT, f"gsm8k_plans_{ra._safe(a.model)}.json")))
    exprs = ra._cal_exprs(P, a.cal_n)
    res = dict(planner=a.model, judge_model=a.judge_model, k=a.k, n_expressions_planned=len(exprs),
               note="partial run: statistics over the steps with all K answers saved; no new model calls",
               by_temperature={})
    for T in [float(x) for x in a.temps.split(",")]:
        flags = []
        for e, v in exprs:
            before = llm.misses
            row = [bool(ra.Judge(llm, "recompute", temperature=T, seed=j + 1).says_wrong(e, v, "ok")) for j in range(a.k)]
            if llm.misses > before:                    # this step is not complete in the cache: stop here
                break
            flags.append(row)
        if not flags:
            print(f"T={T}: no complete steps in the cache"); continue
        F = np.array(flags, dtype=bool)
        prev, nxt = F[:, :-1].ravel(), F[:, 1:].ravel()
        res["by_temperature"][str(T)] = dict(
            n_steps_complete=len(flags),
            false_alarm_rate=float(F.mean()),
            reflag_given_flag=float(nxt[prev].mean()) if prev.any() else None,
            flag_given_no_flag=float(nxt[~prev].mean()) if (~prev).any() else None,
            share_flagged_every_time=float(F.all(axis=1).mean()),
            share_flagged_at_least_once=float(F.any(axis=1).mean()),
            pairs_after_flag=int(prev.sum()), reflags=int(nxt[prev].sum()),
            pairs_after_no_flag=int((~prev).sum()), flags_after_no_flag=int(nxt[~prev].sum()))
    os.makedirs("results", exist_ok=True)
    out = os.path.join("results", f"repeat_partial_{ra._safe(a.judge_model)}_{time.strftime('%Y%m%d-%H%M%S')}.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(res, indent=1)); print("Saved to", out)


if __name__ == "__main__":
    main()
