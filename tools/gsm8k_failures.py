"""Why tasks failed in the GSM8K agent (experiment 1, Section VII-B1).

Always checking and retrying failed 17.2 to 31.0% of tasks. A task fails when all three attempts at one of its steps
fail loudly or are flagged. This script re-runs the 480 saved runs of the three checking policies from the answer cache,
checks every run against its saved row, and splits the failed tasks by the last answer. No model is called.

  loud           the last call failed visibly
  correct flag   the checker flagged a wrong answer
  false alarm    the checker flagged a correct answer

It also counts the failed steps with at least one false alarm and with three.

Writes results/gsm8k_failures.json.  Run from the repository root:  python tools/gsm8k_failures.py   (about 4 minutes)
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
POLICIES = {"always": "always check and retry", "v4": "the retrying rule that expects repeats",
            "v4_ind": "the retrying rule that assumes independent verdicts"}
TASKS = 120                                                # tasks per run
EVENTS = []                                                # one entry per attempt: accepted, loud, correct flag, false alarm


class RecordingJudge(ra.Judge):
    """The same checker. It also remembers whether the value it was last shown was correct."""
    shown_correct = None

    def says_wrong(self, expr, shown, truth_kind, attempt=0):
        RecordingJudge.shown_correct = truth_kind == "ok"
        return super().says_wrong(expr, shown, truth_kind, attempt)


def recording(cls):
    """The same policy. It also notes how every attempt ended."""
    class Recording(cls):
        def observe(self, k, checked, failure_seen, kind=None, **more):
            EVENTS.append("accepted" if kind == "none" else "loud" if kind == "loud"
                          else "false alarm" if RecordingJudge.shown_correct else "correct flag")
            return super().observe(k, checked, failure_seen, kind=kind, **more)
    return Recording


def failed_steps(events):
    """The steps on which all three attempts ended without an accepted answer."""
    out, step = [], []
    for e in events:
        step = [] if e == "accepted" else step + [e]
        if len(step) == 3:
            out.append(step)
            step = []
    return out


def main():
    saved = json.load(open(SAVED))
    rows = {(r["judge_model"], r["T"], r["drop"], r["leak_mult"], r["seed"], r["strategy"]): r for r in saved["rows"]}
    tasks = json.load(open(os.path.join(ra.OUT, f"gsm8k_plans_{ra._safe(saved['planner'])}.json")))["tasks"]
    for name in {ra.E3_STRATS[key][0] for key in POLICIES}:
        ra.REGISTRY[name] = recording(ra.REGISTRY[name])
    out = []
    for jm in ("qwen2.5:1.5b", "qwen2.5:3b"):
        llm = ra.LLM(jm)
        for T in (0.0, 0.7):
            su = saved["setup"][f"{jm}|T={T:g}"]
            judge = RecordingJudge(llm, "recompute") if T == 0 else RecordingJudge(llm, "recompute", temperature=T, seed=1)
            for key in POLICIES:
                steps, runs = [], 0
                for (m, t, drop, leak, seed, k), old in rows.items():
                    if (m, t, k) != (jm, T, key):
                        continue
                    EVENTS.clear()
                    new = ra.run_one(tasks, judge, key, seed, drop, su["q_assumed"], 0.15, leak, n_tasks=TASKS,
                                     f_assumed=su["f_assumed"], strats=ra.E3_STRATS, rng_alias=ra.E3_RNG)
                    found = failed_steps(EVENTS)
                    assert abs(new["total_loss"] - old["total_loss"]) < 1e-9, (jm, T, drop, leak, seed, key)
                    assert len(found) == round(old["fail_rate"] * TASKS)
                    steps += found
                    runs += 1
                n, last = runs * TASKS, [s[-1] for s in steps]
                out.append(dict(checker=jm, temperature=T, policy=key, name=POLICIES[key], tasks=n, failed=len(steps),
                                failed_percent=round(100 * len(steps) / n, 2),
                                failed_by_last_answer={c: last.count(c) for c in ("loud", "correct flag", "false alarm")},
                                share_of_failures_ending_on_a_false_alarm=round(100 * last.count("false alarm") / len(steps), 1),
                                share_with_a_false_alarm=round(100 * sum("false alarm" in s for s in steps) / len(steps), 1),
                                share_with_three_false_alarms=round(100 * sum(s.count("false alarm") == 3 for s in steps) / len(steps), 1)))
                print(out[-1], flush=True)
        assert llm.misses == 0
    json.dump(out, open("results/gsm8k_failures.json", "w", newline="\n"), indent=1)


if __name__ == "__main__":
    main()
