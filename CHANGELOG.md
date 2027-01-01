# Changelog

## [1.2.5] - 2027-01-01

Publishes the answers behind the hosted-model results, the stability study and
the B2 context rerun in
`local_llm_benchmark/results/heptoolbench_v1_2_5_responses/`, and adds the
script for the common-rule figure and tables of the revised paper. With this
release, the scores in the paper can be recomputed from public files, except
those of three Sarvam-105B answers that were never saved, eight run E answers
that repeat a local file path, and the first ten-model iterative study. This
changes the v1.2.4 rule that hosted-model answers are not released. No score,
scorer, prompt, task or result CSV changed, and no model was called.

- **2,043 answers.** Each is the answer that was scored, copied byte for byte:
  - 369 of the 372 answers of the 12 hosted deployments on all 31 tasks;
  - all 1,550 answers of the ten-model, five-repeat stability runs;
  - 124 answers of the B2 context rerun (4 local deployments at `num_ctx`
    32768).
- **Other files in the folder:** `manifest.csv`, `not_released.csv`,
  `repeated_native_common_rule.csv`, `rescore_public_responses.py`,
  `README.md` and `CHECKSUMS.sha256`.
- **3 answers are not released:** the 3 Sarvam-105B answers that were never
  saved (`benchmark_recommendation_018`, `mg_basic_002`, `mg_runcard_004`).
- **Still private:** the 8 run E answers with a local file path, MadGraph logs,
  run folders, feedback messages, thinking text, raw API responses and the
  answers of the first ten-model iterative study.
- **`rescore_public_responses.py`** rescores the new answers with the public
  scorers and compares them with the main CSV, the stability CSV,
  `b2_context_rerun_records.csv` and `symmetric_records.csv`. It also rescores
  the strict view of the 300 matched local answers released earlier, and
  reproduces the matched-unit totals in the strict, tolerant and benchmark
  views.
  - Every score and pass value is reproduced.
  - For 202 hosted answers the main CSV has empty failure modes where the
    scorer reports some. The script lists them; the CSV is not changed. Scores
    and passes are not affected.
- **`repeated_native_common_rule.csv`:** the 250 repeated answers of the five
  matched native tasks, scored officially and with the unchanged
  `extract_native()`: 9 pass under the benchmark rule and 11 under the tolerant
  view.
- **`paper_a/scripts/make_common_rule.py`** prints Tables 5, 6 and 11 and draws
  Fig. 5 of the revised paper (`paper_a/figures/fig2_interface_effect_common_rule.png`),
  with both forms cleaned in the same way. Its output is saved as
  `paper_a/scripts/common_rule_output.txt`. `fig2.py` and its figure are
  unchanged; `fig2.py` uses the benchmark rule.
- **READMEs:** the sentences that said hosted answers or model responses are
  not released are corrected where this release makes them untrue, in the
  package `README.md`, `context/README.md`, the v1.2.4 folder's `README.md`
  (its `CHECKSUMS.sha256` is updated) and `local_llm_benchmark/results/README.md`.
- **Other changed files:** the version and metadata files only. These are this
  changelog, `CITATION.cff`, `local_llm_benchmark/VERSION`, `MANIFEST.sha256`,
  the package `CHECKSUMS.sha256`, and the current-release lines of `README.md`,
  `local_llm_benchmark/README.md` and `local_llm_benchmark/results/README.md`.
  `.gitignore` also gets an exception so that the new folder can be committed.

v1.2.4, v1.2.3, v1.2.2, v1.2.1, v1.2 and their tags are preserved unchanged.

## [1.2.4] - 2026-12-31

Publishes the answers of the 30 locally served deployments in
`local_llm_benchmark/results/heptoolbench_v1_2_4_local_responses/`. This
changes the rule of v1.2.2 and v1.2.3 that no response text is released, for
the locally served deployments only. No score, scorer, prompt, task or result
CSV changed, and no model was called.

