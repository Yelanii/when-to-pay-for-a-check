# When to Pay for a Check

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24435387.svg)](https://doi.org/10.5281/zenodo.24435387)

Code, data and pre-registered experiments for the article

> **When to Pay for a Check: Repeated False Alarms and the Monitor-or-Buy Decision for LLM Agents Under Silent Tool Degradation**
> Yelani Hanwella, Maninda Edirisooriya, Chathuni Gunasena, Lakshika Chandradeva and Achala Aponso

## Overview

An agent built on a large language model (LLM) pays for the tools it calls. A tool can **degrade silently**: it keeps
answering, but more of its answers are wrong, and no error is raised. The agent can pay a second model to check an
answer, but such checkers miss errors, raise false alarms and often repeat the same false alarm when asked again.
At each call the agent must decide whether to pay for a check, and whether to keep its current tool or switch to
another one.

This repository contains:

- a simulator of priced tools that degrade silently, with checkers that miss errors and repeat false alarms;
- live tool services backed by small local models, one of which is silently swapped to a weaker model during a run;
- a per-call decision rule that decides when to check, how to resolve a flag and when to switch, together with
  every baseline it is compared with;
- the analysis code (exact losses, identifiability and estimator bias);
- the plan of every experiment, written before it was run, the raw results of every run, and a script that
  replays them.

Everything runs on a CPU. No GPU and no model training are needed. No API key is needed either: the answers of
the one API-served model (gpt-oss-120b on Groq) are saved, and only collecting them again needs a Groq API key.

## Main findings

- Five LLM checkers (1.5B to 120B parameters) re-flagged 68 to 89% of their own false alarms on an identical answer, even
  when sampling, and two of the three checkers with enough false alarms to test also re-flagged a different correct
  answer (34 and 58%, Study C). This persistence makes check-and-retry more expensive. In the GSM8K agent, always
  checking and retrying failed 17 to 31% of tasks, and 87 to 96% of these failures ended on a false alarm. On the live
  model-backed tools, where a retry returns the same answer, the retrying rule failed 21% of tasks, mostly after correct
  flags on wrong answers, against 4.5% when every answer was checked and every flag was resolved by cross-checking on a
  second tool.
- Cross-checking worked when the second model was clearly more accurate; a follow-up pointed to accuracy rather
  than model family.
- Whether monitoring a cheap tool beats buying a reliable one depends on how much each call reveals about a
  degradation. In a pre-registered test, removing loud failures raised the rule's break-even premium against the
  reliable tool from about 33 to about 67%, whereas a much weaker checker raised it only to about 43%. With half of the
  failures loud, an agent that never paid for checks broke even at about 16%
  ([docs/REVISION_ANALYSES.md](docs/REVISION_ANALYSES.md), sections 10 and 11, gives the intervals).
- The rule stayed within 1.6% of the same rule given the checker's true error rates on the simulator, CostBench and
  the GSM8K agent. It also held up under shared mistakes, comparison errors, gradual decline and a changing checker.
- The rule did not always win. On FreshQA, where checks revealed little, it cost 12% more than buying the fresher tool.
  On live tools, even with labeled calibration, it was only 0.5% cheaper than never checking, and cross-checking every
  call had a lower mean loss. On the simulator, never checking cost about as much as the rule, or slightly less, once it
  used the rule's switch test; paid checks lowered the loss where no failure was loud
  ([docs/REVISION_ANALYSES.md](docs/REVISION_ANALYSES.md), section 11).
- Thirty-five experiments were pre-registered, with 104 hypotheses: 46 of the 60 core hypotheses and 30 of the 44
  follow-up hypotheses were confirmed. Fourteen of these experiments repeat earlier runs, with the first results already
  seen, and only the second results are counted ([docs/REPEATED_EXPERIMENTS.md](docs/REPEATED_EXPERIMENTS.md) shows both).
  [docs/EXPERIMENTS.md](docs/EXPERIMENTS.md) lists every experiment with its plan, seeds, hypotheses and saved results,
  and the pre-registered tests that are not counted.

## Repository layout

```
ereplan/            Python package: simulator, live tools, the decision rule, baselines and analysis
experiments/        one script per pre-registered experiment
tools/              data-building and analysis scripts
tests/              unit tests
data/               benchmark data and cached model answers
results/            one folder per run, with report.md and the raw rows (see results/README.md)
preregistration/    the plan of every experiment, written before it was run
docs/               the list of experiments (EXPERIMENTS.md), the first and second results of the repeated experiments
                    (REPEATED_EXPERIMENTS.md), when each was pre-registered (PREREG_TIMELINE.md), how to
                    reproduce each result (REPRODUCING.md), and the revision notes (OBSERVATION_MODEL.md,
                    MONITORING_DECOMPOSITION.md, REVISION_ANALYSES.md)
reproduce_paper.py  replays a sample of every reported experiment and compares the numbers
check_local.py      checks the data files, Python packages and Ollama models on this machine
LICENSE             MIT License for the source code
CITATION.cff        how to cite this repository
```

The main modules of `ereplan/`:

| Module                                                    | Contents                                                                                                                              |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `crosscheck.py`                                           | The proposed rule (`Rule_v5_x`): learns the checker's catch and false-alarm rates without labels and resolves flags by cross-checking |
| `selfcal.py`, `strategies.py`, `estimator.py`             | The switch line, the check criterion and the windowed estimate of each tool's success rate that the rule builds on                    |
| `env.py`, `runner.py`, `config.py`                        | The simulator: tools, prices, degradation scenarios and checkers                                                                      |
| `tools_live.py`, `agent_live.py`                          | Live tool services backed by local models, and the agent that uses them                                                               |
| `realagent.py`                                            | GSM8K agent in which a local model plans the tool calls and real models check the results                                             |
| `litbaselines.py`, `outside_baselines.py`, `bayes_opt.py` | Baselines adapted from published methods, and a Bayes-optimal comparator                                                              |
| `theory.py`, `theory_check.py`                            | Exact losses of checking under repeated false alarms, checked against the simulator                                                   |

The proposed rule is used with the corrected check criterion (`EREPLAN_NETPV=1`) in every result reported in the
paper. The experiment scripts set this themselves.

## Installation

Python 3.11 or later is required.

```bash
git clone https://github.com/Yelanii/when-to-pay-for-a-check.git
cd when-to-pay-for-a-check
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell
# source .venv/bin/activate         # macOS or Linux
pip install -r requirements.txt
```

## Quick check

Run these from the repository root:

```bash
python check_local.py          # data files (SHA-256), Python packages and available Ollama models
python -m pytest -q            # unit tests, about 2 minutes
python reproduce_paper.py      # replays every simulated and replayed experiment in the paper, a few minutes
```

`reproduce_paper.py` re-runs a random sample of the saved runs of each experiment and compares every number with the
saved value. No model is needed, because every model answer used by the experiments is cached in `data/processed/`.
Four experiments use CostBench task routes, which are not distributed with this repository (see Data). Without them
the script ends with `22 of 22 experiments reproduced exactly. 4 skipped`; after building them with one command
([docs/REPRODUCING.md](docs/REPRODUCING.md), step 0) it ends with `26 of 26 experiments reproduced exactly.`

To re-run complete experiments, see [docs/REPRODUCING.md](docs/REPRODUCING.md).

## Models

The experiments with real models used [Ollama](https://ollama.com) with these models (4-bit quantized, as
distributed by Ollama): `qwen2.5:1.5b`, `qwen2.5:3b`, `phi4-mini`, `llama3.1:8b` and `llama3.2:3b`. They are needed
only to collect new model answers. All runs were made on a laptop with an Intel Core i7-10510U CPU, 16 GB of RAM
and Windows 11, with Python 3.13 and Ollama 0.40.16, and without a graphics processor.

## Data

| Dataset | Used for | File | Source and license |
|---|---|---|---|
| GSM8K | Maths word problems for the model-backed tools and checkers | `data/raw/gsm8k_test.jsonl` | Cobbe et al. (2021), [openai/grade-school-math](https://github.com/openai/grade-school-math), MIT (`data/raw/GSM8K_LICENSE.txt`) |
| FreshQA | Stale knowledge: 574 question pairs from two snapshots, 89 with a changed answer | `data/processed/freshqa_staleness.json` | Vu et al. (2024), [freshllms/freshqa](https://github.com/freshllms/freshqa), snapshots of 24 Nov 2025 and 21 Apr 2026, Apache-2.0 (`data/raw/FRESHQA_LICENSE.txt`; changes in `data/raw/FRESHQA_SOURCE.txt`) |
| CostBench | Task routes and tool prices; the degradation is added in this work | Not included: `tools/costbench_routes.py` builds `data/processed/costbench_routes.json` | Liu et al. (2026), [jiayujeff/costbench](https://github.com/jiayujeff/costbench), commit 6424069. The CostBench repository has no licence file, so the routes are not redistributed |

Cached model answers and checker verdicts are in `data/processed/` (`llm_cache_*.json`, `d1_cache_*.json`,
`d1_table.json` and `freshqa_judge_*.json`). `data/MANIFEST.json` records the SHA-256 hash of every data file,
including the CostBench routes, so `python check_local.py` confirms that a rebuilt file is identical to the one used.

## Pre-registration

Each experiment was planned in a file in [`preregistration/`](preregistration/README.md) before it was run. Development
and tuning used separate seeds. The public commit history starts on 12 November 2026. It shows the order of plan and run
for every reported experiment except experiment 1, which was run before that date
([docs/PREREG_TIMELINE.md](docs/PREREG_TIMELINE.md)).

Fourteen experiments repeat earlier runs. The check criterion of the first runs left out the cost of resolving a true
catch, so these experiments were run again with the corrected criterion and fresh seeds, after the first results had been
seen. The article counts only the second results, and [docs/REPEATED_EXPERIMENTS.md](docs/REPEATED_EXPERIMENTS.md) shows
both.

## License

The source code is released under the [MIT License](LICENSE). Data files keep the licences of their sources,
listed in the Data section. [`CITATION.cff`](CITATION.cff) and [`.zenodo.json`](.zenodo.json) hold the citation and archive
metadata of this repository.

## Citation

**Version that matches the article: release v1.5.3**
DOI: [10.5281/zenodo.24435387](https://doi.org/10.5281/zenodo.24435387) (all versions, always opens the newest release)

To cite the article:

```
Y. Hanwella, M. Edirisooriya, C. Gunasena, L. Chandradeva and A. Aponso, "When to Pay for a Check: Repeated False
Alarms and the Monitor-or-Buy Decision for LLM Agents Under Silent Tool Degradation," manuscript, 2026.
```

To cite this code and data:

```
Y. Hanwella, "When to pay for a check," Zenodo, release v1.5.3, 2026, doi: 10.5281/zenodo.24435387.
```

| Release | DOI | Status |
|---|---|---|
| **v1.5.3** | newest release on Zenodo | **Matches the article** (35 experiments, 104 hypotheses) |
| v1.5.2 | 10.5281/zenodo.25595626 | Superseded: same experiments and results, without the analysis script named below |
| v1.5.1 | 10.5281/zenodo.25225688 | Superseded: same experiments and results, with older documentation and without the analysis scripts of v1.5.2 |
| v1.5.0 | 10.5281/zenodo.25223653 | Superseded: same code and results, without the cross-experiment correction script |
| v1.0.0 to v1.4.0 | - | Superseded, kept on GitHub for the record only |
| All versions | [10.5281/zenodo.24435387](https://doi.org/10.5281/zenodo.24435387) | Always resolves to the newest release |

New in v1.5.3: `tools/same_switch_test.py` with its output `results/same_switch_test.json` (Sections VII-A2, VII-C5 and
VII-E of the article). The code of the experiments, the data and the earlier results did not change.

New in v1.5.2: five analysis scripts with their output (`tools/repeated_experiments.py`, `tools/distinct_steps.py`,
`tools/failures_by_cause.py`, `tools/gsm8k_failures.py` and `tools/break_even_intervals.py`).

## Contact

Yelani Hanwella, School of Computing, Informatics Institute of Technology (IIT), Colombo, Sri Lanka
(yelani.20221523@iit.ac.lk). This work was carried out as a final-year project for the BSc (Hons) in Computer Science
at IIT, in affiliation with the University of Westminster.
