# Observation model and information per call

This note backs Sections V-A, V-E and Prediction 7 of the article. Numbers come from `python tools/info_per_call.py`.

## What one call can show

Write p for the tool's success rate, rho for the share of failures that are loud, q for the checker's catch rate on a
silent wrong answer, f for its false-alarm rate on a correct answer, and a for the alternative tool's success rate.

| Call | Event | Probability |
|---|---|---|
| unchecked | loud failure | l = (1-p) rho |
| unchecked | no visible failure | 1 - l |
| checked | loud failure | l = (1-p) rho |
| checked | flag | b = p f + (1-p)(1-rho) q |
| checked | no flag | n = 1 - l - b |

When a flag is resolved by a cross-check, it splits into three observable events. These are the five events whose
likelihood the rule multiplies into its posterior (`ereplan/crosscheck.py`, `JointEstimatorV5.joint` and
`CheckerMemory`). The model assumes A1 (two wrong answers never agree, sigma = 0) and A3 (exact comparison):

| Checked call with cross-check | Probability |
|---|---|
| loud failure | (1-p) rho |
| no flag | p(1-f) + (1-p)(1-rho)(1-q) |
| flag, the two tools agree | p f a |
| flag, the two tools disagree | p f (1-a)(1-rho) + (1-p)(1-rho) q (1 - (1-a) rho) |
| flag, the alternative fails loudly | (p f + (1-p)(1-rho) q)(1-a) rho |

Every event is observed by the agent; none needs a label. The five probabilities sum to one: the script checks this
on an 11^5 grid of (p, a, rho, q, f) and finds a largest error of 4.4e-16. The retrying rule
(`ereplan/fa_rule.py`, `JointEstimatorFA`) uses the three-event checked-call model of the first table, so its flag
event also contains the false alarms p f.

**What the earlier text said.** Section V-A of the submitted draft gave only the probability that a checked call
*reveals a true failure*, (1-p)(rho + (1-rho) q). That is not the probability of what the agent observes, because it
leaves out false alarms. The code has always used the full event model above. The article now says so; no estimate,
policy or result changes.

## Information per call

I0 and I1 are the Kullback-Leibler divergences, in nats, of the post-change distribution of what a call shows
(p = p1) from the pre-change one (p = p0):

- I0 = KL( (l1, 1-l1) || (l0, 1-l0) ) for an unchecked call;
- I1 = KL( (l1, b1, n1) || (l0, b0, n0) ) for a checked call.

**Why a check never reduces the information.** A checked call shows "loud or not", as an unchecked call does, and
then, for a non-loud answer, "flag or not". By the chain rule for KL divergence,
I1 = I0 + E_post[ KL of the flag given not loud ], and a KL divergence is never negative, so I1 >= I0.

**When the check adds nothing.** Given that the answer is not loud, the flag probability is

    P(flag | not loud) = f + (q - f) (1-p)(1-rho) / (1 - (1-p) rho).

It changes with p, and so carries information about a drop in p, exactly when all of these hold:
**q differs from f** (either direction), **rho < 1** (if every failure is loud there is nothing silent left to
catch), and **p0 differs from p1**. This needs the rates q, f and rho to stay fixed across the change. A checker
with q < f is still informative: it flags *less* often after a drop, and an agent that knows its rates can use that.
Prediction 7 of the article now says "q differs from f" rather than "q > f".

## Numerical checks

```
Table 5, simulator rows (drop 0.95 -> 0.60)
  High q=0.95 f=0.15 rho=0.5:  I0=0.258  I1=0.332
  High q=0.95 f=0.15 rho=0.0:  I0=0.000  I1=0.201
  Mid  q=0.85 f=0.35 rho=0.5:  I0=0.258  I1=0.279
  Mid  q=0.85 f=0.35 rho=0.0:  I0=0.000  I1=0.063
  Low  q=0.80 f=0.55 rho=0.5:  I0=0.258  I1=0.263
  Low  q=0.80 f=0.55 rho=0.0:  I0=0.000  I1=0.016
Edge cases (drop 0.95 -> 0.60)
  q = f: checker adds nothing              I0=0.258  I1=0.258  added by check=0.000
  q = f, rho = 0: nothing at all           I0=0.000  I1=0.000  added by check=0.000
  q < f: still informative                 I0=0.000  I1=0.040  added by check=0.040
  rho = 1: every failure is loud           I0=0.556  I1=0.556  added by check=0.000
  rho = 0: unchecked call shows nothing    I0=0.000  I1=0.201  added by check=0.201
Cross-check events sum to one on a 11^5 grid: max |sum - 1| = 4.4e-16
```

The six simulator rows reproduce Table 5 of the article. The edge cases behave as the derivation says: with q = f
the check adds 0.000; with q < f it adds 0.040; with rho = 1 it adds nothing; with rho = 0 an unchecked call shows
nothing (I0 = 0).

## What the information is used for

I0 and I1 are an **after-the-fact diagnostic** computed from the design rates of each test (the true p0, p1, q, f,
rho). The rule does not compute them and does not use them; it reacts to the same observations through its posterior.
By Lorden's result, a change detector needs about log(1/false-alarm rate) / I calls to notice a change, so more
information per call means faster detection. The article uses I only to explain the ordering of break-even premiums
across the six cells of Table 5. The premium also depends on the horizon, the false-alarm control of the detector and
the policy itself, so I is one explanatory factor, not a formula for the premium. Estimating I online, from the
agent's own observations, is left as future work.
