"""Writes docs/PREREG_TIMELINE.md: for each experiment in docs/EXPERIMENTS.md, when its pre-registration was first
committed (following file moves), when the run started (from the results name), when the results were committed,
whether the pre-registration file changed after the run, and a SHA-256 of the saved results.

Run from the repository root:  python tools/prereg_timeline.py
"""
import datetime as dt, hashlib, os, re, subprocess

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.strip()

def commits(path, follow=True):
    args = ["log", "--format=%h %cI"] + (["--follow"] if follow else []) + ["--", path]
    out = git(*args)
    return [(l.split()[0], dt.datetime.fromisoformat(l.split()[1])) for l in out.splitlines()] if out else []

def tree_hash(paths):
    h = hashlib.sha256()
    for p in paths:
        files = [p] if os.path.isfile(p) else sorted(os.path.join(r, f) for r, _, fs in os.walk(p) for f in fs)
        for f in files:
            h.update(f.replace(os.sep, "/").encode()); h.update(hashlib.sha256(open(f, "rb").read()).digest())
    return h.hexdigest()[:16]

rows = []
for line in open("docs/EXPERIMENTS.md", encoding="utf-8"):
    m = re.match(r"\| (\d+) \| (.+?) \|.*\| `(.+?)` \| `(.+?)` \| (.+?) \|$", line.strip())
    if m:
        rows.append(m.groups())

tz = dt.timezone(dt.timedelta(hours=5, minutes=30))  # runs are named in local time (UTC+05:30)
first_commit = commits(".", follow=False)[-1][1]
out = ["# When each pre-registration was committed, relative to its run", "",
       "Built by `tools/prereg_timeline.py` from the git history. The public history starts on "
       f"{first_commit:%d %B %Y} (commit `{git('rev-list', '--max-parents=0', 'HEAD')[:7]}`, the code as of 10 November); "
       "experiments run before that date have no commit to show the order, and are marked so. For the 14 repeated "
       "experiments (2 and 4 to 16), the row describes the second run, which the article reports. Their first runs are in "
       "[REPEATED_EXPERIMENTS.md](REPEATED_EXPERIMENTS.md).", "",
       "- *Pre-registered*: first commit of the pre-registration file (moves into `preregistration/` are followed).",
       "- *Run started*: the time in the saved results' name.",
       "- *Edited after run*: commits that changed the pre-registration file's text after the run started, with lines "
       "added/removed (moving the file into `preregistration/` is not counted). Read them with `git show <commit>`.",
       "- *Results hash*: the first 16 hex digits of a SHA-256 over every saved result file of the experiment "
       "(path and contents), so a reader can check that the files have not changed since this article.", "",
       "| # | Experiment | Pre-registration | Pre-registered | Run started | Results committed | Order | Edited after run | Results hash |",
       "|---|---|---|---|---|---|---|---|---|"]
for num, name, pre, res, sec in rows:
    key = pre.split(" (")[0]
    pfile = f"preregistration/PREREGISTRATION_{key}.md"
    pc = commits(pfile)
    names = [r.strip() for r in res.split(",")]
    paths = [f"results/{n}" for n in names]
    paths = [p for p in paths if os.path.exists(p)]
    t = re.search(r"(\d{8})-(\d{6})", names[0])
    run = dt.datetime.strptime("".join(t.groups()), "%Y%m%d%H%M%S").replace(tzinfo=tz) if t else None
    rc = min((c for p in paths for c in commits(p, follow=False)), key=lambda c: c[1], default=None)
    p0 = pc[-1] if pc else None
    if run and run < first_commit:
        order = "before public history"
    elif p0 and run:
        order = "pre-registered first" if p0[1] < run else "**CHECK**"
    else:
        order = "unknown"
    after = []
    for h, t2 in pc:
        if run and t2 > run:
            ns = git("show", "--numstat", "--format=", "-M", h, "--", pfile, pfile.split("/")[-1])
            add = sum(int(x.split()[0]) for x in ns.splitlines() if x.split()[0].isdigit())
            dele = sum(int(x.split()[1]) for x in ns.splitlines() if x.split()[1].isdigit())
            if add or dele:
                after.append(f"`{h}` +{add}/-{dele}")
    after = ", ".join(after) or "none"
    if run and run < first_commit:
        after = "n/a"
    out.append(f"| {num} | {name} | `{key}` | {p0[1]:%Y-%m-%d %H:%M} (`{p0[0]}`) | "
               f"{run:%Y-%m-%d %H:%M} | {rc[1]:%Y-%m-%d %H:%M} (`{rc[0]}`) | {order} | {after} | `{tree_hash(paths)}` |"
               if p0 and run and rc else f"| {num} | {name} | `{key}` | ? | ? | ? | {order} | ? | ? |")
open("docs/PREREG_TIMELINE.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out[-len(rows):]))
