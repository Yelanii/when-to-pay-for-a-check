# Study C: do checkers repeat a false alarm on a different correct answer? (dev)

10 GSM8K problems (subset seed 11); temperature 0; 225 s.

| Checker | counted solutions | false alarms | f | FAs with another solution | re-flag after FA | flag after no FA | Fisher p | bootstrap CI of re-flag | bootstrap CI of difference |
|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:1.5b | 14 | 0 | 0.000 | 0 | 0/0 = nan | 0/12 = 0.000 | nan | [nan, nan] | [nan, nan] |
| qwen2.5:3b | 14 | 9 | 0.643 | 7 | 6/7 = 0.857 | 1/3 = 0.333 | 0.183 | [0.333, 1.000] | [-0.500, 1.000] |
| phi4-mini | 12 | 1 | 0.083 | 0 | 0/0 = nan | 0/8 = 0.000 | nan | [nan, nan] | [nan, nan] |
| llama3.1:8b (existing verdicts, descriptive) | 12 | 1 | 0.083 | 0 | 0/0 = nan | 0/8 = 0.000 | nan | [nan, nan] | [nan, nan] |