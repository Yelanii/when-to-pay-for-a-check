"""FreshQA with the large API-served checker (gpt-oss-120b): does the rule do better with a stronger checker?
See PREREGISTRATION_freshqa_api.md. This repeats the paper's FreshQA test (run_freshqa_confirm.py, corrected check
criterion EREPLAN_NETPV=1, as in run_corrected_suite.py) with ONE change: the checker's verdicts are those of
gpt-oss-120b (first of the four asks in results/freshqa_repeat_groq_openai_gpt-oss-120b_20261207-223302.json).
No model is called; the verdicts are read from data/processed/freshqa_judge_groq_openai_gpt-oss-120b_plain.json.

Usage: python experiments/run_freshqa_api.py build     # (re)build the verdict file from the test B result
       python experiments/run_freshqa_api.py confirm   # seeds 9800-9819, run once
       python experiments/run_freshqa_api.py stub      # code check only, fake judge, seeds 9990-9991
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))   # repository root
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))                     # experiments/
import os, sys, json

os.environ["EREPLAN_NETPV"] = "1"                 # the corrected check criterion, before any rule code is imported
os.environ.pop("EREPLAN_FMAX", None)              # as in run_corrected_suite.py (run_freshqa_confirm sets 0.95)

API = "groq:openai/gpt-oss-120b@plain"
SOURCE = os.path.join("results", "freshqa_repeat_groq_openai_gpt-oss-120b_20261207-223302.json")
COMPARATOR = "phi4-mini@plain"                    # the cross-check comparison, as in the paper (A3: e = 0.103)


def build():
    from ereplan.freshqa_real import DATA, norm, verdict_path, measure
    d = json.load(open(SOURCE))
    assert d["stopped"] is None and len(d["items"]) == d["items_total"] == 659, "test B is not complete"
    rows = json.load(open(DATA))["rows"]
    comp = json.load(open(verdict_path(COMPARATOR)))["items"]
    by = {(norm(it["q"]), it["kind"]): it for it in d["items"]}
    items = {}
    for r in rows:
        k = norm(r["q"])
        new = by[(k, "new")]
        old = by.get((k, "old"), new)             # old answer identical to the new one: same verdict
        items[k] = dict(flag_old=old["flags"][0], flag_new=new["flags"][0], same=comp[k]["same"],
                        raw_old=old["replies"][0], raw_new=new["replies"][0], raw_same=f"(comparator: {COMPARATOR})")
    out = dict(model=API, source=f"{SOURCE}, ask 1 (seed=1, temperature 0.7); 'same' from {COMPARATOR}", items=items)
    json.dump(out, open(verdict_path(API), "w"), indent=0)
    print(f"Saved {len(items)} questions to {verdict_path(API)}")
    measure(API)


def run(which):
    import run_freshqa_confirm as m
    from ereplan import crosscheck
    assert crosscheck.NETPV, "the corrected criterion is not switched on"
    if which == "stub":
        m.JUDGES, m.SEEDS["confirm"] = ("stub@plain",), (9990, 9991)
    else:
        m.JUDGES, m.SEEDS["confirm"] = (API,), tuple(range(9800, 9820))
    before = set(os.listdir("results"))
    m.main("confirm")
    for d in sorted(set(os.listdir("results")) - before):
        if d.startswith("freshqa_confirm_"):
            new = d + ("_stub" if which == "stub" else "_api")
            os.rename(os.path.join("results", d), os.path.join("results", new))
            with open(os.path.join("results", new, "NOTE.txt"), "w") as fh:
                fh.write(f"Run by experiments/run_freshqa_api.py {which} with EREPLAN_NETPV=1; judge {m.JUDGES[0]}; "
                         f"seeds {m.SEEDS['confirm'][0]}-{m.SEEDS['confirm'][-1]}. Hypotheses: PREREGISTRATION_freshqa_api.md "
                         "(H-A1..H-A4 = H-F1..H-F4 of the report).\n")
            print("Saved to", os.path.join("results", new))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd in ("confirm", "stub"):
        run(cmd)
    else:
        print(__doc__)
