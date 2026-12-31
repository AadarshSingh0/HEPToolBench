# Run E: documentation-and-feedback study on 30 local deployments

Run E gives each of the 30 locally served deployments (`frozen/models_E.json`) the five native MadGraph tasks (`mg_basic_001`, `mg_basic_002`, `mg_basic_003`, `mg_runcard_004`, `mg_workflow_005`), with the MadGraph documentation block in the first message.

**How a task is run:**
- MadGraph executes every answer through the harness in `../iterative/`.
- If the answer is not an S2 success, the end of the MadGraph output is sent back and the model answers again.
- A unit (deployment x task) stops at its first S2 success or after five answers.
- **S1** is the frozen A3 rule: the harness reports a MadGraph success.
- **S2** is the stricter rule of `../iterative/RULES_A6.md`: S1, plus no degenerate run and no `Command ... not recognized` line.

**Conditions** (`frozen/RULES_E.md`):
- D = answer 1, with the documentation only;
- S1cap3 and S2cap3 = the first S1 or S2 success within three answers, otherwise answer 3;
- S2cap5 = the first S2 success within five answers, otherwise answer 5 (the primary condition).

These are compared with the native one-shot (C1) and structured (C4) results of `../data/`. The run made new model calls (Ollama on host B, `../config/HARDWARE_REPORT.md`) and ran MadGraph. It is a new, unseeded run.

## How run E differs from the first run in `../iterative/`

| | `../iterative/` (A3, with the S2 analysis A6) | `iterative_E/` (run E) |
|---|---|---|
| deployments | 10 | 30 |
| answers per task | up to 3 | up to 5 |
| success rule | S1 drove the conversations; S2 came after, as a sensitivity analysis | S2, fixed in advance as the primary rule; S1 is also recorded |
| time limit per model call | 6000 s (`../iterative/RULES.md`) | 30 min, one retry, then `infra_fail` (`frozen/RULES_E.md`) |

**What is shared:** the prompts, documentation block, feedback template and MadGraph harness are those of the first run, and `FREEZE_E.txt` pins them to the A3 hashes. The generation settings follow A3 (`frozen/generation_settings_E.json`, `frozen/RULES_E.md`).

**Analysis rule for `infra_fail` units:** Addendum 1 of `frozen/RULES_E.md`. It was added during the run, after the first timeouts and before any analysis (`DECISIONS.md` E-D8). It replaced the frozen rule of section 6, which left an `infra_fail` unit out of every condition; `frozen/RULES_E_v1_0fdc3d66.md` is the rule file as first frozen.
- A call that is aborted twice at 30 minutes makes the unit an `infra_fail` at that answer k.
- The unit is left out only of the conditions that need answer k. C1 and C4 are compared on the same units.
- A sensitivity analysis counts every `infra_fail` as a failure.
- 10 units ended this way. They are listed in `REPORT_E.md` section 7 and `infra_calls_E.csv`.

## Files

| file | contents |
|---|---|
| `records_E.csv` | One row per answer (476), plus one row per `infra_fail` answer (10). Per row: the scores in the tolerant and official views; S1, S2 and the MadGraph outcome; context-retry, CPU-fallback and infra flags; token counts; hashes. No response text. |
| `classes_E.csv` | The 43 S2cap5 final answers that are S2 successes but fail the tolerant scorer. Each has its class (a) to (e) of `../iterative/RULES_A6.md` after hand review, and a one-line reason. |
| `infra_calls_E.csv` | The 20 failed call tries of the 10 `infra_fail` answers: failure mode, wall time and context size. Exported from the local call logs. |
| `REPORT_E.md`, `FINAL_SUMMARY_E.md` | The report (main table, per-deployment table, exact Wilcoxon tests, sensitivity analysis, passes gained and lost, the A3 comparison, exclusions) and its summary. |
| `DECISIONS.md` | Every deviation and decision, with its time. |
| `FREEZE_E.txt` | The frozen record, written before the first model call. |
| `frozen/` | `RULES_E.md` (with Addendum 1); `RULES_E_v1_0fdc3d66.md` (as frozen, before Addendum 1); `models_E.json`; `generation_settings_E.json`; `docs_block.txt`, `prompt_template.txt`, `feedback_template.txt` and `prompts/` (identical to `../iterative/`). |
| `scripts/` | `e_common.py`; `score_E.py` (writes `records_E.csv`); `classify_E.py` (writes `classes_E.csv`); `report_E.py` (writes the report and the summary). |

## Regenerate the report

```
cd local_llm_benchmark/results/heptoolbench_v1_2_2/iterative_E
python3 -B scripts/report_E.py
cmp regenerated/REPORT_E.md REPORT_E.md && cmp regenerated/FINAL_SUMMARY_E.md FINAL_SUMMARY_E.md
```

`report_E.py` writes `regenerated/REPORT_E.md`, `regenerated/FINAL_SUMMARY_E.md` and `regenerated/tests_E.json`. You can pass another output folder as its argument. It needs Python 3.10 or newer and the standard library only.

It reads these files:
- from this folder: `records_E.csv`, `classes_E.csv`, `infra_calls_E.csv`, `DECISIONS.md` and `frozen/models_E.json`;
- from the package: `../data/HEPToolBench_v1_2_2_42deployments_31tasks.csv`, `../symmetric/symmetric_records.csv`, `../iterative/iterative_records.csv` and `iterative_records_S2.csv`, and `../stats/family_tests.py` (its functions are loaded without running the script) with `family_tests_output.txt`.

**Rerunning the scoring and the classification is not possible from this package.** `score_E.py` and `classify_E.py` need `raw/`, which holds the model responses, MadGraph logs and kept cards and is not released. Both stop if it is absent. `classify_E.py` also reads the hand-review file, whose content is the `class` and `reason` columns of `classes_E.csv`. With the authors' local copies of these files, the released scripts reproduce `records_E.csv` and `classes_E.csv` byte for byte. The run driver, which made the model calls, is not included; the first run's driver was not released either.

**The answers themselves have been public since v1.2.4.** They are in `../../heptoolbench_v1_2_4_local_responses/iterative_E/`.
- 468 of the 476 answers are released. The other 8 are listed, with the reason, in that folder's `not_released.csv`.
- `rescore_public_responses.py` there reproduces the official and tolerant score, pass and failure-mode columns of `records_E.csv`.
- S1, S2 and the MadGraph columns need the MadGraph logs, so they cannot be checked from the release.

## Frozen record

Run in this folder, `grep -v '^#' FREEZE_E.txt | sha256sum -c` checks 57 lines:
- **15 pass.**
- **2 fail because of path redactions:** `frozen/RULES_E.md` and `frozen/RULES_E_v1_0fdc3d66.md`. Both are listed in `../REDACTIONS.md`.
- **40 name files outside this folder.** These are frozen copies of code and analysis inputs, and the live files at placeholder paths.
  - 24 are identical to files elsewhere in this repository: the five native task scorers, `runners/evaluate_submission.py`, `runners/ollama_http_transport.py`, `../symmetric/extract_native.py`, `../stats/family_tests.py`, and the data, symmetric and config CSVs.
  - 10 are the sources of files shipped redacted in `../iterative/` (listed in `../REDACTIONS.md`).
  - 6 are not in the repository: the A3 run driver, the MadGraph configuration snapshot and the DY run-card template.

Local paths are shown as placeholders:
- `<WORK>`: the run E working folder;
- `<MG_RUNS>`: the MadGraph run folder;
- `<HTB_RESTORE>`, `<DATA_VOLUME>` and `<PATCH_DIR>`: as in `../REDACTIONS.md`.
