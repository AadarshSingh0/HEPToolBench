# HEPToolBench v1.2.2 result package

Scoring policy `B1_W1_S1R_C2` (the v1.2.1 policy plus scorer rules A, B and C1 to C9), on 42 deployments x 31 tasks (1,302 records) and the ten-model, five-repeat stability study (1,550 records). The main and stability data are the archived v1.2.1 responses rescored with the v1.2.2 scorers; no model was rerun to produce them. Rescoring the archived responses with the scorers in this release gives the same score and pass value as the CSVs for every rescored record (1,299 main and 1,550 stability records), and the same `strict_passed` wherever the scorer reports one. Rebuilding the CSVs from the pre-C8/C9 v1.2.2 CSVs with that rescore reproduces both byte for byte. The 3 Sarvam-105B records without an archived response are carried from v1.2.1, except `benchmark_recommendation_018`, whose rule A change is derived from its stored failure modes (see `data/rescore_diff_v121_to_v122_A-C7.csv`). Three new studies made new model calls: the field-list ablation (`ablation/`), the iterative baseline (`iterative/`, which also ran MadGraph) and the context-window check (`context/`).

This package holds labels, scores, counts, hashes, scripts and documentation. It contains no model response text; the answers of the 30 locally served deployments are in `../heptoolbench_v1_2_4_local_responses/` (added in v1.2.4). The exception is `taxonomy/probe_classification.csv`, whose `notes` column quotes short fragments of the 100-generation probe: 393 fragments of at most 40 characters each, several per run. That probe is already public in `../freeform_ttbar_qwen2_5_coder_7b_100/`. `REDACTIONS.md` lists every file whose bytes differ from the authors' working copy, and why. `CHECKSUMS.sha256` covers every other file in the package.

## Added in v1.2.3

`iterative_E/` adds run E, the documentation-and-feedback study: the 30 locally served deployments x 5 native MadGraph tasks, up to five answers per task with MadGraph feedback, and the stricter success rule S2 fixed in advance. It made new model calls and ran MadGraph. Every other file of this package is unchanged from v1.2.2, except this README, `REDACTIONS.md` (a new section for `iterative_E/`) and `CHECKSUMS.sha256`.

## Changed in v1.2.4

- **Answers:** the answers of the 30 locally served deployments to the structured tasks, the field-list ablation and run E are released next to this package, in `../heptoolbench_v1_2_4_local_responses/`. Its `rescore_public_responses.py` rescores them with the public scorers and compares them with the CSVs of this package.
- **Two figure labels:**
  - Figure 1: the legend says `Pass fraction` instead of `Strict pass fraction`.
  - Figure 5, panel (b): it says `Passes (of 28)` and `(b)  Pass count, same five runs` instead of `Strict passes (of 28)` and `(b)  Strict pass count, same five runs`.
  - `paper_a/scripts/fig1.py` and `fig5.py` were changed and run again. This rewrote `paper_a/figures/fig1_capability_overview.pdf` and `.png` and `fig5_stability.pdf` and `.png`; the plotted values are unchanged.
- **Other files:** every other file of this package is unchanged from v1.2.3, except this README, `iterative_E/README.md` and `CHECKSUMS.sha256`.

## What changed from v1.2.1

**Scorer rules.** The scorers in `local_llm_benchmark/tasks/*/tests/score.py` are changed for 23 tasks. Each check below is tied to the prompt or input line that states it, and the tests are in `local_llm_benchmark/tests/test_v122_contract_corrections.py`.
- **A:** an open-ended field whose expected value the prompt does not state (a status, error type, failure stage or next action) is scored for being present and well formed. Its exact value is not scored; the old check is kept as an unweighted diagnostic.
- **B:** `pythia_config_010` accepts the bare setting name `PartonLevel:MPI`.
- **C1:** in the structured debugging tasks, the corrected process must be a whole line, not a substring.
- **C2:** in `mg_basic_003` and `mg_debug_003`, the stated `import model sm`, `define p` and `define j` lines decide pass or fail.
- **C3:** in the structured process and workflow tasks, the stated output directory and `nevents` decide pass or fail, and a missing `nevents` is no longer filled with 10000.
- **C4:** in `mg_runcard_structured_004` and `mg_workflow_structured_005`, every schema field must be present; missing fields are no longer filled by builder defaults.
- **C5:** `lhe_sanity_012` requires the exact `status` and `failure_stage` values stated in the prompt.
- **C6:** `scan_plan_014` requires a true boolean for `inclusive_endpoints`.
- **C7:** `mg_basic_001` requires the stated output directory `DY_ee`.
- **C8:** the structured builder receives the canonical value of each categorical field that passed its check (for example `Pythia8` for `pythia8`).
- **C9:** the model name is compared ignoring case, spaces, hyphens and underscores.

