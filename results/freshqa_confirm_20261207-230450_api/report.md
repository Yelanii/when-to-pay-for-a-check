# FreshQA with real judges (confirm): seeds 9800-9819; judges groq:openai/gpt-oss-120b@plain

1680 runs; 434 s. Conditions per seed and judge: stream {news, mixed} x tool A goes stale in {100, 50, 25}% of runs x price of tool B {24, 30} (A costs 20). Wrong answer = 3 tasks. Metric: total loss per task.

| Strategy | all | stale 100% | 50% | 25% | B at 24 | B at 30 | news | mixed | wrong kept | failed | checks/task |
|---|---|---|---|---|---|---|---|---|---|---|---|
| never | 202.2 | 275.6 | 180.4 | 150.8 | 195.0 | 209.5 | 226.8 | 177.7 | 24.2% | 0.1% | 0.00 |
| use_B | 141.7 | 141.7 | 141.7 | 141.7 | 125.9 | 157.4 | 141.7 | 141.7 | 0.0% | 0.0% | 0.00 |
| always_x | 244.5 | 261.0 | 239.5 | 233.0 | 229.2 | 259.7 | 276.8 | 212.2 | 3.7% | 0.3% | 5.39 |
| v4 | 159.6 | 171.9 | 153.7 | 153.1 | 145.4 | 173.7 | 167.9 | 151.3 | 4.4% | 5.3% | 0.20 |
| v5 | 155.3 | 172.8 | 148.0 | 145.2 | 138.7 | 172.0 | 163.2 | 147.4 | 5.3% | 0.1% | 0.14 |
| rho_cap | 155.6 | 169.6 | 150.0 | 147.3 | 142.9 | 168.3 | 161.4 | 149.8 | 5.0% | 0.1% | 0.15 |
| rho_noaudit | 151.4 | 163.2 | 146.4 | 144.6 | 140.4 | 162.4 | 154.2 | 148.6 | 3.9% | 0.1% | 0.12 |

## Pre-registered hypotheses (PREREGISTRATION_freshqa.md)

- H-F1 rho_cap below use_B: 155.6 vs 141.7 (+9.8%, 95% CI +2.3% to +20.3%), Wilcoxon p = 0.98 over 20 seeds, Holm fail -> **NOT CONFIRMED**
- H-F2 rho_cap below never: 155.6 vs 202.2 (-23.1%, 95% CI -28.7% to -17.3%), Wilcoxon p = 9.5e-07 over 20 seeds, Holm ok -> **CONFIRMED**
- H-F3 rho_cap below v5: 155.6 vs 155.3 (+0.2%, 95% CI -4.1% to +4.7%), Wilcoxon p = 0.51 over 20 seeds, Holm fail -> **NOT CONFIRMED**
- H-F4 (secondary) where tool A goes stale in only 25% of runs, rho_cap below use_B: 147.3 vs 141.7 (+4.0%, 95% CI -4.5% to +15.3%), p = 0.43 -> **NOT CONFIRMED**

## Per judge (descriptive)

| Judge | never | use_B | always_x | v4 | v5 | rho_cap | rho_noaudit |
|---|---|---|---|---|---|---|---|
| groq:openai/gpt-oss-120b@plain | 202.2 | 141.7 | 244.5 | 159.6 | 155.3 | 155.6 | 151.4 |

## rho_cap vs use_B by cell (descriptive; negative = the rule is cheaper)

| stream | stale in | B price | rule | use_B | diff |
|---|---|---|---|---|---|
| news | 100% | 24 | 158.3 | 125.9 | +25.7% |
| news | 100% | 30 | 204.3 | 157.4 | +29.8% |
| news | 50% | 24 | 142.4 | 125.9 | +13.1% |
| news | 50% | 30 | 164.8 | 157.4 | +4.7% |
| news | 25% | 24 | 140.6 | 125.9 | +11.7% |
| news | 25% | 30 | 158.2 | 157.4 | +0.5% |
| mixed | 100% | 24 | 140.5 | 125.9 | +11.6% |
| mixed | 100% | 30 | 175.3 | 157.4 | +11.4% |
| mixed | 50% | 24 | 138.2 | 125.9 | +9.8% |
| mixed | 50% | 30 | 154.4 | 157.4 | -1.9% |
| mixed | 25% | 24 | 137.3 | 125.9 | +9.1% |
| mixed | 25% | 30 | 153.0 | 157.4 | -2.8% |