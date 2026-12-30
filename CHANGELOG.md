# Changelog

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