Effect: main passes 544 (v1.2.1) -> 735 of 1,302, and stability passes 602 -> 809 of 1,550. Matched native/structured pairs: native 21/210 (mean 0.418), structured 171/210 (mean 0.906).

**Size metadata.** In `paper_a/scripts/build.py`, Gemma 4 E2B and E4B use their total parameter counts with embeddings (5.1B and 8B). Gemma 4 26B (26B-A4B) and Qwen3.5 35B (35B-A3B) are marked as mixture-of-experts. This changes only the size analysis: the size Spearman rho moves from 0.732 to 0.739, and the mid-size and floor groups change. No score or pass changes.

## Folders

| folder | contents | supports | regenerate |
|---|---|---|---|
| `data/` | v1.2.2 main CSV (42 x 31) and stability CSV (10 x 31 x 5); `rescore_diff_v121_to_v122_A-C7.csv` (records changed by rules A, B and C1 to C7 relative to v1.2.1); `rescore_diff_v122_pre_to_post_C8C9.csv` (records changed by C8 and C9) | every result in the paper | rescore the archived responses with `runners/evaluate_submission.py` (the full response archive is not in the repository; the answers of the 30 local deployments are in `../heptoolbench_v1_2_local_native_responses/` and `../heptoolbench_v1_2_4_local_responses/`, whose `rescore_public_responses.py` rescores them) |
| `paper_a/` | the v1.2.1 Paper A pipeline with the v1.2.2 data file names and the size-metadata fix; `scripts/numbers.json` (every number quoted in the text); `tables/` (`tab:leaderboard`, `tab:pairs`, `tab:sizeclass`, `tab:replicates`, `tab:debug`, `tab:pertask`); `figures/` (Figures 1 to 5); `figure_data/` | the leaderboard, matched pairs, size, debugging and stability results; the per-task table | `cd paper_a/scripts`, then run `build.py`, `paper_numbers.py`, `make_tables.py`, `fig1.py` to `fig5.py` and `export_figure_data.py` in that order (with `MPLBACKEND=Agg`); for the per-task table, `python make_pertask.py ../data/HEPToolBench_v1_2_2_42deployments_31tasks.csv task_table_rows.tex ../tables/table_pertask.tex` |
| `audit/` | `audit_contract_v121.csv`: blind classification of every v1.2.1 scorer check as stated, derivable or unstated in the prompt and inputs, with the quoted prompt or input line; `audit_contract_v121.md`, the same in readable form; `AUDIT_FREEZE.txt` | the scorer-contract audit that motivates rules A to C9 | none (hand classification, frozen 2026-12-23) |
| `symmetric/` | the frozen extraction rule (`extract_native.py`, `diagnostics.py`, `RULES.md`, `FREEZE.txt`), its 31 tests, and `symmetric_records.csv` (each matched-pair record scored officially, strictly and with tolerant extraction) | the symmetric rescoring of the matched pairs | tests: `python symmetric/test_extract_native.py` (run from the repository; part 3 calls `runners/evaluate_submission.py`) |
| `ablation/` | the five frozen field-list prompts, their diffs against the native prompts, the exact sent prompts, the builder code that defines the field lists, `FREEZE.txt`, `ablation_records.csv` (native, field-list and structured results per deployment and task) and `hosted_decisions.json` (why nine hosted deployments were not run) | the field-list ablation (native + field list) | prompts: `python ablation/scripts/build_prompts.py` writes `ablation/prompts/` (it overwrites the released copies) |
| `iterative/` | the MadGraph-feedback iterative baseline: harness, docs block (`docs_block.txt`: from MadGraph5_aMC@NLO 3.5.12 (2025-10-30), its own `help` output, the default run_card.dat and the launch switch menu, copied verbatim with ANSI colour codes removed), prompt and feedback templates, the ten frozen prompts, `RULES.md`, `RULES_A6.md`, `FREEZE.txt`, `FREEZE_A6.txt`, scoring and report scripts, `iterative_records.csv` (frozen rule), `iterative_records_S2.csv` (stricter rule S2) and `final_artifact_classes.csv` (hand-reviewed classes of the final failing artifacts) | the iterative baseline and its S2 sensitivity analysis | not from this package: the scripts need the model responses, MadGraph logs and a MadGraph installation, which are not released. Local paths are shown as placeholders (see `REDACTIONS.md`) |
| `iterative_E/` | run E (added in v1.2.3): `records_E.csv` (one row per answer), `classes_E.csv` (hand-reviewed classes of the S2 successes that fail the scorer), `infra_calls_E.csv` (the timed-out calls), `REPORT_E.md`, `FINAL_SUMMARY_E.md`, `DECISIONS.md`, `FREEZE_E.txt`, `frozen/` (rules with Addendum 1, models, generation settings, prompts and templates) and `scripts/`; `README.md` says how run E differs from `iterative/` | the documentation-and-feedback study on 30 deployments | `cd iterative_E && python3 -B scripts/report_E.py`, then compare `regenerated/REPORT_E.md` and `regenerated/FINAL_SUMMARY_E.md` with the shipped files (identical). The scoring and classification scripts need the local run folders with the MadGraph logs, which are not released. The answers themselves are in `../heptoolbench_v1_2_4_local_responses/iterative_E/` (468 of 476), whose script rescores the official and tolerant columns of `records_E.csv` |
| `context/` | `context_audit.csv`, `b2_context_rerun_records.csv` and a README with the summary table | the context-window sensitivity check | not from this package (needs the Ollama metadata and a rerun) |
| `taxonomy/` | `cohort_v122.py` and `cohort_v122.csv` (native error taxonomy for the 336 native-task records, re-derived for v1.2.2 from `../heptoolbench_v1_2_1_correction/taxonomy/record_level_classification_42x31.csv`); `probe_classify.py` and `probe_classification.csv` (the probe classified against its own prompt); `fig_taxonomy.py` and the figure | the native error taxonomy figure | `python taxonomy/cohort_v122.py`, `python taxonomy/probe_classify.py` (both reproduce their CSV byte for byte), then `MPLBACKEND=Agg python taxonomy/fig_taxonomy.py` |
| `stats/` | `family_tests.py` and `family_tests_output.txt`: exact one-sided Wilcoxon tests per deployment and per model family | Table 14 (family-level tests) | `python stats/family_tests.py > stats/family_tests_output.txt` |
| `config/` | `deployment_config.csv` (one row per deployment: model digest, quantisation, context window, generation and reasoning settings, system prompt, endpoint, run ids, dates), `deployment_config_notes.md` and `HARDWARE_REPORT.md` (the inference server and the runner) | the deployment and hardware description | none (assembled from run records and read-only server queries) |

## Reproducibility notes

- The taxonomy figure was drawn with matplotlib 3.11.2. Redrawing it with another version, or with a different default font, gives the same bars and counts but different bytes.
- `numbers.json` and the tables are regenerated from `data/`. Re-running the pipeline overwrites them in place.
- Frozen records: `symmetric/FREEZE.txt`, `ablation/FREEZE.txt`, `iterative/FREEZE.txt`, `iterative/FREEZE_A6.txt` and `audit/AUDIT_FREEZE.txt`. Seven checked lines fail in this package, because of the path and address redactions listed in `REDACTIONS.md`. Every other checked line passes.
- `iterative_E/FREEZE_E.txt` (added in v1.2.3): 15 of its 57 checked lines pass in `iterative_E/`. Two fail because of the path redactions listed in `REDACTIONS.md`. The other 40 name files outside that folder, and `iterative_E/README.md` lists where they are.
- `config/deployment_config.csv`, `deployment_config_notes.md` and the data CSVs record the loopback proxy endpoint on the runner, as v1.2.1 did.

Python 3.10 or newer. `paper_a/` and `taxonomy/fig_taxonomy.py` need pandas, numpy, scipy and matplotlib; the other scripts use the standard library.
