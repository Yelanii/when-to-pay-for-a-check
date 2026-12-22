# When each pre-registration was committed, relative to its run

Built by `tools/prereg_timeline.py` from the git history. The public history starts on 12 November 2026 (commit `4c473e7`, the code as of 10 November); experiments run before that date have no commit to show the order, and are marked so. For the 14 repeated experiments (2 and 4 to 16), the row describes the second run, which the article reports. Their first runs are in [REPEATED_EXPERIMENTS.md](REPEATED_EXPERIMENTS.md).

- *Pre-registered*: first commit of the pre-registration file (moves into `preregistration/` are followed).
- *Run started*: the time in the saved results' name.
- *Edited after run*: commits that changed the pre-registration file's text after the run started, with lines added/removed (moving the file into `preregistration/` is not counted). Read them with `git show <commit>`.
- *Results hash*: the first 16 hex digits of a SHA-256 over every saved result file of the experiment (path and contents), so a reader can check that the files have not changed since this article.

| # | Experiment | Pre-registration | Pre-registered | Run started | Results committed | Order | Edited after run | Results hash |
|---|---|---|---|---|---|---|---|---|
| 1 | Repeated verdicts with real checkers | `persistence` | 2026-11-12 23:59 (`4c473e7`) | 2026-10-25 00:46 | 2026-11-12 23:59 (`4c473e7`) | before public history | n/a | `4148ea4010795859` |
| 2 | Label-free rule with real checkers (Study R) | `realtools` | 2026-11-18 11:12 (`0219e29`) | 2026-11-19 17:52 | 2026-11-19 20:59 (`d615f9c`) | pre-registered first | none | `1decf0ef7a9fac1f` |
| 3 | Corrected against earlier criterion | `netpv` | 2026-11-16 22:20 (`67a4132`) | 2026-11-16 23:15 | 2026-11-17 00:42 (`a0059f3`) | pre-registered first | none | `44efc3b55a0d0e63` |
| 4 | Label-free rule | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 14:14 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `77711fd80803d997` |
| 5 | Unreliable comparisons (A3) | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 14:27 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `c83d6f1d79ea177c` |
| 6 | Distance to Bayes-optimal | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 15:40 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `8fe78d82388594f4` |
| 7 | Published methods | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 17:32 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `197c9e6bb55b8939` |
| 8 | CostBench, check at 15% | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 18:12 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `9b4b005e88cd7bc4` |
| 9 | CostBench, check at 5% | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 18:22 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `ec7d22e81719e4b3` |
| 10 | CostBench, real-checker rates | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 18:30 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `dee19ceac5de4b0e` |
| 11 | Robustness to A1 and A3 | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 21:22 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `8d1697ded6c59e52` |
| 12 | FreshQA, two judge families | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 22:29 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `ed80ae97ee08a4e1` |
| 13 | Any tool can degrade | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 22:55 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `bd9b43cf250c0a4f` |
| 14 | Monitoring vs. buying | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-17 23:04 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `69198149c956150a` |
| 15 | Ablation | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-18 01:47 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `ef1a19fbe474e5ee` |
| 16 | Learning rho | `corrected_suite` | 2026-11-16 22:20 (`67a4132`) | 2026-11-18 08:53 | 2026-11-18 09:58 (`bef493c`) | pre-registered first | none | `3b1c939c344956b1` |
| 17 | Decision-value symmetry | `dvsym` | 2026-11-19 22:31 (`19df763`) | 2026-11-19 23:11 | 2026-11-19 23:38 (`c0b3889`) | pre-registered first | none | `e7fe8f0e905f88af` |
| 18 | Detectability and the boundary | `detect` | 2026-11-20 22:25 (`00218da`) | 2026-11-20 23:03 | 2026-11-21 00:02 (`b96e51a`) | pre-registered first | none | `6ff4d2805c3277c7` |
| 19 | Live tools, natural degradation | `D1` | 2026-11-20 22:25 (`00218da`) | 2026-11-21 02:13 | 2026-11-21 05:40 (`784f6bb`) | pre-registered first | none | `3c4792456d29776d` |
| 20 | Live tools, calibrated prior | `d1cal` | 2026-11-21 10:27 (`020effb`) | 2026-11-21 10:36 | 2026-11-21 10:37 (`294f33b`) | pre-registered first | none | `596bbe1b180259d6` |
| 21 | Exact step cost | `exactline` | 2026-11-20 22:20 (`2092d42`) | 2026-11-21 12:03 | 2026-11-21 12:27 (`c2f29ff`) | pre-registered first | none | `5373fd29f56e10b5` |
| 22 | Prior fix, simulator | `priorfix` | 2026-11-21 14:59 (`90ac478`) | 2026-11-21 17:10 | 2026-11-21 17:15 (`690e1db`) | pre-registered first | none | `0afb28554addb96f` |
| 23 | Prior fix, live tools | `priorfix` | 2026-11-21 14:59 (`90ac478`) | 2026-11-21 15:18 | 2026-11-21 17:15 (`690e1db`) | pre-registered first | none | `23f06a85f6bc8687` |
| 24 | Prior fix, CostBench | `priorfix` | 2026-11-21 14:59 (`90ac478`) | 2026-11-21 15:30 | 2026-11-21 17:15 (`690e1db`) | pre-registered first | none | `42ad41628c23563c` |
| 25 | Live tools, 200 seeds | `d1power` | 2026-11-21 17:27 (`3c29971`) | 2026-11-21 17:50 | 2026-11-21 18:49 (`5f6c416`) | pre-registered first | none | `ee0b059f84aedb97` |
| 26 | Gradual decline, changing checker | `drift` | 2026-11-21 19:21 (`078fb0c`) | 2026-11-21 19:57 | 2026-11-21 20:43 (`64197c8`) | pre-registered first | none | `10ac5875e5c4f96a` |
| 27 | Model family or accuracy (Study F) | `family` | 2026-11-21 22:22 (`8e8692b`) | 2026-11-21 22:35 | 2026-11-22 01:43 (`45a298a`) | pre-registered first | none | `7f383f4b5a62d7f6` |
| 28 | Larger local checkers repeat | `persist_larger` | 2026-11-25 23:18 (`01dfd7e`) | 2026-11-26 02:02 | 2026-11-26 19:06 (`3cae76b`) | pre-registered first | none | `98fc67237a58c10e` |
| 29 | Published methods given the cross-check | `core2x` | 2026-11-25 23:18 (`01dfd7e`) | 2026-11-26 14:48 | 2026-11-26 21:23 (`79400ee`) | pre-registered first | none | `48e7388ee51d5565` |
| 30 | False alarm on a changed correct answer | `persist_changed` | 2026-12-04 22:17 (`3ed645b`) | 2026-12-04 22:19 | 2026-12-07 22:44 (`86ccb2e`) | pre-registered first | none | `efe9d036dec01ac4` |
| 31 | gpt-oss-120b repeats on FreshQA | `persist_freshqa_api` | 2026-12-04 22:17 (`3ed645b`) | 2026-12-07 22:33 | 2026-12-07 22:44 (`86ccb2e`) | pre-registered first | none | `6816cff70d420b42` |
| 32 | FreshQA with the gpt-oss-120b checker | `freshqa_api` | 2026-12-07 22:56 (`291237a`) | 2026-12-07 23:04 | 2026-12-08 15:11 (`444b727`) | pre-registered first | none | `18a6c9a1f52512f3` |
| 33 | A1-A3 on real tools (Study M) | `realtools` | 2026-11-18 11:12 (`0219e29`) | 2026-11-18 13:17 | 2026-11-18 13:49 (`f8431b7`) | pre-registered first | `9bb2c47` +11/-0 | `b1902764b237bdb7` |
| 34 | A1 and A2 on new problems (Study M2) | `assumptions_ext` | 2026-11-19 23:42 (`925fac4`) | 2026-11-19 23:42 | 2026-11-20 21:30 (`cb69dab`) | pre-registered first | none | `048b0767ae10d45f` |
| 35 | False alarm on a different correct answer, three more checkers (Study C) | `changed_checkers` | 2026-12-14 23:37 (`8d0ad1b`) | 2026-12-14 23:44 | 2026-12-15 10:56 (`2dc3370`) | pre-registered first | none | `e0fe18e157694f65` |
