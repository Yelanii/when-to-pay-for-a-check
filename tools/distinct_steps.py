"""How many different steps lie behind the re-flag counts inside the GSM8K agent (experiment 1, Section VII-B1).

After a false alarm on a correct step, the agent runs the step again and asks the checker again. The report counts how
often the checker then flagged it again, for example 2,552 of 2,774 times. The agent works on the same 100 problems in
every run, and at each attempt a checker gives one saved answer per step, so these counts replay the verdicts on the
same steps many times. This script re-runs the 640 saved runs from the answer cache, checks every run against its saved
row, and counts the distinct steps. No model is called.

Writes results/distinct_steps.json.  Run from the repository root:  python tools/distinct_steps.py   (about 2 minutes)
"""
import json
import os
import sys

os.environ["EREPLAN_REPLAY"] = "1"                         # answer only from the saved cache
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from ereplan import realagent as ra  # noqa: E402

SAVED = "results/realagent_persist_20261025-004642/rows.json"


class RecordingJudge(ra.Judge):
    """The same checker. It also notes every correct value it is shown: (step, attempt, flagged)."""
    calls = None

    def says_wrong(self, expr, shown, truth_kind, attempt=0):
        flagged = super().says_wrong(expr, shown, truth_kind, attempt)
        if truth_kind == "ok":
            self.calls.append((expr, attempt, bool(flagged)))
        return flagged


def rechecks(calls):
    """The checks of a correct value that follow a false alarm on the same step, as `realagent.run_one` counts them."""
    out, last = [], None
    for expr, attempt, flagged in calls:
        if last and last[0] == expr and attempt > last[1] and last[2]:
            out.append((expr, attempt, flagged))
        last = (expr, attempt, flagged)
    return out


def main():
    saved = json.load(open(SAVED))
    rows = {(r["judge_model"], r["T"], r["drop"], r["leak_mult"], r["seed"], r["strategy"]): r for r in saved["rows"]}
    tasks = json.load(open(os.path.join(ra.OUT, f"gsm8k_plans_{ra._safe(saved['planner'])}.json")))["tasks"]
    out = []
    for jm in ("qwen2.5:1.5b", "qwen2.5:3b"):
        llm = ra.LLM(jm)
        for T in (0.0, 0.7):
            su = saved["setup"][f"{jm}|T={T:g}"]
            judge = RecordingJudge(llm, "recompute") if T == 0 else RecordingJudge(llm, "recompute", temperature=T, seed=1)
            found, runs = [], 0
            for (m, t, drop, leak, seed, key), old in rows.items():
                if (m, t) != (jm, T):
                    continue
                judge.calls = []
                new = ra.run_one(tasks, judge, key, seed, drop, su["q_assumed"], 0.15, leak, f_assumed=su["f_assumed"],
                                 strats=ra.E3_STRATS, rng_alias=ra.E3_RNG)
                r = rechecks(judge.calls)
                assert abs(new["total_loss"] - old["total_loss"]) < 1e-9, (jm, T, drop, leak, seed, key)
                assert (len(r), sum(f for _, _, f in r)) == (old["reflag_pairs"], old["reflag_hits"])
                found += r
                runs += 1
            assert llm.misses == 0
            once = {(e, a): f for e, a, f in found}         # every (step, attempt) is one saved answer
            out.append(dict(checker=jm, temperature=T, runs=runs, rechecks=len(found), flagged_again=sum(f for _, _, f in found),
                            distinct_steps=len({e for e, _, _ in found}), distinct_answers=len(once),
                            flagged_again_of_distinct=sum(once.values())))
            print(out[-1], flush=True)
    json.dump(out, open("results/distinct_steps.json", "w", newline="\n"), indent=1)


if __name__ == "__main__":
    main()
