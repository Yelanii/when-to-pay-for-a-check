"""Information per call (Table 5 of the article) and the observation model behind it, with edge cases.

A call of a tool with success rate p is either correct (prob. p) or wrong (1 - p). A wrong answer is loud (visibly
fails) with probability rho. A check flags a correct answer with probability f (false alarm) and a silent wrong answer
with probability q (catch). So:

  unchecked call: loud (1-p)rho              | not loud 1-(1-p)rho
  checked call:   loud (1-p)rho  | flagged p f + (1-p)(1-rho) q  | neither p(1-f) + (1-p)(1-rho)(1-q)

I0 and I1 are the Kullback-Leibler divergences, in nats, of the post-change distribution (p = p1) from the pre-change
one (p = p0), for an unchecked and a checked call. Lorden (1971): detection delay ~ log(1/false-alarm rate) / I.

It also checks that the five cross-check events used by ereplan/crosscheck.py sum to one.
Run:  python tools/info_per_call.py
"""
import itertools
import math


def unchecked(p, rho):
    return [(1 - p) * rho, 1 - (1 - p) * rho]


def checked(p, rho, q, f):
    return [(1 - p) * rho, p * f + (1 - p) * (1 - rho) * q, p * (1 - f) + (1 - p) * (1 - rho) * (1 - q)]


def kl(post, pre):
    return sum(a * math.log(a / b) for a, b in zip(post, pre) if a > 0)


def info(p0, p1, rho, q, f):
    return kl(unchecked(p1, rho), unchecked(p0, rho)), kl(checked(p1, rho, q, f), checked(p0, rho, q, f))


def crosscheck_events(p, a, rho, q, f):
    """The five events of one checked call with cross-checking (alternative tool success rate a)."""
    return [(1 - p) * rho,                                                      # loud
            p * (1 - f) + (1 - p) * (1 - rho) * (1 - q),                       # no flag
            p * f * a,                                                         # flag, the two tools agree
            p * f * (1 - a) * (1 - rho) + (1 - p) * (1 - rho) * q * (1 - (1 - a) * rho),  # flag, disagree
            (p * f + (1 - p) * (1 - rho) * q) * (1 - a) * rho]                 # flag, alternative fails loudly


if __name__ == "__main__":
    print("Table 5, simulator rows (drop 0.95 -> 0.60)")
    for name, q, f in [("High", .95, .15), ("Mid", .85, .35), ("Low", .80, .55)]:
        for rho in (0.5, 0.0):
            i0, i1 = info(0.95, 0.60, rho, q, f)
            print(f"  {name:4s} q={q:.2f} f={f:.2f} rho={rho:.1f}:  I0={i0:.3f}  I1={i1:.3f}")
    print("Edge cases (drop 0.95 -> 0.60)")
    for label, rho, q, f in [("q = f: checker adds nothing", .5, .4, .4), ("q = f, rho = 0: nothing at all", 0, .4, .4),
                             ("q < f: still informative", 0, .2, .6), ("rho = 1: every failure is loud", 1, .95, .15),
                             ("rho = 0: unchecked call shows nothing", 0, .95, .15)]:
        i0, i1 = info(0.95, 0.60, rho, q, f)
        print(f"  {label:40s} I0={i0:.3f}  I1={i1:.3f}  added by check={abs(i1 - i0) if abs(i1 - i0) < 5e-4 else i1 - i0:.3f}")
    worst = 0.0
    grid = [i / 10 for i in range(11)]
    for p, a, rho, q, f in itertools.product(grid, repeat=5):
        worst = max(worst, abs(sum(crosscheck_events(p, a, rho, q, f)) - 1))
    print(f"Cross-check events sum to one on a 11^5 grid: max |sum - 1| = {worst:.1e}")