- **1,308 answers.** Each is the answer that was scored, copied byte for byte:
  - 600 answers to the 20 structured main-suite tasks;
  - 90 answers to the 3 structured debugging tasks;
  - 150 answers to the 5 field-list tasks;
  - 468 of the 476 answers of run E.
- **Other files in the folder:** the prompts of the 23 structured tasks,
  `manifest.csv`, `not_released.csv`, `known_differences.csv`,
  `rescore_public_responses.py` and `CHECKSUMS.sha256`.
- **8 answers of run E are not released.** They contain a local file path
  that the model copied from the MadGraph feedback.
- **Still private:** hosted-model answers, MadGraph logs, run folders, the run E
  feedback messages and thinking text.
- **`rescore_public_responses.py`** rescores these answers and the 240 native
  answers with the public scorers and compares them with the published CSVs.
  - Every score and pass value is reproduced.
  - In 99 rows of the main CSV the failure modes do not describe the scored
    answer. All of them are answers from a targeted repair, a full rerun or a
    full run added to the roster. `known_differences.csv` lists them. Scores
    and passes are not affected.
- **Paper A figure labels:**
  - Figure 1's legend says `Pass fraction` instead of `Strict pass fraction`.
  - Figure 5's panel (b) says `Passes (of 28)` and `(b)  Pass count, same five
    runs` instead of `Strict passes (of 28)` and `(b)  Strict pass count, same
    five runs`.
  - `fig1.py` and `fig5.py` were changed and run again, and their four figure
    files were regenerated. The plotted values are unchanged.
- **READMEs:** the sentences that said no response text is released are
  corrected where they are no longer true. This applies to the package
  `README.md` and `iterative_E/README.md`.
- **Other changed files:** the version and metadata files only. These are this
  changelog, `CITATION.cff`, `local_llm_benchmark/VERSION`, `MANIFEST.sha256`,
  the package `CHECKSUMS.sha256`, and the current-release lines of `README.md`,
  `local_llm_benchmark/README.md` and `local_llm_benchmark/results/README.md`.
  `.gitignore` also gets an exception so that the new folder can be committed.

v1.2.3, v1.2.2, v1.2.1, v1.2 and their tags are preserved unchanged.

## [1.2.3] - 2026-12-30

Adds run E, the documentation-and-feedback study, in
`local_llm_benchmark/results/heptoolbench_v1_2_2/iterative_E/`. Nothing else
changed. The scorers, prompts, tasks, result CSVs and every other v1.2.2 file
are byte-identical to v1.2.2. The exceptions are the version and metadata
files: this changelog, `CITATION.cff`, the current-release lines of
`README.md`, `local_llm_benchmark/README.md`, `local_llm_benchmark/results/README.md`
and `local_llm_benchmark/VERSION`, the package `README.md` and `REDACTIONS.md`,
`MANIFEST.sha256` and the package `CHECKSUMS.sha256`.

- Run E covers the 30 locally served deployments x 5 native MadGraph tasks,
  with up to five answers per task and MadGraph feedback. The stricter success
  rule S2 was fixed in advance. The analysis rule for timed-out calls was
  revised during the run, after the first timeouts and before any analysis
  (Addendum 1 of the run rules). The run made new model calls and ran
  MadGraph.
- `iterative_E/` holds the per-answer records, the hand-reviewed classes, the
  report and its summary, the decisions log, the frozen record and rules, and
  the scripts. `scripts/report_E.py` regenerates the report from the package
  alone. No model response text is included.

v1.2.2, v1.2.1, v1.2 and their tags are preserved unchanged.

## [1.2.2] - 2026-12-27

Scorer corrections (policy `B1_W1_S1R_C2`). The scorers of 23 tasks change, and
each check is tied to the prompt or input line that states it. Tests are in
`local_llm_benchmark/tests/test_v122_contract_corrections.py`.

- **A:** an open-ended field whose expected value the prompt does not state (a
  status, error type, failure stage or next action) is scored for being present
  and well formed. The old exact-value check is kept as an unweighted diagnostic.
- **B:** `pythia_config_010` accepts the bare setting name `PartonLevel:MPI`.
- **C1:** in the structured debugging tasks, the corrected process must be a
  whole line, not a substring.
- **C2:** in `mg_basic_003` and `mg_debug_003`, the stated `import model sm`,
  `define p` and `define j` lines decide pass or fail.
- **C3:** in the structured process and workflow tasks, the stated output
  directory and `nevents` decide pass or fail; a missing `nevents` is no longer
  filled with 10000.
- **C4:** in `mg_runcard_structured_004` and `mg_workflow_structured_005`, every
  schema field must be present; missing fields are no longer filled by builder
  defaults.
- **C5:** `lhe_sanity_012` requires the exact `status` and `failure_stage`
  values stated in the prompt.
- **C6:** `scan_plan_014` requires a true boolean for `inclusive_endpoints`.
- **C7:** `mg_basic_001` requires the stated output directory `DY_ee`.
- **C8:** the structured builder receives the canonical value of each
  categorical field that passed its check (for example `Pythia8` for `pythia8`).
- **C9:** the model name is compared ignoring case, spaces, hyphens and
  underscores.

Effect: main passes 544 -> 735 of 1,302 and stability passes 602 -> 809 of
1,550. These results rescore the archived v1.2.1 responses; no model was rerun
for them.

New result package `local_llm_benchmark/results/heptoolbench_v1_2_2/`:

- `data/`: the v1.2.2 main (42 x 31) and stability (10 x 31 x 5) CSVs and two
  rescore-diff ledgers (v1.2.1 -> v1.2.2 rules A to C7, and C8/C9).
- `paper_a/`: the Paper A pipeline rerun on v1.2.2, with a per-task table.
- `audit/`: the blind audit of every v1.2.1 scorer check against its prompt.
- `symmetric/`: symmetric rescoring of the matched native/structured pairs.
- `ablation/`: the field-list ablation (native prompt plus a field list).
- `iterative/`: the MadGraph-feedback iterative baseline and its S2 sensitivity
  analysis.
- `context/`: the context-window audit and rerun.
- `taxonomy/`: the native error taxonomy, re-derived for v1.2.2.
- `stats/`: family-level exact Wilcoxon tests.
- `config/`: the deployment configuration table and hardware description.

The field-list ablation, the iterative baseline (which also ran MadGraph) and
the context-window check made new model calls. They are documented in their
folders.

Size metadata fix: in `paper_a/scripts/build.py`, Gemma 4 E2B and E4B use their
total parameter counts with embeddings (5.1B and 8B), and Gemma 4 26B and
Qwen3.5 35B are marked as mixture-of-experts. Only the size analysis changes
(Spearman rho 0.732 -> 0.739); no score or pass changes.

v1.2.1, v1.2 and their tags are preserved unchanged.

## [1.2.1] - 2026-12-22

- Apply prompt-faithful scoring to `mg_basic_002` and `mg_workflow_005`.
- Preserve the dependent `mg_debug_002` historical output-name behavior.
- Retain all 42 deployments after recovering four Sarvam-105B calls that had
  previously failed with provider HTTP 400 before model output.
- Add the balanced 42 x 31 corrected canonical dataset, corrected stability
  results, change ledgers, Paper A correction assets, provenance, and validation.
- Document that three Sarvam records are fresh draws from 2026-08-28 and one is
  a preserved 2026-06-29 output; prompts, configuration, and scorers are
  identical, but temperature-zero provider generation is nondeterministic.
- Preserve v1.2 and its tag unchanged for historical reproducibility.

Apart from the three Sarvam-105B regenerations listed above, no benchmark model was rerun and no HEP application was run.
