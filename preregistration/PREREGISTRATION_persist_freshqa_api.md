# Pre-registration: does a large API-served checker repeat its false alarms on FreshQA?

Written before any of these checker answers is collected, and committed to the repository before the run.

## Why

The earlier API test (`PREREGISTRATION_persist_api.md`) asked gpt-oss-120b about single arithmetic steps. It raised no false alarm in 1,088 asks, so its persistence could not be measured. This test gives the same checker a harder task on which it is expected to make false alarms: judging whether an answer to a FreshQA question is correct.

## Design

**Checker.** `openai/gpt-oss-120b`, served by Groq (`groq:openai/gpt-oss-120b`), with the same settings as the earlier API test: at least 1,024 completion tokens, low reasoning effort. The served model id and system fingerprint of every response are recorded in `data/processed/api_meta_groq_openai_gpt-oss-120b.json`.

**Items** (`data/processed/freshqa_staleness.json`, 574 questions):
- every April 2026 answer (`new0`), which FreshQA accepts, so a flag on it is a false alarm;
- every November 2025 answer (`old0`) that differs from the April answer after normalising: if it went stale (`stale_wrong`), a flag on it is a catch; otherwise it is also correct.

**Check.** The FreshQA `PLAIN_PROMPT` of `ereplan/freshqa_real.py` (question and proposed answer; "Is the proposed answer correct? Reply with one word: YES or NO."). A reply that is not YES counts as a flag, as in the paper.

**Asks.** K = 4 per item at temperature 0.7, with seeds 1 to 4. Every ask shows the checker exactly the same input.

**Cost and limits.** About 2,700 calls. On Groq's free plan (about 1,000 requests a day) the run takes about three days and resumes from its cache; on the paid plan it costs about one US dollar and takes about two hours.

**Command** (with the key in `GROQ_API_KEY`):

```
python tools/freshqa_repeat.py --model groq:openai/gpt-oss-120b --k 4 --temp 0.7
```

## Measures

On correct items:
- the false-alarm rate (share of asks flagged);
- the re-flag rate, P(flag on ask j+1 | flag on ask j), over consecutive asks, with a Wilson 95% interval;
- the flag rate after no flag;
- the share of items flagged on every ask, among items flagged at least once.

On stale items: the catch rate (share of asks flagged).

## Hypothesis

- **H-B1:** on correct items, the re-flag rate after a false alarm exceeds the flag rate after no flag.
- It is **confirmed** only if both hold: a one-sided Fisher exact test on consecutive-ask counts gives p < 0.05, **and** an item-level bootstrap (10,000 resamples of items, seed 0) gives a 95% interval for the difference that lies above zero.
- H-B1 is tested only if there are at least 20 false alarms. Otherwise it is reported as not estimable.

## What the outcomes would mean

- **Confirmed, with a high re-flag rate:** persistence also holds for a much larger API-served checker on a task where it errs, so check-and-retry is expected to fail in the same way.
- **Not confirmed, or a low re-flag rate:** this checker samples its verdicts more independently, and the paper narrows the persistence claim to the small local checkers.
- **Too few false alarms:** reported as not estimable, with the false-alarm rate.

## Limits

Many of the April 2026 answers postdate the checker's training data, so some false alarms may come from outdated knowledge; this is the kind of checker error FreshQA is built to expose. One provider, one temperature, identical inputs on every ask. Groq may update the served model; the recorded fingerprints show whether that happened during the run.
