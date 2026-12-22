"""Why tasks failed on the live model-backed tools (experiment 25, 200 seeds, Section VII-D).

The retrying rule told q and f failed 21.2% of tasks. On these tools a retry returns the same answer and the same
verdict, so a flag that is not cross-checked fails the task, whether it was a false alarm on a correct answer or a
correct flag on a wrong one. This script re-runs the saved runs of four policies, checks every run against its saved
row, and splits the failed tasks by the last answer. No model is called.

  loud           the answer had no usable number (a visible failure)
  correct flag   the checker flagged a wrong answer
  false alarm    the checker flagged a correct answer
When a cross-checking policy fails a flagged task, the second service failed loudly at every attempt.

Writes results/failures_by_cause.json.  Run from the repository root:  python tools/failures_by_cause.py
(about 5 minutes)
"""
import json
import os
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import numpy as np  # noqa: E402
from ereplan import agent_live as d  # noqa: E402

SAVED = "results/d1power_confirm_20261121-175005/rows.json"
POLICIES = {"v4": "the retrying rule told q and f", "always": "always check and retry",
            "always_x": "cross-check every call", "never": "never check"}
LOG = []                                                   # one list of (service, event) per task


def recording(cls):
    """The same policy. It also notes what it observes at every attempt of a task."""
    class Recording(cls):
        def start_task(self, ctx):
            LOG.append([])
            return super().start_task(ctx)

        def observe(self, k, checked, failure_seen, kind=None, **more):
            LOG[-1].append((k, kind))
            return super().observe(k, checked, failure_seen, kind=kind, **more)
    return Recording


def main():
    table = json.load(open(d.TABLE))
    saved = json.load(open(SAVED))
    N = len(table["truth"])
    for key in POLICIES:
        name = d.STRATS[key][0]
        d.REGISTRY[name] = recording(d.REGISTRY[name])
    out = []
    for key in POLICIES:
        n = {"loud": 0, "correct flag": 0, "false alarm": 0}
        tasks = on_b = 0
        for old in (r for r in saved if r["strategy"] == key):
            LOG.clear()
            new = d.run_one(table, key, old["seed"], old["price_b"], old["L"])
            assert abs(new["loss"] - old["loss"]) < 1e-9 and new["fail_rate"] == old["fail_rate"], (key, old["seed"])
            rng = np.random.default_rng(zlib.crc32(f"d1|{old['seed']}".encode()))      # the problem order of the run
            order, swap = rng.permutation(N), int(rng.integers(N // 4, N // 2))
            assert swap == old["t_swap"] and len(LOG) == N
            failed = 0
            for t, events in enumerate(LOG):
                service, last = events[-1]
                tasks += 1
                on_b += service == 1
                if last not in ("loud", "caught", "flag_altloud"):
                    continue                                 # the task ended with an accepted answer
                failed += 1
                answers = table["out"]["B" if service == 1 else "A_after" if t >= swap else "A_before"]
                n["loud" if last == "loud" else "false alarm" if answers[order[t]]["correct"] else "correct flag"] += 1
            assert failed == round(old["fail_rate"] * N)
        out.append(dict(policy=key, name=POLICIES[key], tasks=tasks, tasks_on_b=int(on_b), failed=n,
                        percent_of_tasks={k: round(100 * v / tasks, 2) for k, v in n.items()},
                        failed_percent=round(100 * sum(n.values()) / tasks, 2)))
        print(out[-1], flush=True)
    json.dump(out, open("results/failures_by_cause.json", "w", newline="\n"), indent=1)


if __name__ == "__main__":
    main()
