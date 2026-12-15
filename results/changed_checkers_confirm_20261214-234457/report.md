# Study C: do checkers repeat a false alarm on a different correct answer? (confirm)

500 GSM8K problems (subset seed 11); temperature 0; 18328 s.

| Checker | counted solutions | false alarms | f | FAs with another solution | re-flag after FA | flag after no FA | Fisher p | bootstrap CI of re-flag | bootstrap CI of difference |
|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:1.5b | 1000 | 6 | 0.006 | 6 | 0/10 = 0.000 | 10/1424 = 0.007 | 1 | [0.000, 0.000] | [-0.013, -0.002] |
| qwen2.5:3b | 951 | 360 | 0.379 | 301 | 278/481 = 0.578 | 203/817 = 0.248 | 2.37e-32 | [0.509, 0.639] | [0.239, 0.415] |
| phi4-mini | 861 | 61 | 0.071 | 44 | 24/70 = 0.343 | 46/1086 = 0.042 | 4.64e-14 | [0.103, 0.535] | [0.059, 0.501] |
| llama3.1:8b (existing verdicts, descriptive) | 885 | 27 | 0.031 | 20 | 0/31 = 0.000 | 31/1151 = 0.027 | 1 | [0.000, 0.000] | [-0.040, -0.015] |

## Pre-registered decisions (PREREGISTRATION_changed_checkers.md)
- qwen2.5:1.5b: only 6 false alarms with another counted solution (< 20) -> **NOT ESTIMABLE**
- H-C2 qwen2.5:3b: re-flag after a false alarm exceeds the flag rate after none: Fisher p = 2.37e-32 (Holm), bootstrap CI of the difference [0.239, 0.415] -> **CONFIRMED**
- H-C3 qwen2.5:3b: re-flag rate on a different correct answer below 0.5: upper 95% bound 0.639 -> **NOT CONFIRMED**
- H-C2 phi4-mini: re-flag after a false alarm exceeds the flag rate after none: Fisher p = 4.64e-14 (Holm), bootstrap CI of the difference [0.059, 0.501] -> **CONFIRMED**
- H-C3 phi4-mini: re-flag rate on a different correct answer below 0.5: upper 95% bound 0.535 -> **NOT CONFIRMED**