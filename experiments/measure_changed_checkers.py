"""Study C: do checkers repeat a false alarm when the correct answer changes? See PREREGISTRATION_changed_checkers.md.

Why: every persistence measurement in the article shows the checker an identical answer on a re-check. The one test
with a different correct answer (tools/persist_changed.py) used one checker (Llama 3.1 8B) and had only 31 cases.
This study asks three more checkers - Qwen2.5 1.5B, Qwen2.5 3B and Phi-4 Mini - to judge correct worked solutions
that four different solver models already wrote for the same 500 GSM8K problems (Studies M, M2 and F).

- No solution is generated here: every solution is read from the existing caches (data/processed/d1_cache_*.json),
  which this script never writes to. A missing solution is skipped and counted.
- A checker never judges solutions written by its own model.
- Only correct, non-loud solutions are judged (only false alarms matter here).
- The new verdicts are cached in separate files (data/processed/changed_cache_<model>.json), so an interrupted run
  can simply be started again, and the run replays exactly.
- Temperature 0, the same JUDGE_SOLUTION prompt as Studies M and M2.

Usage:  python experiments/measure_changed_checkers.py dev       # 10 problems: checks the pipeline (not results)
        python experiments/measure_changed_checkers.py confirm   # the pre-registered run (a few hours)
        python experiments/measure_changed_checkers.py stub      # no Ollama: random verdicts, code check only
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))   # repository root, for ereplan
import hashlib, json, math, os, random, sys, time
import numpy as np
from scipy.stats import fisher_exact
from ereplan.tools_live import load_gsm8k, SOLVE_PROMPT, JUDGE_SOLUTION, parse_final_number, same_number, _yes
from ereplan.realagent import LLM as _BaseLLM, OUT, _safe

SUBSET_SEED, N = 11, 500
SOLVERS = ["qwen2.5:1.5b", "qwen2.5:3b", "phi4-mini", "llama3.2:3b"]
CHECKERS = ["qwen2.5:1.5b", "qwen2.5:3b", "phi4-mini"]          # new, pre-registered
OLD_CHECKER = "llama3.1:8b"                                       # existing verdicts, read only, descriptive
SIZES = {"dev": 10, "confirm": N, "stub": N}
BOOT, BOOT_SEED = 10000, 0
MIN_FA = 20                    # a checker is tested only with >= 20 false alarms that have another counted solution
H3_BOUND = 0.5                 # H-C3: upper 95% bound of the re-flag rate on a different answer must be below this


def key(prompt):
    return hashlib.sha256(prompt.encode()).hexdigest()


def read_cache(model):
    p = os.path.join(OUT, f"d1_cache_{_safe(model)}.json")
    return json.load(open(p)) if os.path.exists(p) else {}


def new_llm(model, stub):
    """A cached LLM whose cache file is changed_cache_<model>.json (the Study M/M2 caches are never written)."""
    if stub:
        class Stub:
            def __init__(self, m):
                self.rng = random.Random(hash(m) % 1000)
            def __call__(self, prompt, **kw):
                return "NO" if self.rng.random() < 0.1 else "YES"
            def save(self):
                pass
        return Stub(model)
    llm = _BaseLLM(model)
    llm.path = os.path.join(OUT, f"changed_cache_{_safe(model)}.json")
    llm.cache = json.load(open(llm.path)) if os.path.exists(llm.path) else {}
    return llm


def solutions(tasks, log):
    """Per problem, per solver: the cached solution text if it is correct and not loud."""
    sols, missing = [dict() for _ in tasks], 0
    for m in SOLVERS:
        cache = read_cache(m)
        for i, t in enumerate(tasks):
            k = key(SOLVE_PROMPT.format(q=t["question"]))
            if k not in cache:
                missing += 1
                continue
            v = parse_final_number(cache[k])
            if v is not None and same_number(v, t["truth"]):
                sols[i][m] = cache[k]
    log(f"correct cached solutions: {sum(len(s) for s in sols)} on {len(tasks)} problems "
        f"(solution slots not in cache: {missing}; Study F's llama3.2:3b covers problems 201-500 only)")
    return sols


def judge_all(tasks, sols, which, log):
    stub = which == "stub"
    verdicts = {}
    for c in CHECKERS:
        llm, t0, done = new_llm(c, stub), time.time(), 0
        todo = sum(1 for s in sols for m in s if m != c)
        verdicts[c] = [dict() for _ in tasks]
        for i, t in enumerate(tasks):
            for m, text in sols[i].items():
                if m == c:
                    continue                                    # never judge its own model's solutions
                reply = llm(JUDGE_SOLUTION.format(q=t["question"], s=text), max_tokens=5, temperature=0.0, seed=0)
                verdicts[c][i][m] = not _yes(reply)             # True = flagged (a false alarm: all are correct)
                done += 1
                if done % 50 == 0:
                    llm.save()
                    log(f"  checker {c}: {done}/{todo} ({time.time() - t0:.0f} s)")
        llm.save()
        log(f"  checker {c}: {done}/{todo} done ({time.time() - t0:.0f} s)")
    # descriptive: the existing Llama 3.1 8B verdicts where they were already collected (no new calls)
    old, verdicts[OLD_CHECKER] = read_cache(OLD_CHECKER), [dict() for _ in tasks]
    for i, t in enumerate(tasks):
        for m, text in sols[i].items():
            k = key(JUDGE_SOLUTION.format(q=t["question"], s=text))
            if k in old and m != OLD_CHECKER:
                verdicts[OLD_CHECKER][i][m] = not _yes(old[k])
    return verdicts


def pairs(v):
    """Ordered pairs (x, y) of different counted solutions to one problem: (re-flags, flags, flags after no flag, no flags)."""
    ff = f = nf = n = 0
    for p in v:
        fl = list(p.values())
        for a in range(len(fl)):
            for b in range(len(fl)):
                if a != b:
                    if fl[a]:
                        f += 1; ff += fl[b]
                    else:
                        n += 1; nf += fl[b]
    return ff, f, nf, n


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def boot(v):
    """Problem-level bootstrap: 95% intervals of the re-flag rate and of (re-flag rate - flag rate after no flag)."""
    rng = np.random.default_rng(BOOT_SEED)
    per = [pairs([p]) for p in v]
    arr = np.array(per, dtype=float)
    co, dd = [], []
    for _ in range(BOOT):
        s = arr[rng.integers(0, len(arr), len(arr))].sum(0)
        if s[1] > 0 and s[3] > 0:
            co.append(s[0] / s[1]); dd.append(s[0] / s[1] - s[2] / s[3])
    pct = lambda x: (float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))) if x else (float("nan"),) * 2
    return pct(co), pct(dd)


def holm(ps):
    order, out, m = sorted(range(len(ps)), key=lambda i: ps[i]), [False] * len(ps), len(ps)
    for r, i in enumerate(order):
        if ps[i] <= 0.05 / (m - r):
            out[i] = True
        else:
            break
    return out


def report(verdicts, which, secs):
    L = [f"# Study C: do checkers repeat a false alarm on a different correct answer? ({which})", "",
         f"{N if which != 'dev' else SIZES['dev']} GSM8K problems (subset seed {SUBSET_SEED}); temperature 0; {secs:.0f} s.", "",
         "| Checker | counted solutions | false alarms | f | FAs with another solution | re-flag after FA | flag after no FA | Fisher p | bootstrap CI of re-flag | bootstrap CI of difference |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for c, v in verdicts.items():
        sols = [x for p in v for x in p.values()]
        fa = sum(sols); fa_other = sum(sum(p.values()) for p in v if len(p) >= 2)
        ff, f, nf, n = pairs(v)
        p = fisher_exact([[ff, f - ff], [nf, n - nf]], alternative="greater")[1] if f and n else float("nan")
        (clo, chi), (dlo, dhi) = boot(v)
        res[c] = dict(fa_other=fa_other, ff=ff, f=f, nf=nf, n=n, p=p, co=(clo, chi), d=(dlo, dhi))
        L.append(f"| {c}{' (existing verdicts, descriptive)' if c == OLD_CHECKER else ''} | {len(sols)} | {fa} | "
                 f"{fa / len(sols) if sols else float('nan'):.3f} | {fa_other} | {ff}/{f} = {ff / f if f else float('nan'):.3f} | "
                 f"{nf}/{n} = {nf / n if n else float('nan'):.3f} | {p:.3g} | [{clo:.3f}, {chi:.3f}] | [{dlo:.3f}, {dhi:.3f}] |")
    if which in ("confirm", "stub"):
        L += ["", "## Pre-registered decisions (PREREGISTRATION_changed_checkers.md)"]
        test = [c for c in CHECKERS if res[c]["fa_other"] >= MIN_FA]
        rej = holm([res[c]["p"] for c in test])
        for c in CHECKERS:
            r = res[c]
            if c not in test:
                L.append(f"- {c}: only {r['fa_other']} false alarms with another counted solution (< {MIN_FA}) -> **NOT ESTIMABLE**")
                continue
            h2 = rej[test.index(c)] and r["d"][0] > 0
            h3 = r["co"][1] < H3_BOUND
            L.append(f"- H-C2 {c}: re-flag after a false alarm exceeds the flag rate after none: Fisher p = {r['p']:.3g} "
                     f"(Holm), bootstrap CI of the difference [{r['d'][0]:.3f}, {r['d'][1]:.3f}] -> "
                     f"**{'CONFIRMED' if h2 else 'NOT CONFIRMED'}**")
            L.append(f"- H-C3 {c}: re-flag rate on a different correct answer below {H3_BOUND}: upper 95% bound "
                     f"{r['co'][1]:.3f} -> **{'CONFIRMED' if h3 else 'NOT CONFIRMED'}**")
        if which == "stub":
            L += ["", "STUB RUN: random verdicts. These numbers are a code check only and must not be reported."]
    return "\n".join(L), res


def main(which):
    n = SIZES[which]
    out = os.path.join("results", f"changed_checkers_{which}_{time.strftime('%Y%m%d-%H%M%S')}")
    os.makedirs(out, exist_ok=True)
    logf = open(os.path.join(out, "progress.log"), "w")
    def log(s):
        print(s, flush=True); logf.write(s + "\n"); logf.flush()
    t0 = time.time()
    tasks = load_gsm8k(N, seed=SUBSET_SEED)[:n]
    sols = solutions(tasks, log)
    log(f"checks to run: {sum(1 for c in CHECKERS for s in sols for m in s if m != c)} "
        f"({', '.join(CHECKERS)}; temperature 0)")
    verdicts = judge_all(tasks, sols, which, log)
    rep, res = report(verdicts, which, time.time() - t0)
    json.dump(dict(verdicts={c: v for c, v in verdicts.items()}, solvers=SOLVERS, checkers=CHECKERS,
                   old_checker=OLD_CHECKER, subset_seed=SUBSET_SEED, n=n),
              open(os.path.join(out, "rows.json"), "w"), indent=1)
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write(rep)
    print(rep); print("Saved to", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "dev")
