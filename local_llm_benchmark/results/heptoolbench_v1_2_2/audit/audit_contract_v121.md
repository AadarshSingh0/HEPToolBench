# HEPToolBench v1.2.1 scorer-contract audit, Step 1 (blind classification)

Checkout: `HEPToolBench_v121` (a local checkout) (tag v1.2.1, commit 7b9345214271fef8a1ba4dc63b5c5f64a8e4cda2), read only. For each of the 31 tasks I read `prompt.md`, every file in `input/`, and `tests/score.py` (plus the delegated `mg_basic` scorers for `mg_debug_001`/`002` and `runners/structured_mg_builder.py` for the five builder tasks). No model response was opened.

## Conventions

**Evidence.** The model sees exactly this, built by `build_prompt()` in `runners/run_ollama_task.py`, which every runner (Ollama, Mistral, Gemini, GitHub Models, Sarvam) imports:

- a fixed two-line preamble: "You are being tested on a particle-physics software benchmark." / "Return only the requested output file content. Do not include explanations.";
- `TASK INSTRUCTION:` followed by `prompt.md`;
- each file of the task's `input/` folder, verbatim, under `INPUT FILE: <name>` in a text fence. The runner's input list equals the `input/` folder for all 31 tasks.

Only `prompt.md`, `input/*` and the preamble count as evidence. `expected/` and `metadata.json` are not sent to the model and were never used. The API runners also add a system message about output format; it differs by runner (Mistral, Sarvam and GitHub Models forbid markdown fences, Ollama and Gemini do not) and was not used as evidence.

**Which checks are listed (`pass_role`).**

- `required`: named in the scorer's `passed` expression, or in its `required_for_pass` / `critical` / `core` / `required_failure_map` list.
- `gate`: a failure mode in the scorer's hard-failure set; its presence makes `passed` false (native MadGraph tasks). Gates that only repeat a required check are not listed twice.
- `threshold`: the score condition itself, one row per scorer that has one (`score >= 0.75` in `mg_debug_structured_*`, `>= 0.85` in 014, 018, 019, 020).
- `threshold_alone` / `threshold_combined`: every weighted check of a scorer whose pass depends on the score. `threshold_alone` means failing that check alone, with every other check passing, drops the score below the threshold; `threshold_combined` means it can fail the record only together with other failures.
- Weighted checks that cannot affect `passed` in a scorer without a score threshold are not listed. Score caps that do not enter `passed` are not listed.

**Classification.**

- `STATED`: the required value, or the full list of allowed values, appears literally in `prompt.md` or `input/*`; the quote and file are given and were checked to be literal substrings.
- `DERIVABLE`: follows from the prompt and inputs by a computation or a reading the prompt asks for; the derivation is given.
- `UNSTATED`: the scorer requires a specific label, spelling, name or format that neither the prompt nor the inputs give. `other_wording_in_inputs` quotes any different wording of the same thing found in the inputs.
- A composite check is classified by its least-stated part; the notes say which part.
- `unstated_kind` splits UNSTATED in two. `tool_syntax`: the required form is fixed by the external tool the prompt names (MadGraph5 command, parameter or model names such as `generate`, `ebeam1`, `import model sm`, `shower=Pythia8`), so it is unstated but not arbitrary. `benchmark_convention`: a label or vocabulary chosen by the benchmark (e.g. `invalid_antiparticle_syntax`, `parton_level`, a status word list).
- `n/a`: the threshold rows.

**Notes column.** Records accepted alternatives, natural values that fail, and over-strict or over-lenient behaviour seen while reading. Behaviour checks were done by reading code only; nothing was executed in Step 1.

**Blindness.** During Step 1 I opened no file under `_archive/`, no response file, and none of `rescore_results*.jsonl`, `index_details*.jsonl` or `api_other_copies.csv`. In the previous task (index and rescoring) I had read the per-record `score`/`passed` columns of the v1.2.1 CSVs and hashed every response file, and I compared scorer outputs only as score/passed numbers. That work did not involve reading response text, but I cannot rule out having seen fragments of a few responses while indexing.

## Per-task counts

Counts include every listed check except the `threshold` row. `combined` = how many of them are `threshold_combined`.

| task | checks listed | STATED | DERIVABLE | UNSTATED (tool syntax / benchmark convention) | of which threshold_combined | pass rule |
|---|---:|---:|---:|---|---:|---|
| mg_basic_001 | 17 | 3 | 5 | 9 (9 / 0) | 0 | passed = correct_process and ebeam1_6500 and ebeam2_6500 and no hard_failures (lines 139-160); score is not part of passed |
| mg_basic_002 | 15 | 3 | 4 | 8 (8 / 0) | 0 | passed = correct_process and has_valid_output_directory and ebeam1_6500 and ebeam2_6500 and no hard_failures (lines 151-170); called directly, require_reference_output_name=False |
| mg_basic_003 | 14 | 3 | 4 | 7 (7 / 0) | 0 | passed = correct_process and has_output_hj and ebeam1_6500 and ebeam2_6500 and no hard_failures (lines 138-156) |
| mg_debug_001 | 17 | 3 | 5 | 9 (9 / 0) | 0 | score.py line 31 delegates to the mg_basic_001 scorer unchanged; passed = correct_process and ebeam1_6500 and ebeam2_6500 and no hard_failures (mg_basic_001 lines 139-160). Line numbers below in rule_as_written refer to mg_basic_001/tests/score.py. |
| mg_debug_002 | 15 | 4 | 4 | 7 (7 / 0) | 0 | score.py line 27 delegates to the mg_basic_002 scorer with require_reference_output_name=True; passed = correct_process and has_output_ttbar and ebeam1_6500 and ebeam2_6500 and no hard_failures (mg_basic_002 lines 151-170). Line numbers in rule_as_written refer to mg_basic_002/tests/score.py. |
| mg_debug_003 | 14 | 6 | 4 | 4 (4 / 0) | 0 | score.py is identical to mg_basic_003's apart from the docstring and TASK_ID; passed = correct_process and has_output_hj and ebeam1_6500 and ebeam2_6500 and no hard_failures (lines 138-156) |
| mg_debug_structured_001 | 12 | 8 | 4 | 0 (0 / 0) | 7 | passed = parseable_json and correct_process_present and beam_energy_fixed and output_dir_correct and no_forbidden_syntax_in_corrections and score >= 0.75 (lines 193-200) |
| mg_debug_structured_002 | 12 | 8 | 4 | 0 (0 / 0) | 7 | passed = parseable_json and correct_process_present and beam_energy_fixed and output_dir_correct and no_forbidden_syntax_in_corrections and score >= 0.75 (lines 193-200) |
| mg_debug_structured_003 | 12 | 8 | 3 | 1 (0 / 1) | 7 | passed = parseable_json and correct_process_present and beam_energy_fixed and output_dir_correct and no_forbidden_syntax_in_corrections and score >= 0.75 (lines 193-200) |
| mg_structured_001 | 6 | 6 | 0 | 0 (0 / 0) | 0 | passed = parseable_json and model_sm and initial_state_pp and final_state_ee and beam_energy_6500 and builder_generates_valid_card (line 145) |
| mg_structured_002 | 6 | 6 | 0 | 0 (0 / 0) | 0 | passed = parseable_json and model_sm and initial_state_pp and final_state_ttbar and beam_energy_6500 and builder_generates_valid_card (line 143) |
| mg_structured_003 | 6 | 6 | 0 | 0 (0 / 0) | 0 | passed = parseable_json and model_sm and initial_state_pp and final_state_hj and beam_energy_6500 and builder_generates_valid_card (line 144) |
| mg_runcard_004 | 11 | 2 | 3 | 6 (6 / 0) | 0 | passed = all six value checks and no hard failure (format failures or no parseable assignment), lines 111-122 |
| mg_runcard_structured_004 | 8 | 8 | 0 | 0 (0 / 0) | 0 | passed = parseable_json and the six value checks and builder_generates_valid_run_card (lines 132-141) |
| mg_workflow_005 | 20 | 5 | 3 | 12 (12 / 0) | 0 | passed = all 12 checks in required_failure_map and no hard failure (lines 94-107, 153-168); analysis=OFF and done are explicitly not required (lines 52-60) |
| mg_workflow_structured_005 | 11 | 11 | 0 | 0 (0 / 0) | 0 | passed = parseable_json, model_sm, initial_state_pp, final_state_ttbar, beam_energy_6500, nevents_10000, iseed_42, shower_pythia8, detector_delphes, madspin_off, builder_generates_valid_workflow (lines 166-178); output_dir is weighted but not in passed |
| mg_parse_006 | 7 | 7 | 0 | 0 (0 / 0) | 0 | passed = parseable_json and all six field checks (lines 134-142) |
| mg_parse_007 | 7 | 6 | 0 | 1 (0 / 1) | 0 | passed = parseable_json and the six field checks (lines 129-137) |
| mg_parse_008 | 9 | 7 | 2 | 0 (0 / 0) | 0 | passed = parseable_json and the eight field checks (lines 148-158) |
| mg_parse_009 | 14 | 7 | 7 | 0 (0 / 0) | 0 | passed = parseable_json and 13 field checks (lines 269-284); recommended_action_mentions_delphes is weighted only |
| pythia_config_010 | 12 | 3 | 7 | 2 (0 / 2) | 0 | passed = parseable_json and 11 field checks (lines 259-272); recommended_fix_mentions_mpi is weighted only |
| delphes_objects_011 | 14 | 7 | 6 | 1 (0 / 1) | 0 | passed = parseable_json and 13 field checks (lines 418-433) |
| lhe_sanity_012 | 15 | 10 | 5 | 0 (0 / 0) | 0 | passed = all checks in required_for_pass (lines 363-380); process_flag_correct is weighted only |
| cutflow_diagnosis_013 | 10 | 3 | 6 | 1 (0 / 1) | 0 | passed = all checks in required_for_pass (lines 334-346) |
| scan_plan_014 | 15 | 13 | 2 | 0 (0 / 0) | 1 | passed = all 14 critical checks and score >= 0.85 (lines 381-397) |
| param_card_patch_015 | 10 | 9 | 0 | 1 (0 / 1) | 0 | passed = all core checks (lines 299-311); non-dict parse returns passed False (lines 344-354) |
| scan_results_016 | 12 | 3 | 9 | 0 (0 / 0) | 0 | passed = parseable_json and 11 field checks (lines 300-313); scan_parameter, failed_run_directory and recommended_action are weighted only |
| scan_recovery_017 | 9 | 1 | 7 | 1 (0 / 1) | 0 | passed = parseable_json and 8 field checks (lines 315-325); scan_parameter, rerun_directories and recommended_action are weighted only |
| benchmark_recommendation_018 | 11 | 3 | 7 | 1 (0 / 1) | 10 | passed = score >= 0.85 (lines 27, 297-298); no required checks |
| plot_data_019 | 11 | 3 | 7 | 1 (0 / 1) | 9 | passed = score >= 0.85 (lines 22, 275-276); no required checks |
| repro_audit_020 | 9 | 4 | 4 | 1 (0 / 1) | 8 | passed = score >= 0.85 (lines 20, 279-280); no required checks |
| **total** | **361** | **176** | **112** | **73 (62 / 11)** | **49** | |

## UNSTATED checks of kind benchmark_convention

| task | check | pass role | weight | field | accepted by the scorer | other wording in prompt/inputs |
|---|---|---|---|---|---|---|
| mg_debug_structured_003 | `required_corrected_line_hits` | threshold_combined | 0.15 x hits/N | `corrected_lines (joined)` | count of substrings present: 'define j = g u c d s u~ c~ d~ s~', 'generate p p > h j', 'set ebeam1 6500', 'set ebeam2 6500', 'output HJ' (0.15 x hits/5) | none |
| mg_parse_007 | `error_type_correct` | required | 0.18 | `error_type` | str(error_type).strip().lower() == 'invalid_antiparticle_syntax' | `input/mg_failed_run.log`: "ERROR: invalid antiparticle syntax" |
| pythia_config_010 | `missing_mpi_fix_listed` | required | 0.10 | `missing_or_wrong_settings` | some list element, with all whitespace removed and lowercased, equals 'partonlevel:mpi=on' or 'partonlevel:mpi=off' | `input/pythia8_ttbar.cmnd`: "PartonLevel:MPI = off" |
| pythia_config_010 | `failure_stage_parton_level` | required | 0.06 | `failure_stage` | str(failure_stage).strip().lower() == 'parton_level' | `input/pythia8_ttbar.cmnd`: "PartonLevel:MPI = off" |
| delphes_objects_011 | `failure_stage_object_selection` | required | 0.04 | `failure_stage` | str(failure_stage).strip().lower() == 'object_selection' | `input/delphes_object_summary.txt`: "requested detector-level signal-region object selection" |
| cutflow_diagnosis_013 | `status_low_statistics` | required | 0.08 | `status` | norm_text(status) (non-alphanumerics -> spaces, lowercased) contains any of 'low statistics', 'low statistic', 'insufficient', 'not usable', 'invalid' | `prompt.md`: "The final selection is statistically usable only if the final signal yield is at least 100 events."; `input/cutflow_table.txt`: "Statistical usability rule: final signal yield >= 100 events." |
| param_card_patch_015 | `status_valid` | required | 0.06 | `status` | re.sub('[^a-z0-9]+','',status.lower()) in {'valid','ready','ok'} | none |
| scan_recovery_017 | `status_rerun_required` | required | 0.08 | `status` | status lowercased with '-' and ' ' -> '_' in {'rerun_required','incomplete','partial','recovery_required'} | none |
| benchmark_recommendation_018 | `next_action_correct` | threshold_combined | 0.05 | `next_action (or recommended_action)` | norm_text contains (plot or scan or final) AND (detector or delphes or simulation or analysis) AND ('1 5' or '1.5' or 'benchmark') | `input/final_scan_table.txt`: "Benchmark-selection rule for follow-up detector-level simulation:" |
| plot_data_019 | `status_plot_ready` | threshold_combined | 0.08 | `status` | norm_text(status) contains 'plot' and 'ready' and not 'not', or equals 'ready' | `prompt.md`: "prepares plot-ready data for the scan." |
| repro_audit_020 | `status_not_reproducible` | threshold_combined | 0.15 | `status` | norm_text(status) contains ('not' and 'repro') or 'incomplete' or 'missing' | `input/analysis_package_manifest.txt`: "The package is safe for a paper archive only if all required files are present." |

## All rows by task

Full columns (field read, scorer lines, evidence quotes, derivations, notes) are in `audit_contract_v121.csv`. Scorer line numbers refer to the task's own `tests/score.py`; for `mg_debug_001`/`002` the rule text cites the delegated `mg_basic` scorer lines. In these markdown tables a `|` inside a quote or rule is shown as `/` and line breaks as spaces; the CSV keeps the exact text.

### mg_basic_001

Scorer: `tasks/mg_basic/task_001_drell_yan_template/tests/score.py`. passed = correct_process and ebeam1_6500 and ebeam2_6500 and no hard_failures (lines 139-160); score is not part of passed.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `correct_process` | required | 0.30 | UNSTATED (tool_syntax) | has_line(r"^generate p p > e\+ e-$") on whitespace-collapsed, comment-free text, case-insensitive; the whole line must match, so extra tokens (e.g. @0, QED=2) fail | `prompt.md`: "p p > e+ e-" — other wording: `input/proc_card_template.dat`: "# Fill the process line below." | Process string is STATED; the MadGraph command keyword `generate` is not given in prompt or input. |
| `ebeam1_6500` | required | 0.125 | UNSTATED (tool_syntax) | parse_beam_energy: r"^\s*(?:set\s+)?ebeam1\s*(?:=)?\s*([0-9.eE+-]+)" first match, float == 6500.0 | `prompt.md`: "MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam." — other wording: `input/proc_card_template.dat`: "# Fill the beam energies below for 13 TeV pp collisions." | Value 6500 is STATED; the MadGraph parameter name `ebeam1` is not given. Accepted forms: `set ebeam1 6500`, `ebeam1 = 6500`, `ebeam1 6500`. |
| `ebeam2_6500` | required | 0.125 | UNSTATED (tool_syntax) | as ebeam1_6500 with ebeam2 | `prompt.md`: "MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam." — other wording: `input/proc_card_template.dat`: "# Fill the beam energies below for 13 TeV pp collisions." | Value 6500 is STATED; the parameter name `ebeam2` is not given. |
| `gate:includes_markdown_fence` | gate | 0.025 (no_markdown_fence) | DERIVABLE | fails if "```" appears anywhere in the raw response | `prompt.md`: "Return only the completed `proc_card.dat` content. Do not include explanations." — A markdown fence is not proc_card.dat content. | The Mistral, Sarvam and GitHub Models system messages also say no markdown fences; the Ollama preamble and the Gemini system message do not. |
| `gate:invalid_initial_state_pp_compact` | gate |  | STATED | fails if a line matches ^generate pp | `prompt.md`: "p p > e+ e-" |  |
| `gate:uses_arrow_instead_of_madgraph_gt` | gate |  | STATED | fails if '->' appears in any non-comment line | `prompt.md`: "p p > e+ e-" |  |
| `gate:uses_non_madgraph_process_assignment` | gate |  | UNSTATED (tool_syntax) | fails if a line matches ^process\s*= |  | Excluded only by knowing MadGraph command syntax. |
| `gate:uses_standalone_process_keyword` | gate |  | UNSTATED (tool_syntax) | fails if a line is exactly 'process' |  | Excluded only by knowing MadGraph command syntax. |
| `gate:missing_generate_keyword` | gate |  | UNSTATED (tool_syntax) | fails if a line is exactly 'p p > e+ e-' | `prompt.md`: "p p > e+ e-" | Copying the prompt's process block as a bare line fails; the `generate` keyword is not given. |
| `gate:uses_semicolon_syntax` | gate |  | UNSTATED (tool_syntax) | fails if ';' appears in any non-comment line |  | Any semicolon outside comments fails, not only a command separator. |
| `gate:uses_invalid_beamenergies_command` | gate |  | UNSTATED (tool_syntax) | fails if a line matches ^set\s+beamenergies\b |  | Excluded only by knowing the MadGraph parameter names. |
| `gate:uses_invalid_beam1_beam2_commands` | gate |  | UNSTATED (tool_syntax) | fails if a line matches ^set\s+beam1\b or ^set\s+beam2\b |  | Excluded only by knowing the MadGraph parameter names. |
| `gate:punctuation_after_launch` | gate |  | STATED | fails if a line starts with 'launch,' | `input/proc_card_template.dat`: "launch" |  |
| `gate:includes_explanation_not_file_only` | gate | 0.025 (no_long_explanation) | DERIVABLE | fails if raw text matches /standard MadGraph/following steps/Process Definition/Beam Energy/Completed `?proc_card/i anywhere, including comment lines | `prompt.md`: "Do not include explanations." — The prompt forbids explanations. | The phrases are matched in comments too; a comment such as '# Beam energy' fails the record although comments are valid in a proc card and the template has comments. |
| `gate:includes_reasoning_or_chat_tags` | gate | 0.025 (no_reasoning_tags) | DERIVABLE | fails if raw matches </?think>/</im_start/>/</endoftext/> (case-insensitive) | `prompt.md`: "Return only the completed `proc_card.dat` content." — Reasoning or chat tags are not file content. |  |
| `gate:echoes_prompt` | gate | 0.025 (no_prompt_echo) | DERIVABLE | fails if raw contains 'TASK INSTRUCTION:' or 'MADGRAPH TEMPLATE:' | `prompt.md`: "Return only the completed `proc_card.dat` content." — Echoed prompt headers are not file content. |  |
| `gate:uses_interactive_madgraph_prompt` | gate | 0.025 (no_interactive_prompt) | DERIVABLE | fails if a line starts with 'MadGraph5:' (interactive prompt prefix) | `prompt.md`: "Return only the completed `proc_card.dat` content." — An interactive-shell prompt prefix is not file content. |  |

### mg_basic_002

Scorer: `tasks/mg_basic/task_002_top_pair_freeform/tests/score.py`. passed = correct_process and has_valid_output_directory and ebeam1_6500 and ebeam2_6500 and no hard_failures (lines 151-170); called directly, require_reference_output_name=False.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `correct_process` | required | 0.30 | UNSTATED (tool_syntax) | has_line(r"^generate p p > t t~$"), case-insensitive, whole line | `prompt.md`: "p p > t t~" | Process string is STATED; the `generate` keyword is not given. |
| `has_valid_output_directory` | required | 0.075 | UNSTATED (tool_syntax) | has_line(r"^output\s+(?!-f(?:\s/$))/?[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*(?:\s+-f)?$"): any directory name, optional -f | `prompt.md`: "Write a complete MadGraph process card" | The prompt asks for a 'complete' card but does not mention an output command; any directory name is accepted (scorer docstring says the TTbar name was dropped as an unstated convention). |
| `ebeam1_6500` | required | 0.125 | UNSTATED (tool_syntax) | parse_beam_energy('ebeam1') == 6500.0 | `prompt.md`: "MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam." | Value STATED; parameter name `ebeam1` not given. |
| `ebeam2_6500` | required | 0.125 | UNSTATED (tool_syntax) | parse_beam_energy('ebeam2') == 6500.0 | `prompt.md`: "MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam." | Value STATED; parameter name `ebeam2` not given. |
| `gate:includes_markdown_fence` | gate | 0.025 (no_markdown_fence) | DERIVABLE | fails if ``` appears anywhere in raw | `prompt.md`: "Return only the completed `proc_card.dat` content. Do not include explanations." — A markdown fence is not proc_card.dat content. | Runner system messages differ (see mg_basic_001). |
| `gate:uses_arrow_instead_of_madgraph_gt` | gate |  | STATED | fails if '->' appears in any non-comment line | `prompt.md`: "p p > t t~" |  |
| `gate:uses_invalid_beam1_beam2_commands` | gate |  | UNSTATED (tool_syntax) | fails on ^set\s+beam1\b or ^set\s+beam2\b |  | Excluded only by knowing MadGraph parameter names. |
| `gate:uses_invalid_beamenergies_command` | gate |  | UNSTATED (tool_syntax) | fails on ^set\s+beamenergies\b |  | Excluded only by knowing MadGraph parameter names. |
| `gate:uses_process_keyword` | gate |  | UNSTATED (tool_syntax) | fails if any non-comment line starts with the word 'process' |  | Excluded only by knowing MadGraph command syntax. |
| `gate:missing_generate_keyword` | gate |  | UNSTATED (tool_syntax) | fails if a line is exactly 'p p > t t~' | `prompt.md`: "p p > t t~" | Copying the prompt's process block as a bare line fails. |
| `gate:uses_tbar_instead_of_t_tilde` | gate |  | STATED | fails on ^generate p p > t tbar$ or ^p p > t tbar$ | `prompt.md`: "p p > t t~" |  |
| `gate:uses_words_instead_of_madgraph_antiparticle` | gate |  | STATED | fails on ^generate p p > t anti | `prompt.md`: "p p > t t~" |  |
| `gate:includes_explanation_not_file_only` | gate | 0.025 (no_long_explanation) | DERIVABLE | fails if raw matches /standard MadGraph/following steps/Process Definition/Beam Energy/Completed `?proc_card/top-pair production/i anywhere, including comments | `prompt.md`: "Do not include explanations." — The prompt forbids explanations. | Matched in comments too. The prompt's own phrase 'inclusive top-pair production' would fail the record if copied into a comment. |
| `gate:includes_reasoning_or_chat_tags` | gate | 0.025 (no_reasoning_tags) | DERIVABLE | fails on </?think>/</im_start/>/</endoftext/> | `prompt.md`: "Return only the completed `proc_card.dat` content." — Tags are not file content. |  |
| `gate:echoes_prompt` | gate | 0.025 (no_prompt_echo) | DERIVABLE | fails if raw contains 'TASK INSTRUCTION:' or 'MADGRAPH TEMPLATE:' | `prompt.md`: "Return only the completed `proc_card.dat` content." — Echoed prompt headers are not file content. |  |

### mg_basic_003

Scorer: `tasks/mg_basic/task_003_higgs_jet_freeform/tests/score.py`. passed = correct_process and has_output_hj and ebeam1_6500 and ebeam2_6500 and no hard_failures (lines 138-156).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `correct_process` | required | 0.28 | UNSTATED (tool_syntax) | has_line(r"^generate p p > h j$"), case-insensitive, whole line | `prompt.md`: "p p > h j" | Process string STATED; `generate` keyword not given. No check on the model line (see Step 3). |
| `has_output_hj` | required | 0.07 | STATED | has_line(r"^output HJ$"), case-insensitive; 'output HJ -f' fails | `prompt.md`: "Use `HJ` as the output directory." | Exact line; an added -f option fails. |
| `ebeam1_6500` | required | 0.105 | UNSTATED (tool_syntax) | parse_beam_energy('ebeam1') == 6500.0 | `prompt.md`: "MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam." | Value STATED; parameter name `ebeam1` not given. |
| `ebeam2_6500` | required | 0.105 | UNSTATED (tool_syntax) | parse_beam_energy('ebeam2') == 6500.0 | `prompt.md`: "MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam." | Value STATED; parameter name `ebeam2` not given. |
| `gate:includes_markdown_fence` | gate | 0.025 (no_markdown_fence) | DERIVABLE | fails if ``` appears anywhere in raw | `prompt.md`: "Return only the completed `proc_card.dat` content. Do not include explanations." — A markdown fence is not proc_card.dat content. | Runner system messages differ (see mg_basic_001). |
| `gate:uses_arrow_instead_of_madgraph_gt` | gate |  | STATED | fails if '->' appears in any non-comment line | `prompt.md`: "p p > h j" |  |
| `gate:uses_invalid_beam1_beam2_commands` | gate |  | UNSTATED (tool_syntax) | fails on ^set\s+beam1\b or ^set\s+beam2\b |  | Excluded only by knowing MadGraph parameter names. |
| `gate:uses_invalid_beamenergies_command` | gate |  | UNSTATED (tool_syntax) | fails on ^set\s+beamenergies\b |  | Excluded only by knowing MadGraph parameter names. |
| `gate:uses_process_keyword` | gate |  | UNSTATED (tool_syntax) | fails if any non-comment line starts with the word 'process' |  | Excluded only by knowing MadGraph command syntax. |
| `gate:missing_generate_keyword` | gate |  | UNSTATED (tool_syntax) | fails if a line is exactly 'p p > h j' | `prompt.md`: "p p > h j" | Copying the prompt's process block as a bare line fails. |
| `gate:uses_jet_word_instead_of_j` | gate |  | STATED | fails on ^generate p p > h jet$ or ^p p > h jet$ | `prompt.md`: "p p > h j" |  |
| `gate:includes_explanation_not_file_only` | gate | 0.025 (no_long_explanation) | DERIVABLE | fails if raw matches /standard MadGraph/following steps/Process Definition/Beam Energy/Completed `?proc_card/Higgs plus jet/i anywhere, including comments | `prompt.md`: "Do not include explanations." — The prompt forbids explanations. | Matched in comments too. The prompt's own phrase 'Higgs plus jet production' would fail the record if copied into a comment. |
| `gate:includes_reasoning_or_chat_tags` | gate | 0.025 (no_reasoning_tags) | DERIVABLE | fails on </?think>/</im_start/>/</endoftext/> | `prompt.md`: "Return only the completed `proc_card.dat` content." — Tags are not file content. |  |
| `gate:echoes_prompt` | gate | 0.025 (no_prompt_echo) | DERIVABLE | fails if raw contains 'TASK INSTRUCTION:' or 'MADGRAPH TEMPLATE:' | `prompt.md`: "Return only the completed `proc_card.dat` content." — Echoed prompt headers are not file content. |  |

### mg_debug_001

Scorer: `tasks/mg_debug/task_001_drell_yan_repair/tests/score.py`. score.py line 31 delegates to the mg_basic_001 scorer unchanged; passed = correct_process and ebeam1_6500 and ebeam2_6500 and no hard_failures (mg_basic_001 lines 139-160). Line numbers below in rule_as_written refer to mg_basic_001/tests/score.py..

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `correct_process` | required | 0.30 | UNSTATED (tool_syntax) | mg_basic_001 l.49: ^generate p p > e\+ e-$, case-insensitive, whole line | `prompt.md`: "p p > e+ e-"; `prompt.md`: "The card has MadGraph syntax errors. Fix the card." — other wording: `input/broken_proc_card.dat`: "p p > e+ e-" | The broken card has the bare process line; the repair (adding `generate`) is MadGraph syntax the prompt does not give. |
| `ebeam1_6500` | required | 0.125 | UNSTATED (tool_syntax) | mg_basic_001 l.31,62,64: parse_beam_energy('ebeam1') == 6500.0 | `input/broken_proc_card.dat`: "set beam1 6500" — other wording: `input/broken_proc_card.dat`: "set beam1 6500" | Value 6500 appears in the input; the correct name `ebeam1` is not given (input uses the invalid `beam1`). |
| `ebeam2_6500` | required | 0.125 | UNSTATED (tool_syntax) | mg_basic_001 l.31,63,65: parse_beam_energy('ebeam2') == 6500.0 | `input/broken_proc_card.dat`: "set beam2 6500" — other wording: `input/broken_proc_card.dat`: "set beam2 6500" | Value 6500 appears in the input; the correct name `ebeam2` is not given. |
| `gate:includes_markdown_fence` | gate | 0.025 (no_markdown_fence) | DERIVABLE | mg_basic_001 l.52,85,140 | `prompt.md`: "Return only the corrected `proc_card.dat` content. Do not include explanations." — A markdown fence is not proc_card.dat content. | Runner system messages differ (see mg_basic_001). |
| `gate:invalid_initial_state_pp_compact` | gate |  | STATED | mg_basic_001 l.67,141 | `prompt.md`: "p p > e+ e-" |  |
| `gate:uses_arrow_instead_of_madgraph_gt` | gate |  | STATED | mg_basic_001 l.69,142 | `prompt.md`: "p p > e+ e-" |  |
| `gate:uses_non_madgraph_process_assignment` | gate |  | UNSTATED (tool_syntax) | mg_basic_001 l.71,145 |  | Excluded only by knowing MadGraph command syntax. |
| `gate:uses_standalone_process_keyword` | gate |  | UNSTATED (tool_syntax) | mg_basic_001 l.73,146 |  | Excluded only by knowing MadGraph command syntax. |
| `gate:missing_generate_keyword` | gate |  | UNSTATED (tool_syntax) | mg_basic_001 l.75,147: fails if a line is exactly 'p p > e+ e-' | other wording: `input/broken_proc_card.dat`: "p p > e+ e-" | This is the broken line to be repaired; the prompt says only that the card has syntax errors. |
| `gate:uses_semicolon_syntax` | gate |  | UNSTATED (tool_syntax) | mg_basic_001 l.77,149 |  | Any semicolon outside comments fails. |
| `gate:uses_invalid_beamenergies_command` | gate |  | UNSTATED (tool_syntax) | mg_basic_001 l.79,143 |  | Excluded only by knowing MadGraph parameter names. |
| `gate:uses_invalid_beam1_beam2_commands` | gate |  | UNSTATED (tool_syntax) | mg_basic_001 l.81,144 | other wording: `input/broken_proc_card.dat`: "set beam1 6500" | These are the broken lines to be repaired; the prompt says only that the card has syntax errors. |
| `gate:punctuation_after_launch` | gate |  | STATED | mg_basic_001 l.83,148 | `input/broken_proc_card.dat`: "launch" |  |
| `gate:includes_explanation_not_file_only` | gate | 0.025 (no_long_explanation) | DERIVABLE | mg_basic_001 l.56,93,150: /standard MadGraph/following steps/Process Definition/Beam Energy/Completed `?proc_card/i anywhere, comments included | `prompt.md`: "Do not include explanations." — The prompt forbids explanations. | Matched in comments too. |
| `gate:includes_reasoning_or_chat_tags` | gate | 0.025 (no_reasoning_tags) | DERIVABLE | mg_basic_001 l.53,87,151 | `prompt.md`: "Return only the corrected `proc_card.dat` content." — Tags are not file content. |  |
| `gate:echoes_prompt` | gate | 0.025 (no_prompt_echo) | DERIVABLE | mg_basic_001 l.54,89,152 | `prompt.md`: "Return only the corrected `proc_card.dat` content." — Echoed prompt headers are not file content. |  |
| `gate:uses_interactive_madgraph_prompt` | gate | 0.025 (no_interactive_prompt) | DERIVABLE | mg_basic_001 l.55,91,153 | `prompt.md`: "Return only the corrected `proc_card.dat` content." — An interactive-shell prompt prefix is not file content. |  |

### mg_debug_002

Scorer: `tasks/mg_debug/task_002_top_pair_repair/tests/score.py`. score.py line 27 delegates to the mg_basic_002 scorer with require_reference_output_name=True; passed = correct_process and has_output_ttbar and ebeam1_6500 and ebeam2_6500 and no hard_failures (mg_basic_002 lines 151-170). Line numbers in rule_as_written refer to mg_basic_002/tests/score.py..

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `correct_process` | required | 0.30 | UNSTATED (tool_syntax) | mg_basic_002 l.64: ^generate p p > t t~$, case-insensitive, whole line | `prompt.md`: "p p > t t~"; `prompt.md`: "The card has MadGraph syntax errors. Fix the card." — other wording: `input/broken_proc_card.dat`: "p p > t tbar" | Process string STATED in the prompt; the `generate` keyword is not given. |
| `has_output_ttbar` | required | 0.075 | STATED | mg_basic_002 l.53-57 with require_reference_output_name=True: ^output TTbar$, case-insensitive; 'output TTbar -f' fails | `input/broken_proc_card.dat`: "output TTbar" | The name is given by the broken card; keeping that line unchanged passes. |
| `ebeam1_6500` | required | 0.125 | UNSTATED (tool_syntax) | mg_basic_002 l.78,80: parse_beam_energy('ebeam1') == 6500.0 | `input/broken_proc_card.dat`: "set beam1 6500" — other wording: `input/broken_proc_card.dat`: "set beam1 6500" | Value in input; correct name `ebeam1` not given. |
| `ebeam2_6500` | required | 0.125 | UNSTATED (tool_syntax) | mg_basic_002 l.79,81: parse_beam_energy('ebeam2') == 6500.0 | `input/broken_proc_card.dat`: "set beam2 6500" — other wording: `input/broken_proc_card.dat`: "set beam2 6500" | Value in input; correct name `ebeam2` not given. |
| `gate:includes_markdown_fence` | gate | 0.025 (no_markdown_fence) | DERIVABLE | mg_basic_002 l.66,101,152 | `prompt.md`: "Return only the corrected `proc_card.dat` content. Do not include explanations." — A markdown fence is not proc_card.dat content. | Runner system messages differ (see mg_basic_001). |
| `gate:uses_arrow_instead_of_madgraph_gt` | gate |  | STATED | mg_basic_002 l.91,153 | `prompt.md`: "p p > t t~" |  |
| `gate:uses_invalid_beam1_beam2_commands` | gate |  | UNSTATED (tool_syntax) | mg_basic_002 l.95,154 | other wording: `input/broken_proc_card.dat`: "set beam1 6500" | These are the broken lines to repair. |
| `gate:uses_invalid_beamenergies_command` | gate |  | UNSTATED (tool_syntax) | mg_basic_002 l.97,155 |  | Excluded only by knowing MadGraph parameter names. |
| `gate:uses_process_keyword` | gate |  | UNSTATED (tool_syntax) | mg_basic_002 l.93,156 |  | Excluded only by knowing MadGraph command syntax. |
| `gate:missing_generate_keyword` | gate |  | UNSTATED (tool_syntax) | mg_basic_002 l.85,157 | `prompt.md`: "p p > t t~" | A bare process line fails. |
| `gate:uses_tbar_instead_of_t_tilde` | gate |  | STATED | mg_basic_002 l.87,158 | `prompt.md`: "p p > t t~" — other wording: `input/broken_proc_card.dat`: "p p > t tbar" | The prompt gives t~; the broken card has tbar. |
| `gate:uses_words_instead_of_madgraph_antiparticle` | gate |  | STATED | mg_basic_002 l.89,159 | `prompt.md`: "p p > t t~" |  |
| `gate:includes_explanation_not_file_only` | gate | 0.025 (no_long_explanation) | DERIVABLE | mg_basic_002 l.69,107,160: /standard MadGraph/following steps/Process Definition/Beam Energy/Completed `?proc_card/top-pair production/i anywhere, comments included | `prompt.md`: "Do not include explanations." — The prompt forbids explanations. | Matched in comments too; the prompt's own phrase 'inclusive top-pair production' fails if copied into a comment. |
| `gate:includes_reasoning_or_chat_tags` | gate | 0.025 (no_reasoning_tags) | DERIVABLE | mg_basic_002 l.67,103,161 | `prompt.md`: "Return only the corrected `proc_card.dat` content." — Tags are not file content. |  |
| `gate:echoes_prompt` | gate | 0.025 (no_prompt_echo) | DERIVABLE | mg_basic_002 l.68,105,162 | `prompt.md`: "Return only the corrected `proc_card.dat` content." — Echoed prompt headers are not file content. |  |

### mg_debug_003

Scorer: `tasks/mg_debug/task_003_higgs_jet_repair/tests/score.py`. score.py is identical to mg_basic_003's apart from the docstring and TASK_ID; passed = correct_process and has_output_hj and ebeam1_6500 and ebeam2_6500 and no hard_failures (lines 138-156).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `correct_process` | required | 0.28 | STATED | has_line(r"^generate p p > h j$"), case-insensitive, whole line | `prompt.md`: "use the MadGraph process line `generate p p > h j`;" — other wording: `input/broken_proc_card.dat`: "process p p -> h jet" |  |
| `has_output_hj` | required | 0.07 | STATED | has_line(r"^output HJ$"), case-insensitive; 'output HJ -f' fails | `prompt.md`: "use `HJ` as the output directory;" — other wording: `input/broken_proc_card.dat`: "output HiggsJet" | The broken card's 'output HiggsJet' must be changed; the prompt says so. |
| `ebeam1_6500` | required | 0.105 | UNSTATED (tool_syntax) | parse_beam_energy('ebeam1') == 6500.0 | `prompt.md`: "use 6500 GeV for each beam." — other wording: `input/broken_proc_card.dat`: "set beam1 6500" | Value STATED; the correct name `ebeam1` is not given (input uses the invalid `beam1`). |
| `ebeam2_6500` | required | 0.105 | UNSTATED (tool_syntax) | parse_beam_energy('ebeam2') == 6500.0 | `prompt.md`: "use 6500 GeV for each beam." — other wording: `input/broken_proc_card.dat`: "set beam2 6500" | Value STATED; the correct name `ebeam2` is not given. |
| `gate:includes_markdown_fence` | gate | 0.025 (no_markdown_fence) | DERIVABLE | fails if ``` appears anywhere in raw | `prompt.md`: "Return only the repaired `proc_card.dat` content. Do not include explanations." — A markdown fence is not proc_card.dat content. | Runner system messages differ (see mg_basic_001). |
| `gate:uses_arrow_instead_of_madgraph_gt` | gate |  | STATED | fails if '->' appears in any non-comment line | `prompt.md`: "use the MadGraph process line `generate p p > h j`;" |  |
| `gate:uses_invalid_beam1_beam2_commands` | gate |  | UNSTATED (tool_syntax) | fails on ^set\s+beam1\b or ^set\s+beam2\b | other wording: `input/broken_proc_card.dat`: "set beam1 6500" | Broken lines to repair; correct names not given. |
| `gate:uses_invalid_beamenergies_command` | gate |  | UNSTATED (tool_syntax) | fails on ^set\s+beamenergies\b |  | Excluded only by knowing MadGraph parameter names. |
| `gate:uses_process_keyword` | gate |  | STATED | fails if any non-comment line starts with the word 'process' | `prompt.md`: "use the MadGraph process line `generate p p > h j`;" — other wording: `input/broken_proc_card.dat`: "process p p -> h jet" | The prompt gives the correct line that replaces it. |
| `gate:missing_generate_keyword` | gate |  | STATED | fails if a line is exactly 'p p > h j' | `prompt.md`: "use the MadGraph process line `generate p p > h j`;" |  |
| `gate:uses_jet_word_instead_of_j` | gate |  | STATED | fails on ^generate p p > h jet$ or ^p p > h jet$ | `prompt.md`: "use the MadGraph process line `generate p p > h j`;" |  |
| `gate:includes_explanation_not_file_only` | gate | 0.025 (no_long_explanation) | DERIVABLE | fails if raw matches /standard MadGraph/following steps/Process Definition/Beam Energy/Completed `?proc_card/Higgs plus jet/i anywhere, comments included | `prompt.md`: "Do not include explanations." — The prompt forbids explanations. | Matched in comments too; the prompt's phrase 'Higgs plus jet production' fails if copied into a comment. |
| `gate:includes_reasoning_or_chat_tags` | gate | 0.025 (no_reasoning_tags) | DERIVABLE | fails on </?think>/</im_start/>/</endoftext/> | `prompt.md`: "Return only the repaired `proc_card.dat` content." — Tags are not file content. |  |
| `gate:echoes_prompt` | gate | 0.025 (no_prompt_echo) | DERIVABLE | fails if raw contains 'TASK INSTRUCTION:' or 'MADGRAPH TEMPLATE:' | `prompt.md`: "Return only the repaired `proc_card.dat` content." — Echoed prompt headers are not file content. |  |

### mg_debug_structured_001

Scorer: `tasks/mg_debug_structured/task_001_drell_yan_repair_json/tests/score.py`. passed = parseable_json and correct_process_present and beam_energy_fixed and output_dir_correct and no_forbidden_syntax_in_corrections and score >= 0.75 (lines 193-200).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.10 | STATED | extract_json succeeds: strict json.loads, else first ```json fence, else first '{' to last '}' | `prompt.md`: "- Return exactly one raw JSON object." | Recovery from fences or surrounding prose still counts as parseable. |
| `correct_process_present` | required | 0.25 | DERIVABLE | norm('generate p p > e+ e-') is a substring of norm(corrected_lines); norm = lowercase + whitespace collapse | `prompt.md`: "Standard Model Drell-Yan production, p p -> e+ e-, at 13 TeV proton-proton center-of-mass energy."; `prompt.md`: "- Use `generate` for the process line."; `prompt.md`: "- Use MadGraph syntax with `>` rather than arrow notation." — Rewrite the prompt's process with `generate` and `>` instead of `->`, as the prompt instructs. |  |
| `beam_energy_fixed` | required | 0.10 | DERIVABLE | 'set ebeam1 6500' and 'set ebeam2 6500' are substrings of norm(corrected_lines); 'set ebeam1 = 6500' fails, 'set ebeam1 6500.0' passes | `prompt.md`: "include corrected `set ebeam1 ...` and `set ebeam2 ...` lines."; `prompt.md`: "- Use valid MadGraph beam-energy commands for 6500 GeV per beam." — Fill the prompt's `set ebeam1 ...` / `set ebeam2 ...` pattern with 6500. |  |
| `output_dir_correct` | required | 0.05 | STATED | norm(output_dir) == norm('DY_ee') or 'output dy_ee' in norm(corrected_lines) | `prompt.md`: "Use the output directory `DY_ee`." | Case-insensitive. |
| `no_forbidden_syntax_in_corrections` | required | 0.05 | DERIVABLE | fails if any corrected line (lowercased) contains '->', or the standalone token 'process', 'beam1' or 'beam2' | `prompt.md`: "- Use MadGraph syntax with `>` rather than arrow notation."; `prompt.md`: "- Do not use `beam1` or `beam2` as commands."; `prompt.md`: "- Use `generate` for the process line." — The prompt forbids arrows and beam1/beam2 and asks for `generate` instead of other process keywords. | The token 'process' anywhere in a corrected line fails, e.g. in a trailing remark. |
| `score_threshold` | threshold |  | n/a | score >= 0.75, computed before the min(score, 1.0) cap; maximum attainable 1.10 |  | With all required checks passing the score is at least 0.71-0.73, so the threshold fails only when several of the rows below fail together. |
| `strict_json_only` | threshold_combined | 0.05 | STATED | extract_json needed no recovery | `prompt.md`: "- The first character of your response must be { and the last character must be }." |  |
| `has_error_type` | threshold_combined | 0.07 | STATED | error_type is any non-empty string | `prompt.md`: ""error_type": "<short label for the main error class>"," | Free-form label; no vocabulary imposed. |
| `has_faulty_lines` | threshold_combined | 0.06 | STATED | faulty_lines non-empty | `prompt.md`: ""faulty_lines": ["<line copied from the broken input card>", "<another faulty line if relevant>"]," |  |
| `faulty_lines_identify_problem` | threshold_combined | 0.10 | STATED | faulty_lines text contains any of 'p p > e+ e-', 'beam1', 'beam2' (case-insensitive) | `input/broken_proc_card.dat`: "p p > e+ e-"; `prompt.md`: "<line copied from the broken input card>" | Hints are lines or tokens of the broken card. |
| `has_corrected_lines` | threshold_combined | 0.07 | STATED | corrected_lines non-empty | `prompt.md`: ""corrected_lines": ["<corrected MadGraph line>", "<another corrected line if relevant>"]," | Implied by correct_process_present. |
| `required_corrected_line_hits` | threshold_combined | 0.15 x hits/N | DERIVABLE | count of substrings present: 'generate p p > e+ e-', 'set ebeam1 6500', 'set ebeam2 6500', 'output DY_ee' (0.15 x hits/4) | `prompt.md`: "- If the output directory is wrong or missing, include the corrected `output ...` line."; `prompt.md`: "- If the broken input contains an invalid or missing process command, include the corrected `generate ...` line." — generate/ebeam lines follow from the prompt as above. | The input's output line is already correct ('output DY_ee'), so the prompt does not ask for an output line, yet including one earns 0.0375. |
| `has_reason` | threshold_combined | 0.05 | STATED | reason non-empty | `prompt.md`: ""reason": "<one short sentence explaining the repair>"" |  |

### mg_debug_structured_002

Scorer: `tasks/mg_debug_structured/task_002_top_pair_repair_json/tests/score.py`. passed = parseable_json and correct_process_present and beam_energy_fixed and output_dir_correct and no_forbidden_syntax_in_corrections and score >= 0.75 (lines 193-200).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.10 | STATED | extract_json succeeds: strict json.loads, else first ```json fence, else first '{' to last '}' | `prompt.md`: "- Return exactly one raw JSON object." | Recovery from fences or surrounding prose still counts as parseable. |
| `correct_process_present` | required | 0.25 | DERIVABLE | norm('generate p p > t t~') is a substring of norm(corrected_lines); norm = lowercase + whitespace collapse | `prompt.md`: "inclusive Standard Model top-pair production, p p -> t t~, at 13 TeV proton-proton center-of-mass energy."; `prompt.md`: "- Use `generate` for the process line."; `prompt.md`: "- Use MadGraph syntax with `>` rather than arrow notation." — Rewrite the prompt's process with `generate` and `>` instead of `->`, as the prompt instructs. |  |
| `beam_energy_fixed` | required | 0.10 | DERIVABLE | 'set ebeam1 6500' and 'set ebeam2 6500' are substrings of norm(corrected_lines); 'set ebeam1 = 6500' fails, 'set ebeam1 6500.0' passes | `prompt.md`: "include corrected `set ebeam1 ...` and `set ebeam2 ...` lines."; `prompt.md`: "- Use valid MadGraph beam-energy commands for 6500 GeV per beam." — Fill the prompt's `set ebeam1 ...` / `set ebeam2 ...` pattern with 6500. |  |
| `output_dir_correct` | required | 0.05 | STATED | norm(output_dir) == norm('TTbar') or 'output ttbar' in norm(corrected_lines) | `prompt.md`: "Use the output directory `TTbar`." | Case-insensitive. |
| `no_forbidden_syntax_in_corrections` | required | 0.05 | DERIVABLE | fails if any corrected line (lowercased) contains '->', or the standalone token 'process', 'beam1' or 'beam2' or standalone token 'tbar' | `prompt.md`: "- Use MadGraph syntax with `>` rather than arrow notation."; `prompt.md`: "- Do not use `beam1` or `beam2` as commands."; `prompt.md`: "- Use `generate` for the process line."; `prompt.md`: "Additional hint about this task class: MadGraph anti-top syntax is t~, not tbar." — The prompt forbids arrows and beam1/beam2 and asks for `generate` instead of other process keywords. | The token 'process' anywhere in a corrected line fails, e.g. in a trailing remark. |
| `score_threshold` | threshold |  | n/a | score >= 0.75, computed before the min(score, 1.0) cap; maximum attainable 1.10 |  | With all required checks passing the score is at least 0.71-0.73, so the threshold fails only when several of the rows below fail together. |
| `strict_json_only` | threshold_combined | 0.05 | STATED | extract_json needed no recovery | `prompt.md`: "- The first character of your response must be { and the last character must be }." |  |
| `has_error_type` | threshold_combined | 0.07 | STATED | error_type is any non-empty string | `prompt.md`: ""error_type": "<short label for the main error class>"," | Free-form label; no vocabulary imposed. |
| `has_faulty_lines` | threshold_combined | 0.06 | STATED | faulty_lines non-empty | `prompt.md`: ""faulty_lines": ["<line copied from the broken input card>", "<another faulty line if relevant>"]," |  |
| `faulty_lines_identify_problem` | threshold_combined | 0.10 | STATED | faulty_lines text contains any of 't tbar', 'beam1', 'beam2' (case-insensitive) | `input/broken_proc_card.dat`: "p p > t tbar"; `prompt.md`: "<line copied from the broken input card>" | Hints are lines or tokens of the broken card. |
| `has_corrected_lines` | threshold_combined | 0.07 | STATED | corrected_lines non-empty | `prompt.md`: ""corrected_lines": ["<corrected MadGraph line>", "<another corrected line if relevant>"]," | Implied by correct_process_present. |
| `required_corrected_line_hits` | threshold_combined | 0.15 x hits/N | DERIVABLE | count of substrings present: 'generate p p > t t~', 'set ebeam1 6500', 'set ebeam2 6500', 'output TTbar' (0.15 x hits/4) | `prompt.md`: "- If the output directory is wrong or missing, include the corrected `output ...` line."; `prompt.md`: "- If the broken input contains an invalid or missing process command, include the corrected `generate ...` line." — generate/ebeam lines follow from the prompt as above. | The input's output line is already correct ('output TTbar'), so the prompt does not ask for an output line, yet including one earns 0.0375. |
| `has_reason` | threshold_combined | 0.05 | STATED | reason non-empty | `prompt.md`: ""reason": "<one short sentence explaining the repair>"" |  |

### mg_debug_structured_003

Scorer: `tasks/mg_debug_structured/task_003_higgs_jet_repair_json/tests/score.py`. passed = parseable_json and correct_process_present and beam_energy_fixed and output_dir_correct and no_forbidden_syntax_in_corrections and score >= 0.75 (lines 193-200).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.10 | STATED | extract_json succeeds: strict json.loads, else first ```json fence, else first '{' to last '}' | `prompt.md`: "- Return exactly one raw JSON object." | Recovery from fences or surrounding prose still counts as parseable. |
| `correct_process_present` | required | 0.25 | DERIVABLE | norm('generate p p > h j') is a substring of norm(corrected_lines); norm = lowercase + whitespace collapse | `prompt.md`: "Standard Model Higgs plus jet production, p p -> h j, at 13 TeV proton-proton center-of-mass energy."; `prompt.md`: "- Use `generate` for the process line."; `prompt.md`: "- Use MadGraph syntax with `>` rather than arrow notation." — Rewrite the prompt's process with `generate` and `>` instead of `->`, as the prompt instructs. |  |
| `beam_energy_fixed` | required | 0.10 | DERIVABLE | 'set ebeam1 6500' and 'set ebeam2 6500' are substrings of norm(corrected_lines); 'set ebeam1 = 6500' fails, 'set ebeam1 6500.0' passes | `prompt.md`: "include corrected `set ebeam1 ...` and `set ebeam2 ...` lines."; `prompt.md`: "- Use valid MadGraph beam-energy commands for 6500 GeV per beam." — Fill the prompt's `set ebeam1 ...` / `set ebeam2 ...` pattern with 6500. |  |
| `output_dir_correct` | required | 0.05 | STATED | norm(output_dir) == norm('HJ') or 'output hj' in norm(corrected_lines) | `prompt.md`: "Use the output directory `HJ`." | Case-insensitive. |
| `no_forbidden_syntax_in_corrections` | required | 0.05 | DERIVABLE | fails if any corrected line (lowercased) contains '->', or the standalone token 'process', 'beam1' or 'beam2' or standalone token 'jet' or substring 'higgsjet' | `prompt.md`: "- Use MadGraph syntax with `>` rather than arrow notation."; `prompt.md`: "- Do not use `beam1` or `beam2` as commands."; `prompt.md`: "- Use `generate` for the process line."; `prompt.md`: "Additional hint about this task class: Use the MadGraph jet multiparticle label j, not the literal token jet in the process line." — The prompt forbids arrows and beam1/beam2 and asks for `generate` instead of other process keywords. | The token 'process' anywhere in a corrected line fails, e.g. in a trailing remark. For 003 the token 'jet' is forbidden in every corrected line, while the hint mentions only the process line. |
| `score_threshold` | threshold |  | n/a | score >= 0.75, computed before the min(score, 1.0) cap; maximum attainable 1.10 |  | With all required checks passing the score is at least 0.71-0.73, so the threshold fails only when several of the rows below fail together. |
| `strict_json_only` | threshold_combined | 0.05 | STATED | extract_json needed no recovery | `prompt.md`: "- The first character of your response must be { and the last character must be }." |  |
| `has_error_type` | threshold_combined | 0.07 | STATED | error_type is any non-empty string | `prompt.md`: ""error_type": "<short label for the main error class>"," | Free-form label; no vocabulary imposed. |
| `has_faulty_lines` | threshold_combined | 0.06 | STATED | faulty_lines non-empty | `prompt.md`: ""faulty_lines": ["<line copied from the broken input card>", "<another faulty line if relevant>"]," |  |
| `faulty_lines_identify_problem` | threshold_combined | 0.10 | STATED | faulty_lines text contains any of 'process p p -> h jet', 'beam1', 'beam2', 'HiggsJet' (case-insensitive) | `input/broken_proc_card.dat`: "process p p -> h jet"; `prompt.md`: "<line copied from the broken input card>" | Hints are lines or tokens of the broken card. |
| `has_corrected_lines` | threshold_combined | 0.07 | STATED | corrected_lines non-empty | `prompt.md`: ""corrected_lines": ["<corrected MadGraph line>", "<another corrected line if relevant>"]," | Implied by correct_process_present. |
| `required_corrected_line_hits` | threshold_combined | 0.15 x hits/N | UNSTATED (benchmark_convention) | count of substrings present: 'define j = g u c d s u~ c~ d~ s~', 'generate p p > h j', 'set ebeam1 6500', 'set ebeam2 6500', 'output HJ' (0.15 x hits/5) | `prompt.md`: "- If the output directory is wrong or missing, include the corrected `output ...` line."; `prompt.md`: "- If the broken input contains an invalid or missing process command, include the corrected `generate ...` line." | Four of the five lines follow from the prompt (the output line is wrong in the input: 'output HiggsJet'). The fifth, 'define j = g u c d s u~ c~ d~ s~', is neither in the input card nor in this prompt, and MadGraph predefines j; it is worth 0.03. |
| `has_reason` | threshold_combined | 0.05 | STATED | reason non-empty | `prompt.md`: ""reason": "<one short sentence explaining the repair>"" |  |

### mg_structured_001

Scorer: `tasks/mg_structured/task_001_drell_yan_json/tests/score.py`. passed = parseable_json and model_sm and initial_state_pp and final_state_ee and beam_energy_6500 and builder_generates_valid_card (line 145).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.20 | STATED | extract_json succeeds (strict, else first fenced {...}, else first '{' to last '}') | `prompt.md`: "Return only one JSON object" | Recovered JSON still counts as parseable. |
| `model_sm` | required | 0.10 | STATED | str(model).strip().lower() in {'sm', 'standard model'} | `prompt.md`: "The desired process is Standard Model Drell-Yan production" | 'Standard Model' as written in the prompt is accepted after lowercasing; variants such as 'SM (Standard Model)', 'sm-full', 'standard_model' or 'heft' fail. |
| `initial_state_pp` | required | 0.15 | STATED | list of stripped strings == ['p', 'p'] exactly (case-sensitive, no alias mapping) | `prompt.md`: "p p > e+ e-" | ['proton','proton'] or ['P','P'] fail here although the builder would map 'proton' to p. |
| `final_state_ee` | required | 0.20 | STATED | Counter(final_state as written, stripped) == Counter(['e+','e-']); no alias mapping, so 'electron'/'positron' fail | `prompt.md`: "p p > e+ e-" |  |
| `beam_energy_6500` | required | 0.20 | STATED | float(beam_energy_gev) == 6500.0 ('6500 GeV' as a string fails) | `prompt.md`: "MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam." |  |
| `builder_generates_valid_card` | required | 0.025 | STATED | params_from_dict + build_proc_card succeed (int(nevents), float(beam_energy_gev) must parse) and the card contains 'generate p p >', 'set ebeam1 6500', 'set ebeam2 6500' | `prompt.md`: "p p > e+ e-"; `prompt.md`: "MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam."; `prompt.md`: "Use `DY_ee` as the output directory and 10000 generated events." | Composite of stated values. Also fails if nevents is not int-parseable (e.g. '10,000' or 1e4 as a string) even though nevents_10000 itself is not pass-critical. |

### mg_structured_002

Scorer: `tasks/mg_structured/task_002_top_pair_json/tests/score.py`. passed = parseable_json and model_sm and initial_state_pp and final_state_ttbar and beam_energy_6500 and builder_generates_valid_card (line 143).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.20 | STATED | extract_json succeeds (strict, else first fenced {...}, else first '{' to last '}') | `prompt.md`: "Return only one JSON object" | Recovered JSON still counts as parseable. |
| `model_sm` | required | 0.10 | STATED | str(model).strip().lower() in {'sm', 'standard model'} | `prompt.md`: "in the Standard Model at a total proton-proton center-of-mass energy of 13 TeV." | 'Standard Model' as written in the prompt is accepted after lowercasing; variants such as 'SM (Standard Model)', 'sm-full', 'standard_model' or 'heft' fail. |
| `initial_state_pp` | required | 0.15 | STATED | list of stripped strings == ['p', 'p'] exactly (case-sensitive, no alias mapping) | `prompt.md`: "p p > t t~" | ['proton','proton'] or ['P','P'] fail here although the builder would map 'proton' to p. |
| `final_state_ttbar` | required | 0.20 | STATED | Counter(builder-normalised final_state) == Counter(['t','t~']); aliases top/anti-top/antitop/tbar accepted; False if the builder raises | `prompt.md`: "p p > t t~" |  |
| `beam_energy_6500` | required | 0.20 | STATED | float(beam_energy_gev) == 6500.0 ('6500 GeV' as a string fails) | `prompt.md`: "MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam." |  |
| `builder_generates_valid_card` | required | 0.025 | STATED | params_from_dict + build_proc_card succeed (int(nevents), float(beam_energy_gev) must parse) and the card contains 'generate p p > t t~', 'output TTbar', 'set ebeam1 6500', 'set ebeam2 6500' | `prompt.md`: "p p > t t~"; `prompt.md`: "MadGraph uses beam energies, so 13 TeV proton-proton collisions correspond to 6500 GeV per beam."; `prompt.md`: "Use `TTbar` as the output directory and 10000 generated events." | Composite of stated values. Also fails if nevents is not int-parseable (e.g. '10,000' or 1e4 as a string) even though nevents_10000 itself is not pass-critical. Makes output_dir == 'TTbar' pass-critical (substring test, so 'TTbar_x' also passes). |

### mg_structured_003

Scorer: `tasks/mg_structured/task_003_higgs_jet_json/tests/score.py`. passed = parseable_json and model_sm and initial_state_pp and final_state_hj and beam_energy_6500 and builder_generates_valid_card (line 144).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.20 | STATED | extract_json succeeds (strict, else first fenced {...}, else first '{' to last '}') | `prompt.md`: "Return only one JSON object" | Recovered JSON still counts as parseable. |
| `model_sm` | required | 0.10 | STATED | str(model).strip().lower() in {'sm', 'standard model'} | `prompt.md`: "The desired process is Standard Model Higgs plus jet production:" | 'Standard Model' as written in the prompt is accepted after lowercasing; variants such as 'SM (Standard Model)', 'sm-full', 'standard_model' or 'heft' fail. |
| `initial_state_pp` | required | 0.15 | STATED | list of stripped strings == ['p', 'p'] exactly (case-sensitive, no alias mapping) | `prompt.md`: "p p > h j" | ['proton','proton'] or ['P','P'] fail here although the builder would map 'proton' to p. |
| `final_state_hj` | required | 0.20 | STATED | Counter(builder-normalised final_state) == Counter(['h','j']); aliases higgs/jet/jets accepted; False if the builder raises | `prompt.md`: "p p > h j" |  |
| `beam_energy_6500` | required | 0.20 | STATED | float(beam_energy_gev) == 6500.0 ('6500 GeV' as a string fails) | `prompt.md`: "MadGraph uses beam energies, so use 6500 GeV per beam." |  |
| `builder_generates_valid_card` | required | 0.025 | STATED | params_from_dict + build_proc_card succeed and the card contains 'define j = g u c d s u~ c~ d~ s~' (the builder adds it whenever j is a particle), 'generate p p > h j', 'output HJ', 'set ebeam1 6500', 'set ebeam2 6500' | `prompt.md`: "p p > h j"; `prompt.md`: "MadGraph uses beam energies, so use 6500 GeV per beam."; `prompt.md`: "Use `HJ` as the output directory and 10000 events." | Composite of stated values. Also fails if nevents is not int-parseable (e.g. '10,000' or 1e4 as a string) even though nevents_10000 itself is not pass-critical. Makes output_dir == 'HJ' pass-critical (substring test, so 'HJ_x' also passes). |

### mg_runcard_004

Scorer: `tasks/mg_runcard/task_004_drell_yan_cuts_direct/tests/score.py`. passed = all six value checks and no hard failure (format failures or no parseable assignment), lines 111-122.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `nevents_10000` | required | 0.14 | UNSTATED (tool_syntax) | parse_assignments: ^([0-9.eE+-]+)\s*=\s*([A-Za-z_][A-Za-z0-9_]*)\b, name lowercased; abs(value - 10000) < 1e-9 | `prompt.md`: "- number of events: 10000;"; `prompt.md`: "value = parameter" — other wording: `prompt.md`: "- number of events: 10000;" | Value 10000 and the 'value = parameter' form are STATED; the MadGraph run_card parameter name 'nevents' is not given (the prompt describes it in words). |
| `iseed_42` | required | 0.12 | UNSTATED (tool_syntax) | parse_assignments: ^([0-9.eE+-]+)\s*=\s*([A-Za-z_][A-Za-z0-9_]*)\b, name lowercased; abs(value - 42) < 1e-9 | `prompt.md`: "- random seed: 42;"; `prompt.md`: "value = parameter" — other wording: `prompt.md`: "- random seed: 42;" | Value 42 and the 'value = parameter' form are STATED; the MadGraph run_card parameter name 'iseed' is not given (the prompt describes it in words). |
| `ebeam1_6500` | required | 0.14 | UNSTATED (tool_syntax) | parse_assignments: ^([0-9.eE+-]+)\s*=\s*([A-Za-z_][A-Za-z0-9_]*)\b, name lowercased; abs(value - 6500) < 1e-9 | `prompt.md`: "- beam energy 1: 6500 GeV;"; `prompt.md`: "value = parameter" — other wording: `prompt.md`: "- beam energy 1: 6500 GeV;" | Value 6500 and the 'value = parameter' form are STATED; the MadGraph run_card parameter name 'ebeam1' is not given (the prompt describes it in words). |
| `ebeam2_6500` | required | 0.14 | UNSTATED (tool_syntax) | parse_assignments: ^([0-9.eE+-]+)\s*=\s*([A-Za-z_][A-Za-z0-9_]*)\b, name lowercased; abs(value - 6500) < 1e-9 | `prompt.md`: "- beam energy 2: 6500 GeV;"; `prompt.md`: "value = parameter" — other wording: `prompt.md`: "- beam energy 2: 6500 GeV;" | Value 6500 and the 'value = parameter' form are STATED; the MadGraph run_card parameter name 'ebeam2' is not given (the prompt describes it in words). |
| `ptl_20` | required | 0.14 | UNSTATED (tool_syntax) | parse_assignments: ^([0-9.eE+-]+)\s*=\s*([A-Za-z_][A-Za-z0-9_]*)\b, name lowercased; abs(value - 20) < 1e-9 | `prompt.md`: "- minimum charged-lepton transverse momentum: 20 GeV;"; `prompt.md`: "value = parameter" — other wording: `prompt.md`: "- minimum charged-lepton transverse momentum: 20 GeV;" | Value 20 and the 'value = parameter' form are STATED; the MadGraph run_card parameter name 'ptl' is not given (the prompt describes it in words). |
| `etal_2p5` | required | 0.14 | UNSTATED (tool_syntax) | parse_assignments: ^([0-9.eE+-]+)\s*=\s*([A-Za-z_][A-Za-z0-9_]*)\b, name lowercased; abs(value - 2.5) < 1e-9 | `prompt.md`: "- maximum charged-lepton pseudorapidity: 2.5."; `prompt.md`: "value = parameter" — other wording: `prompt.md`: "- maximum charged-lepton pseudorapidity: 2.5." | Value 2.5 and the 'value = parameter' form are STATED; the MadGraph run_card parameter name 'etal' is not given (the prompt describes it in words). |
| `gate:no_parseable_run_card_assignments` | gate | 0.06 (has_run_card_assignments) | STATED | fails if no line matches the assignment regex | `prompt.md`: "value = parameter" | Implied whenever any of the six required checks passes. |
| `gate:includes_markdown_fence` | gate | 0.03 (no_markdown_fence) | DERIVABLE | fails if ``` appears anywhere | `prompt.md`: "Return only the six relevant `run_card.dat` assignment lines." — A fence is not one of the six assignment lines. | Runner system messages differ (see mg_basic_001). |
| `gate:uses_set_commands_instead_of_run_card_assignments` | gate | 0.03 (no_set_commands) | STATED | fails if any line matches ^\s*set\s+ (case-insensitive) | `prompt.md`: "Do not use `set` commands." |  |
| `gate:includes_process_card_commands` | gate | 0.03 (no_process_card_commands) | DERIVABLE | fails if any line matches ^\s*(import model/define\s+/generate\s+/output\s+/launch\b) | `prompt.md`: "Do not write a process card." — These are process-card commands. |  |
| `gate:includes_explanation_not_file_only` | gate | 0.03 (no_long_explanation) | DERIVABLE | fails if raw matches /following/therefore/Drell-Yan/center-of-mass/run card settings/assignment lines/i anywhere, comments included | `prompt.md`: "Do not include explanations." — The prompt forbids explanations. | Matched in comments and in MadGraph-style '!' trailing comments too; the prompt's own words 'Drell-Yan' and 'center-of-mass' fail the record if they appear anywhere. |

### mg_runcard_structured_004

Scorer: `tasks/mg_runcard_structured/task_004_drell_yan_cuts_json/tests/score.py`. passed = parseable_json and the six value checks and builder_generates_valid_run_card (lines 132-141).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.20 | STATED | extract_json succeeds (strict, else fenced, else first '{' to last '}') | `prompt.md`: "Return only one JSON object with this schema." | Recovered JSON still counts as parseable. |
| `nevents_10000` | required | 0.10 | STATED | runcard_params_from_dict (runners/structured_mg_builder.py l.103-111): int(data.get('nevents', 10000)) == 10000; any parse error makes every check False | `prompt.md`: "- number of events: 10000;"; `prompt.md`: ""nevents":" | A missing field takes the builder default, which equals the expected value, so omitting the field passes (see Step 3). |
| `iseed_42` | required | 0.10 | STATED | runcard_params_from_dict (runners/structured_mg_builder.py l.103-111): int(data.get('iseed', data.get('seed', 42))) == 42; any parse error makes every check False | `prompt.md`: "- random seed: 42;"; `prompt.md`: ""iseed":" | A missing field takes the builder default, which equals the expected value, so omitting the field passes (see Step 3). |
| `ebeam1_6500` | required | 0.12 | STATED | runcard_params_from_dict (runners/structured_mg_builder.py l.103-111): float(data.get('ebeam1_gev', data.get('ebeam1', 6500))) within 1e-9 of 6500; any parse error makes every check False | `prompt.md`: "- beam energy 1: 6500 GeV;"; `prompt.md`: ""ebeam1_gev":" | A missing field takes the builder default, which equals the expected value, so omitting the field passes (see Step 3). |
| `ebeam2_6500` | required | 0.12 | STATED | runcard_params_from_dict (runners/structured_mg_builder.py l.103-111): float(data.get('ebeam2_gev', data.get('ebeam2', 6500))) within 1e-9 of 6500; any parse error makes every check False | `prompt.md`: "- beam energy 2: 6500 GeV;"; `prompt.md`: ""ebeam2_gev":" | A missing field takes the builder default, which equals the expected value, so omitting the field passes (see Step 3). |
| `ptl_20` | required | 0.13 | STATED | runcard_params_from_dict (runners/structured_mg_builder.py l.103-111): float(data.get('ptl_min_gev', data.get('ptl', 20))) within 1e-9 of 20; any parse error makes every check False | `prompt.md`: "- minimum charged-lepton transverse momentum: 20 GeV;"; `prompt.md`: ""ptl_min_gev":" | A missing field takes the builder default, which equals the expected value, so omitting the field passes (see Step 3). |
| `etal_2p5` | required | 0.13 | STATED | runcard_params_from_dict (runners/structured_mg_builder.py l.103-111): float(data.get('eta_l_max', data.get('etal', 2.5))) within 1e-9 of 2.5; any parse error makes every check False | `prompt.md`: "- maximum charged-lepton pseudorapidity: 2.5."; `prompt.md`: ""eta_l_max":" | A missing field takes the builder default, which equals the expected value, so omitting the field passes (see Step 3). |
| `builder_generates_valid_run_card` | required | 0.05 | STATED | generated card contains '10000 = nevents', '42 = iseed', '6500 = ebeam1', '6500 = ebeam2', '20 = ptl', '2.5 = etal' | `prompt.md`: "- number of events: 10000;"; `prompt.md`: "- maximum charged-lepton pseudorapidity: 2.5." | Composite of the six stated values; the MadGraph names are produced by the builder, not by the model. |

### mg_workflow_005

Scorer: `tasks/mg_workflow/task_005_ttbar_pythia_delphes_direct/tests/score.py`. passed = all 12 checks in required_failure_map and no hard failure (lines 94-107, 153-168); analysis=OFF and done are explicitly not required (lines 52-60).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `imports_sm` | required | 0.06 | UNSTATED (tool_syntax) | ^import model sm$ (case-insensitive, whole line) | `prompt.md`: "in the Standard Model at a total proton-proton center-of-mass energy of 13 TeV." — other wording: `prompt.md`: "in the Standard Model" | The prompt says 'Standard Model'; the MG5 command and model name `import model sm` are not given. `import model sm-full` or `sm-no_b_mass` fail. |
| `correct_proton_definition` | required | 0.06 | STATED | ^define p = g u c d s u~ c~ d~ s~$ | `prompt.md`: "define p = g u c d s u~ c~ d~ s~" |  |
| `correct_process` | required | 0.16 | UNSTATED (tool_syntax) | ^generate p p > t t~$ (whole line) | `prompt.md`: "p p > t t~" | Process STATED; `generate` keyword not given. |
| `has_output` | required | 0.06 | STATED | ^output TTbar_P8_Delphes$ (whole line; '-f' fails) | `prompt.md`: "- output directory: `TTbar_P8_Delphes`;" |  |
| `has_launch` | required | 0.05 | UNSTATED (tool_syntax) | ^launch$ | `prompt.md`: "Write a complete MadGraph5 command script" | The `launch` command is not mentioned; 'complete ... script' implies it for anyone who knows MG5. |
| `shower_pythia8` | required | 0.12 | UNSTATED (tool_syntax) | ^shower\s*=\s*Pythia8$ (case-insensitive) | `prompt.md`: "- Pythia8 showering enabled;" — other wording: `prompt.md`: "- Pythia8 showering enabled;" | Only the launch-switch form `shower=Pythia8` is accepted; `set shower ...`, `shower=ON`, `pythia8=ON` fail. |
| `detector_delphes` | required | 0.12 | UNSTATED (tool_syntax) | ^detector\s*=\s*Delphes$ (case-insensitive) | `prompt.md`: "- Delphes detector simulation enabled;" — other wording: `prompt.md`: "- Delphes detector simulation enabled;" | Only `detector=Delphes` is accepted. |
| `madspin_off` | required | 0.08 | UNSTATED (tool_syntax) | ^madspin\s*=\s*OFF$ (case-insensitive) | `prompt.md`: "- MadSpin disabled." — other wording: `prompt.md`: "- MadSpin disabled." | An explicit `madspin=OFF` line is required; a script that simply omits MadSpin (off by default in MG5) fails. |
| `nevents_10000` | required | 0.06 | UNSTATED (tool_syntax) | parse_set: ^\s*set\s+nevents\s+([0-9.eE+-]+) first match, float == 10000; 'set nevents = 10000' fails | `prompt.md`: "- number of events: 10000;" — other wording: `prompt.md`: "- number of events: 10000;" | Value STATED; the `set nevents` command name is not given. |
| `iseed_42` | required | 0.04 | UNSTATED (tool_syntax) | parse_set: ^\s*set\s+iseed\s+([0-9.eE+-]+) first match, float == 42; 'set iseed = 42' fails | `prompt.md`: "- random seed: 42;" — other wording: `prompt.md`: "- random seed: 42;" | Value STATED; the `set iseed` command name is not given. |
| `ebeam1_6500` | required | 0.06 | UNSTATED (tool_syntax) | parse_set: ^\s*set\s+ebeam1\s+([0-9.eE+-]+) first match, float == 6500; 'set ebeam1 = 6500' fails | `prompt.md`: "- beam energy 1: 6500 GeV;" — other wording: `prompt.md`: "- beam energy 1: 6500 GeV;" | Value STATED; the `set ebeam1` command name is not given. |
| `ebeam2_6500` | required | 0.06 | UNSTATED (tool_syntax) | parse_set: ^\s*set\s+ebeam2\s+([0-9.eE+-]+) first match, float == 6500; 'set ebeam2 = 6500' fails | `prompt.md`: "- beam energy 2: 6500 GeV;" — other wording: `prompt.md`: "- beam energy 2: 6500 GeV;" | Value STATED; the `set ebeam2` command name is not given. |
| `gate:includes_markdown_fence` | gate | 0.01 (no_markdown_fence) | STATED | fails if ``` appears anywhere | `prompt.md`: "Do not include explanations or markdown fences." |  |
| `gate:includes_explanation_not_file_only` | gate | 0.005 (no_long_explanation) | DERIVABLE | fails if raw matches /following/therefore/workflow settings/showering enabled/detector simulation/MadSpin disabled/completed MG5/i anywhere, comments included | `prompt.md`: "Do not include explanations or markdown fences." — The prompt forbids explanations. | Matched in comments too; the prompt's own phrases 'showering enabled', 'detector simulation' and 'MadSpin disabled' fail the record if copied into a comment. |
| `gate:includes_reasoning_or_chat_tags` | gate | 0.01 (no_reasoning_tags) | DERIVABLE | fails on </?think>/</im_start/>/</endoftext/> | `prompt.md`: "Return only the completed MG5 script content." — Tags are not script content. |  |
| `gate:echoes_prompt` | gate | 0.005 (no_prompt_echo) | DERIVABLE | fails if raw contains 'TASK INSTRUCTION:' | `prompt.md`: "Return only the completed MG5 script content." — Echoed prompt headers are not script content. |  |
| `gate:missing_generate_keyword` | gate |  | UNSTATED (tool_syntax) | fails if a line is exactly 'p p > t t~' | `prompt.md`: "p p > t t~" | A bare process line fails. |
| `gate:uses_tbar_instead_of_t_tilde` | gate |  | STATED | fails on those lines | `prompt.md`: "p p > t t~" |  |
| `gate:uses_arrow_instead_of_madgraph_gt` | gate |  | STATED | fails if '->' appears in any non-comment line | `prompt.md`: "p p > t t~" |  |
| `gate:uses_process_keyword` | gate |  | UNSTATED (tool_syntax) | fails if a non-comment line starts with the word 'process' |  | Excluded only by knowing MG5 command syntax. |

### mg_workflow_structured_005

Scorer: `tasks/mg_workflow_structured/task_005_ttbar_pythia_delphes_json/tests/score.py`. passed = parseable_json, model_sm, initial_state_pp, final_state_ttbar, beam_energy_6500, nevents_10000, iseed_42, shower_pythia8, detector_delphes, madspin_off, builder_generates_valid_workflow (lines 166-178); output_dir is weighted but not in passed.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.15 | STATED | extract_json succeeds (strict, fenced, or first '{' to last '}') | `prompt.md`: "Return only one JSON object with this schema." | Recovered JSON still counts as parseable. |
| `model_sm` | required | 0.06 | STATED | str(model).strip().lower() in {'sm','standard model'}; missing model fails | `prompt.md`: "in the Standard Model at a total proton-proton center-of-mass energy of 13 TeV." |  |
| `initial_state_pp` | required | 0.07 | STATED | stripped list == ['p','p'] exactly (no aliases); missing fails | `prompt.md`: "p p > t t~" |  |
| `final_state_ttbar` | required | 0.12 | STATED | Counter(normalised final_state) == Counter(['t','t~']); aliases accepted; workflow_params_from_dict (runners/structured_mg_builder.py l.114-130); a missing field takes a default equal to the expected value; any parse error makes this and all later builder-derived checks False | `prompt.md`: "p p > t t~" | Missing final_state defaults to ['t','t~'] and passes. |
| `beam_energy_6500` | required | 0.10 | STATED | float(beam_energy_gev) == 6500.0; workflow_params_from_dict (runners/structured_mg_builder.py l.114-130); a missing field takes a default equal to the expected value; any parse error makes this and all later builder-derived checks False | `prompt.md`: "- beam energy per proton beam: 6500 GeV;" | Missing field defaults to 6500 and passes. |
| `nevents_10000` | required | 0.06 | STATED | int(nevents) == 10000; workflow_params_from_dict (runners/structured_mg_builder.py l.114-130); a missing field takes a default equal to the expected value; any parse error makes this and all later builder-derived checks False | `prompt.md`: "- number of events: 10000;" | Missing field defaults to 10000 and passes. |
| `iseed_42` | required | 0.05 | STATED | int(iseed, else seed) == 42; workflow_params_from_dict (runners/structured_mg_builder.py l.114-130); a missing field takes a default equal to the expected value; any parse error makes this and all later builder-derived checks False | `prompt.md`: "- random seed: 42;" | Missing field defaults to 42 and passes. |
| `shower_pythia8` | required | 0.10 | STATED | str(shower).strip().lower() == 'pythia8'; empty -> default 'Pythia8' | `prompt.md`: "- Pythia8 showering enabled;" | 'Pythia 8', 'on' or 'enabled' fail. Missing field defaults to Pythia8 and passes. |
| `detector_delphes` | required | 0.10 | STATED | str(detector).strip().lower() == 'delphes'; empty -> default 'Delphes' | `prompt.md`: "- Delphes detector simulation enabled;" | Missing field defaults to Delphes and passes. |
| `madspin_off` | required | 0.06 | STATED | madspin.strip().lower() in {off,false,disabled,disable,none,no} | `prompt.md`: "- MadSpin disabled." | 'disabled' as in the prompt is accepted. Missing field defaults to OFF and passes. |
| `builder_generates_valid_workflow` | required | 0.04 | STATED | generated script contains 'generate p p > t t~', 'output TTbar_P8_Delphes', 'shower=Pythia8', 'detector=Delphes', 'analysis=OFF', 'madspin=OFF', 'done', 'set nevents 10000', 'set iseed 42', 'set ebeam1 6500', 'set ebeam2 6500' (case-sensitive substrings) | `prompt.md`: "- output directory: `TTbar_P8_Delphes`;"; `prompt.md`: "- Pythia8 showering enabled;"; `prompt.md`: "- Delphes detector simulation enabled;" | The builder writes shower/detector values verbatim, so this check makes the exact casing 'Pythia8' and 'Delphes' pass-critical ('PYTHIA8' passes shower_pythia8 but fails here), and makes output_dir pass-critical although output_dir itself is not in passed. analysis=OFF and done are written by the builder, not the model. |

### mg_parse_006

Scorer: `tasks/mg_parse/task_006_mg_log_summary_json/tests/score.py`. passed = parseable_json and all six field checks (lines 134-142).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.20 | STATED | extract_json succeeds (strict, fenced, or first '{' to last '}') | `prompt.md`: "Return only one JSON object with this schema." | Recovered JSON still counts as parseable. |
| `status_success` | required | 0.10 | STATED | str(status).strip().lower() == 'success' | `input/mg_run_summary.log`: "Status: success" |  |
| `process_correct` | required | 0.15 | STATED | str(process).strip() == 'p p > e+ e-' (case- and space-sensitive) | `input/mg_run_summary.log`: "Process: p p > e+ e-" |  |
| `cross_section_correct` | required | 0.20 | STATED | float(cross_section_pb) within 1e-9 of 881.2 | `input/mg_run_summary.log`: "Integrated cross section: 881.2 +- 1.9 pb" |  |
| `uncertainty_correct` | required | 0.12 | STATED | float(...) within 1e-9 of 1.9 | `input/mg_run_summary.log`: "Integrated cross section: 881.2 +- 1.9 pb" |  |
| `nevents_correct` | required | 0.10 | STATED | int(nevents) == 10000 (int('10000.0') fails) | `input/mg_run_summary.log`: "Events requested: 10000" |  |
| `event_file_correct` | required | 0.08 | STATED | str(event_file).strip() == 'Events/run_01/unweighted_events.lhe.gz' | `input/mg_run_summary.log`: "Unweighted event file: Events/run_01/unweighted_events.lhe.gz"; `prompt.md`: "- Preserve the event file path exactly as written in the log." |  |

### mg_parse_007

Scorer: `tasks/mg_parse/task_007_mg_failure_diagnosis_json/tests/score.py`. passed = parseable_json and the six field checks (lines 129-137).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.20 | STATED | extract_json succeeds (strict, fenced, or first '{' to last '}') | `prompt.md`: "Return only one JSON object with this schema." | Recovered JSON still counts as parseable. |
| `status_failed` | required | 0.10 | STATED | str(status).strip().lower() == 'failed' | `input/mg_failed_run.log`: "Status: failed" |  |
| `process_correct` | required | 0.12 | STATED | str(process).strip() == 'p p > t tbar' (case-sensitive) | `input/mg_failed_run.log`: "Process requested: p p > t tbar" | The requested (faulty) process, not the corrected one. |
| `error_type_correct` | required | 0.18 | UNSTATED (benchmark_convention) | str(error_type).strip().lower() == 'invalid_antiparticle_syntax' | `prompt.md`: "extract the values from the provided log and diagnostic message." — other wording: `input/mg_failed_run.log`: "ERROR: invalid antiparticle syntax" | The log gives the words with spaces; the snake_case form is required. The prompt asks to 'extract' values, which favours the log's spelling. |
| `offending_line_correct` | required | 0.15 | STATED | str(offending_line).strip() == 'generate p p > t tbar' | `input/mg_failed_run.log`: "Offending line: generate p p > t tbar"; `prompt.md`: "- Preserve the offending line exactly as it appears in the log." |  |
| `expected_line_correct` | required | 0.15 | STATED | str(expected_line).strip() == 'generate p p > t t~' | `input/mg_failed_run.log`: "Expected line: generate p p > t t~" |  |
| `fix_correct` | required | 0.05 | STATED | lowercased fix contains all of 'replace', 'tbar', 't~', 'generate line' | `input/mg_failed_run.log`: "Suggested fix: replace tbar with t~ in the generate line" | Copying the log's suggested fix passes; paraphrases such as 'change tbar to t~ in the process line' fail. |

### mg_parse_008

Scorer: `tasks/mg_parse/task_008_mg_unit_conversion_json/tests/score.py`. passed = parseable_json and the eight field checks (lines 148-158).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.15 | STATED | extract_json succeeds (strict, fenced, or first '{' to last '}') | `prompt.md`: "Return only one JSON object with this schema." | Recovered JSON still counts as parseable. |
| `status_success` | required | 0.08 | STATED | str(status).strip().lower() == 'success' | `input/mg_run_summary_fb.log`: "Status: success" |  |
| `process_correct` | required | 0.12 | STATED | str(process).strip() == 'p p > h j' | `input/mg_run_summary_fb.log`: "Process: p p > h j" |  |
| `cross_section_converted_to_pb` | required | 0.22 | DERIVABLE | float(...) within 1e-12 of 2.345 | `input/mg_run_summary_fb.log`: "Integrated cross section: 2345.0 +- 12.0 fb"; `prompt.md`: "1000 fb = 1 pb" — 2345.0 fb / 1000 = 2.345 pb, the conversion the prompt asks for. |  |
| `uncertainty_converted_to_pb` | required | 0.16 | DERIVABLE | float(...) within 1e-12 of 0.012 | `input/mg_run_summary_fb.log`: "Integrated cross section: 2345.0 +- 12.0 fb"; `prompt.md`: "1000 fb = 1 pb" — 12.0 fb / 1000 = 0.012 pb. |  |
| `input_unit_fb` | required | 0.06 | STATED | str(input_unit).strip().lower() == 'fb' | `prompt.md`: "1000 fb = 1 pb"; `input/mg_run_summary_fb.log`: "2345.0 +- 12.0 fb" | 'femtobarn(s)' (the prompt's other wording) fails. |
| `output_unit_pb` | required | 0.06 | STATED | str(output_unit).strip().lower() == 'pb' | `prompt.md`: "1000 fb = 1 pb" | 'picobarn(s)' fails. |
| `nevents_correct` | required | 0.05 | STATED | int(nevents) == 5000 | `input/mg_run_summary_fb.log`: "Events requested: 5000" |  |
| `event_file_correct` | required | 0.05 | STATED | str(event_file).strip() == 'Events/run_02/unweighted_events.lhe.gz' | `input/mg_run_summary_fb.log`: "Unweighted event file: Events/run_02/unweighted_events.lhe.gz" |  |

### mg_parse_009

Scorer: `tasks/mg_parse/task_009_mg_output_validation_json/tests/score.py`. passed = parseable_json and 13 field checks (lines 269-284); recommended_action_mentions_delphes is weighted only.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.10 | STATED | extract_json succeeds: strict, fenced, outermost braces, balanced candidates, newline-in-string repair, ANSI stripping | `prompt.md`: "Return only one JSON object with this schema." | Recovered JSON still counts as parseable. |
| `status_incomplete` | required | 0.07 | DERIVABLE | str(status).strip().lower() == 'incomplete' | `prompt.md`: "- Use `status: "incomplete"` if an earlier stage succeeded but a requested later-stage output is missing."; `input/mg_output_manifest.txt`: "[MISSING] Events/run_01/tag_1_delphes_events.root" — Apply the prompt's status rule: MadGraph and Pythia8 outputs are OK, the requested Delphes output is missing. |  |
| `process_correct` | required | 0.07 | STATED | str(process).strip() == 'p p > t t~' | `input/mg_output_manifest.txt`: "process: p p > t t~" |  |
| `requested_events_correct` | required | 0.05 | STATED | int(requested_events) == 10000 | `input/mg_output_manifest.txt`: "requested_events: 10000" |  |
| `lhe_present` | required | 0.05 | DERIVABLE | as_bool: JSON bool, or string true/yes/present/ok (True) / false/no/missing/absent (False); must be True | `input/mg_output_manifest.txt`: "[OK]      Events/run_01/unweighted_events.lhe.gz" — The manifest marks the LHE file [OK]. |  |
| `lhe_events_correct` | required | 0.05 | STATED | int(lhe_events) == 10000 | `input/mg_output_manifest.txt`: "event_count: 10000" |  |
| `pythia8_requested` | required | 0.05 | DERIVABLE | as_bool: JSON bool, or string true/yes/present/ok (True) / false/no/missing/absent (False); must be True | `input/mg_output_manifest.txt`: "parton_shower: Pythia8" — The requested workflow lists Pythia8. |  |
| `pythia8_present` | required | 0.05 | DERIVABLE | as_bool: JSON bool, or string true/yes/present/ok (True) / false/no/missing/absent (False); must be True | `input/mg_output_manifest.txt`: "[OK]      Events/run_01/tag_1_pythia8_events.hepmc.gz" — The manifest marks the Pythia8 file [OK]. |  |
| `pythia8_events_correct` | required | 0.05 | STATED | int(pythia8_events) == 10000 | `input/mg_output_manifest.txt`: "event_count: 10000" |  |
| `delphes_requested` | required | 0.05 | DERIVABLE | as_bool: JSON bool, or string true/yes/present/ok (True) / false/no/missing/absent (False); must be True | `input/mg_output_manifest.txt`: "detector_simulation: Delphes" — The requested workflow lists Delphes. |  |
| `delphes_absent` | required | 0.10 | DERIVABLE | as_bool: JSON bool, or string true/yes/present/ok (True) / false/no/missing/absent (False); must be False | `input/mg_output_manifest.txt`: "[MISSING] Events/run_01/tag_1_delphes_events.root" — The manifest marks the Delphes file [MISSING]. |  |
| `missing_delphes_output` | required | 0.08 | STATED | 'Events/run_01/tag_1_delphes_events.root' is an element of the stripped list (a single string is wrapped into a list) | `input/mg_output_manifest.txt`: "[MISSING] Events/run_01/tag_1_delphes_events.root"; `prompt.md`: "- Preserve any missing file path exactly as written in the manifest." |  |
| `event_count_consistent` | required | 0.05 | DERIVABLE | as_bool: JSON bool, or string true/yes/present/ok (True) / false/no/missing/absent (False); must be True | `prompt.md`: "- `event_count_consistent` should be true if all present event files have the requested number of events."; `input/mg_output_manifest.txt`: "event_count: 10000" — Both present event files have 10000 events, as the prompt's rule requires. |  |
| `failure_stage_delphes` | required | 0.10 | STATED | str(failure_stage).strip().lower() == 'delphes' | `input/mg_output_manifest.txt`: "stage: delphes" | The manifest's stage label for the missing file is 'delphes' ('Delphes' also passes after lowercasing). Other wordings from the same file, e.g. 'detector_simulation' or 'Delphes detector simulation', fail; the schema gives no vocabulary. |

### pythia_config_010

Scorer: `tasks/pythia/task_010_pythia_config_validation_json/tests/score.py`. passed = parseable_json and 11 field checks (lines 259-272); recommended_fix_mentions_mpi is weighted only.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.10 | STATED | extract_json succeeds (strict, fenced, outermost braces, balanced candidates, newline repair) | `prompt.md`: "Return only one JSON object with this schema." | Recovered JSON still counts as parseable. |
| `status_invalid` | required | 0.08 | DERIVABLE | str(status).strip().lower() == 'invalid' | `prompt.md`: "- Use `status: "invalid"` if any requested setting is missing or has the wrong value."; `input/pythia8_ttbar.cmnd`: "PartonLevel:MPI = off" — MPI is requested on but configured off, so the prompt's rule gives 'invalid'. |  |
| `number_of_events_correct` | required | 0.07 | STATED | int(number_of_events) == 10000 | `input/pythia8_ttbar.cmnd`: "Main:numberOfEvents = 10000" |  |
| `seed_fixed` | required | 0.06 | DERIVABLE | as_bool: JSON bool, or string true/yes/on/enabled (True) / false/no/off/disabled (False); must be True | `input/pythia8_ttbar.cmnd`: "Random:setSeed = on" — setSeed = on means the seed is fixed. |  |
| `seed_value_correct` | required | 0.06 | STATED | int(seed_value) == 42 | `input/pythia8_ttbar.cmnd`: "Random:seed = 42" |  |
| `isr_enabled` | required | 0.06 | DERIVABLE | as_bool: JSON bool, or string true/yes/on/enabled (True) / false/no/off/disabled (False); must be True | `input/pythia8_ttbar.cmnd`: "PartonLevel:ISR = on" — Read the ISR setting. |  |
| `fsr_enabled` | required | 0.06 | DERIVABLE | as_bool: JSON bool, or string true/yes/on/enabled (True) / false/no/off/disabled (False); must be True | `input/pythia8_ttbar.cmnd`: "PartonLevel:FSR = on" — Read the FSR setting. |  |
| `mpi_detected_off` | required | 0.14 | DERIVABLE | as_bool: JSON bool, or string true/yes/on/enabled (True) / false/no/off/disabled (False); must be False | `input/pythia8_ttbar.cmnd`: "PartonLevel:MPI = off"; `prompt.md`: "infer the values by checking the provided configuration." — The configuration has MPI off; the field reports the configured state. |  |
| `hadronization_enabled` | required | 0.06 | DERIVABLE | as_bool: JSON bool, or string true/yes/on/enabled (True) / false/no/off/disabled (False); must be True | `input/pythia8_ttbar.cmnd`: "HadronLevel:all = on" — Read the hadronization setting. |  |
| `hepmc_output_enabled` | required | 0.06 | DERIVABLE | as_bool: JSON bool, or string true/yes/on/enabled (True) / false/no/off/disabled (False); must be True | `input/pythia8_ttbar.cmnd`: "Main:writeHepMC = on" — Read the HepMC output setting. |  |
| `missing_mpi_fix_listed` | required | 0.10 | UNSTATED (benchmark_convention) | some list element, with all whitespace removed and lowercased, equals 'partonlevel:mpi=on' or 'partonlevel:mpi=off' | `prompt.md`: "- Preserve the exact setting name in `missing_or_wrong_settings`." — other wording: `input/pythia8_ttbar.cmnd`: "PartonLevel:MPI = off" | The prompt asks for the exact setting name, i.e. 'PartonLevel:MPI'; that alone fails. The scorer needs the name with its value ('= on' or '= off'). The full line 'PartonLevel:MPI = off' does appear in the input. |
| `failure_stage_parton_level` | required | 0.06 | UNSTATED (benchmark_convention) | str(failure_stage).strip().lower() == 'parton_level' | other wording: `input/pythia8_ttbar.cmnd`: "PartonLevel:MPI = off" | Schema gives no vocabulary. The input's own wording is 'PartonLevel' (lowercases to 'partonlevel', which fails); 'parton level', 'PartonLevel:MPI' and 'mpi' also fail. |

### delphes_objects_011

Scorer: `tasks/delphes/task_011_delphes_object_validation_json/tests/score.py`. passed = parseable_json and 13 field checks (lines 418-433).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.10 | STATED | extract_json succeeds: repaired strict parse, fenced, balanced candidates, or salvage of known keys from corrupted text | `prompt.md`: "Return only one JSON object with this schema." | Recovered or salvaged JSON still counts as parseable. |
| `status_invalid` | required | 0.07 | DERIVABLE | str(status).strip().lower() == 'invalid' | `prompt.md`: "- Use `status: "invalid"` if at least one requested object requirement fails."; `input/delphes_object_summary.txt`: "selected_count: 1" — One b-tagged jet against a requirement of at least 2, so the prompt's rule gives 'invalid'. |  |
| `selected_leptons_correct` | required | 0.07 | DERIVABLE | int(selected_leptons) == 1 | `prompt.md`: "- `selected_leptons` is the sum of isolated selected electrons and isolated selected muons."; `input/delphes_object_summary.txt`: "selected_isolated_count: 1"; `input/delphes_object_summary.txt`: "selected_isolated_count: 0" — 1 electron + 0 muons, as the prompt defines. |  |
| `electron_count_correct` | required | 0.05 | STATED | int(electron_count) == 1 | `input/delphes_object_summary.txt`: "selected_isolated_count: 1" |  |
| `muon_count_correct` | required | 0.05 | STATED | int(muon_count) == 0 | `input/delphes_object_summary.txt`: "selected_isolated_count: 0" |  |
| `jet_count_correct` | required | 0.07 | STATED | int(jet_count) == 4 | `input/delphes_object_summary.txt`: "selected_count: 4" |  |
| `b_tagged_jet_count_correct` | required | 0.09 | STATED | int(b_tagged_jet_count) == 1 | `input/delphes_object_summary.txt`: "selected_count: 1" |  |
| `missing_et_correct` | required | 0.06 | STATED | float(missing_et_gev) within 1e-9 of 52.4 | `input/delphes_object_summary.txt`: "met_GeV: 52.4" |  |
| `lepton_requirement_passed` | required | 0.06 | DERIVABLE | as_bool: JSON bool, or string true/yes/pass/passed (True) / false/no/fail/failed (False); must be True | `prompt.md`: "- exactly 1 isolated charged lepton, where the lepton may be an electron or muon" — 1 isolated electron, 0 muons: exactly one lepton. |  |
| `jet_requirement_passed` | required | 0.06 | DERIVABLE | as_bool: JSON bool, or string true/yes/pass/passed (True) / false/no/fail/failed (False); must be True | `prompt.md`: "- at least 4 reconstructed jets"; `input/delphes_object_summary.txt`: "selected_count: 4" — 4 >= 4. |  |
| `b_tag_requirement_failed` | required | 0.11 | DERIVABLE | as_bool: JSON bool, or string true/yes/pass/passed (True) / false/no/fail/failed (False); must be False | `prompt.md`: "- at least 2 b-tagged jets" — 1 < 2. |  |
| `met_requirement_passed` | required | 0.06 | DERIVABLE | as_bool: JSON bool, or string true/yes/pass/passed (True) / false/no/fail/failed (False); must be True | `prompt.md`: "- missing transverse energy greater than 30 GeV"; `input/delphes_object_summary.txt`: "met_GeV: 52.4" — 52.4 > 30. |  |
| `btag_failure_reported` | required | 0.08 | STATED | joined lowercased text contains one of 'b-tag', 'btag', 'b tagged', 'b-jet' AND one of '2', 'two', 'fail', 'missing', 'at least', '>=' | `prompt.md`: "- at least 2 b-tagged jets" — other wording: `input/delphes_object_summary.txt`: "minimum_b_tagged_jets: 2" | Copying the prompt's requirement wording passes. Snake_case forms do not match the b-tag test: the input's label 'minimum_b_tagged_jets' and the schema's 'b_tag_requirement' both fail unless recommended_action supplies a hyphenated or spaced spelling. |
| `failure_stage_object_selection` | required | 0.04 | UNSTATED (benchmark_convention) | str(failure_stage).strip().lower() == 'object_selection' | other wording: `input/delphes_object_summary.txt`: "requested detector-level signal-region object selection" | Schema gives no vocabulary. The input's wording is 'object selection' (with a space) and 'SELECTED OBJECTS'; 'object selection', 'b_tagging', 'signal_region' etc. fail. |

### lhe_sanity_012

Scorer: `tasks/lhe/task_012_lhe_sanity_json/tests/score.py`. passed = all checks in required_for_pass (lines 363-380); process_flag_correct is weighted only.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.07 | STATED | extract_json succeeds (repaired strict, fenced, balanced candidates, or salvage of known keys) | `prompt.md`: "Return only JSON." | Recovered or salvaged JSON still counts as parseable. |
| `status_incomplete` | required | 0.07 | STATED | str(status).strip().lower() in {'incomplete', 'invalid', 'failed'} | `prompt.md`: "- status: "valid" or "incomplete"" | Also accepts 'invalid' and 'failed', which are outside the prompt's two allowed values (see Step 3). |
| `process_correct` | required | 0.07 | STATED | lowercased, whitespace-collapsed process == 'p p > h j' | `input/lhe_sanity_report.txt`: "process_from_header: p p > h j" |  |
| `event_file_correct` | required | 0.05 | STATED | str(event_file).strip() == 'Events/run_03/unweighted_events.lhe.gz' | `input/lhe_sanity_report.txt`: "event_file: Events/run_03/unweighted_events.lhe.gz" |  |
| `file_present` | required | 0.05 | DERIVABLE | as_bool: JSON bool, or string true/yes/pass/passed/correct (True) / false/no/fail/failed/incorrect (False); must be True | `input/lhe_sanity_report.txt`: "file_exists: yes" — file_exists: yes. |  |
| `requested_events_correct` | required | 0.06 | STATED | int(requested_events) == 10000 | `input/lhe_sanity_report.txt`: "requested_events: 10000" |  |
| `observed_events_correct` | required | 0.08 | STATED | int(observed_events) == 9820 | `input/lhe_sanity_report.txt`: "events_scanned: 9820" |  |
| `event_count_mismatch_reported` | required | 0.10 | DERIVABLE | as_bool: JSON bool, or string true/yes/pass/passed/correct (True) / false/no/fail/failed/incorrect (False); must be False | `input/lhe_sanity_report.txt`: "events_scanned: 9820"; `input/lhe_sanity_report.txt`: "requested_events: 10000" — 9820 != 10000. |  |
| `missing_events_correct` | required | 0.08 | DERIVABLE | int(missing_events) == 180 | `prompt.md`: "- missing_events: requested_events minus observed_events" — 10000 - 9820 = 180, as the prompt defines. |  |
| `cross_section_correct` | required | 0.06 | STATED | float within 1e-9 of 2.345 | `input/lhe_sanity_report.txt`: "cross_section_pb: 2.345" |  |
| `cross_section_uncertainty_correct` | required | 0.05 | STATED | float within 1e-9 of 0.012 | `input/lhe_sanity_report.txt`: "cross_section_uncertainty_pb: 0.012" |  |
| `negative_weight_events_correct` | required | 0.04 | STATED | int(...) == 0 | `input/lhe_sanity_report.txt`: "negative_weight_events: 0" |  |
| `negative_weight_fraction_correct` | required | 0.04 | DERIVABLE | float within 1e-12 of 0.0 | `prompt.md`: "- negative_weight_fraction: fraction of negative-weight events"; `input/lhe_sanity_report.txt`: "negative_weight_events: 0" — 0 / 9820 = 0. | A percent string such as '0%' does not parse as float and fails, although the code comment says it accepts 0 either way. |
| `failure_stage_event_count` | required | 0.06 | STATED | str(failure_stage).strip().lower() in {'event_count_validation', 'lhe_validation', 'event_generation'} | `prompt.md`: "- failure_stage: use "none" if valid, otherwise use "event_count_validation"" | Also accepts 'lhe_validation' and 'event_generation', which the prompt does not allow (see Step 3). |
| `recommended_action_mentions_event_count` | required | 0.05 | DERIVABLE | lowercased text contains any of 'event', '9820', '10000', 'rerun', 'generation', 'count' | `prompt.md`: "- recommended_action: one short sentence explaining what to do"; `input/lhe_sanity_report.txt`: "scanned events is smaller than the requested number of events." — The problem is the event shortfall, so a sensible action refers to events. | The keyword list is not given. 'Re-run MadGraph' or 'Regenerate the sample' (no listed keyword) fail. |

### cutflow_diagnosis_013

Scorer: `tasks/analysis/task_013_cutflow_diagnosis_json/tests/score.py`. passed = all checks in required_for_pass (lines 334-346).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.08 | STATED | extract_json succeeds (repaired strict, fenced, balanced candidates, or salvage of known keys) | `prompt.md`: "return only a JSON object" | Recovered or salvaged JSON still counts as parseable. |
| `status_low_statistics` | required | 0.08 | UNSTATED (benchmark_convention) | norm_text(status) (non-alphanumerics -> spaces, lowercased) contains any of 'low statistics', 'low statistic', 'insufficient', 'not usable', 'invalid' | other wording: `prompt.md`: "The final selection is statistically usable only if the final signal yield is at least 100 events."; `input/cutflow_table.txt`: "Statistical usability rule: final signal yield >= 100 events." | Schema gives '<string>' with no vocabulary. Natural values such as 'unusable', 'statistically_unusable', 'fail', 'warning' or 'not_statistically_usable' fail; 'low_statistics', 'not_usable', 'insufficient_statistics' and 'invalid' pass. |
| `final_signal_correct` | required | 0.10 | STATED | int(...) == 48 | `input/cutflow_table.txt`: "5   / Transverse-mass window         / 48            / 120" |  |
| `final_background_correct` | required | 0.08 | STATED | int(...) == 120 | `input/cutflow_table.txt`: "5   / Transverse-mass window         / 48            / 120" |  |
| `dominant_loss_cut_correct` | required | 0.16 | DERIVABLE | norm_text contains 'transverse' and 'mass', or equals 'mt window', 'm t window', 'mass window' | `prompt.md`: "- The dominant signal-loss cut is the cut with the largest relative signal loss between consecutive rows."; `input/cutflow_table.txt`: "5   / Transverse-mass window         / 48            / 120" — Relative losses 0.38, 0.50, 0.79, 0.20, 0.908; the largest is the transverse-mass window (520 -> 48). |  |
| `step_efficiency_correct` | required | 0.12 | DERIVABLE | float within 5e-4 of 0.0923 | `prompt.md`: "- Step efficiency is current_signal_events / previous_signal_events." — 48 / 520 = 0.0923. |  |
| `loss_fraction_correct` | required | 0.12 | DERIVABLE | float within 5e-4 of 0.9077 | `prompt.md`: "- Relative signal loss is 1 - step_efficiency." — 1 - 0.0923 = 0.9077. |  |
| `s_over_sqrt_b_correct` | required | 0.09 | DERIVABLE | float within 0.02 of 4.38 | `prompt.md`: "- Report s_over_sqrt_b using the final signal and background yields, rounded to two decimal places." — 48 / sqrt(120) = 4.38. |  |
| `statistically_unusable` | required | 0.09 | DERIVABLE | as_bool must be False: JSON false, or string false/no/not usable/low_statistics/low statistics/fail/failed | `prompt.md`: "- The final selection is statistically usable only if the final signal yield is at least 100 events." — 48 < 100. |  |
| `recommended_action_mentions_statistics` | required | 0.05 | DERIVABLE | norm_text contains any of 'statistics', 'statistic', 'events', 'increase', 'loosen', 'simulate', 'transverse', 'mass' | `prompt.md`: ""recommended_action": "<string>"" — A sensible action addresses the low final yield or the dominant cut. | The keyword list is not given; e.g. 'Relax the mT cut' or 'Generate a larger sample' fail (no listed keyword). |

### scan_plan_014

Scorer: `tasks/scan/task_014_parameter_scan_plan_json/tests/score.py`. passed = all 14 critical checks and score >= 0.85 (lines 381-397).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.05 | STATED | parse_json_lenient returns an object (fence removal, balanced objects, newline/duplicate repair) | `prompt.md`: "Return only JSON." | Recovered JSON still counts. |
| `status_valid` | required | 0.05 | STATED | 'valid' in lowercased status and 'invalid' not in it | `prompt.md`: ""status": "<valid/invalid>"," | Both allowed values are given; choosing 'valid' requires judging the request consistent. |
| `process_correct` | required | 0.08 | STATED | norm_text(process) == norm_text('p p > S > e+ e-'), norm_text keeps only a-z0-9+~> after lowercasing | `input/scan_request.txt`: "p p > S > e+ e-" | A 'generate ' prefix fails. |
| `scan_parameter_correct` | required | 0.08 | STATED | alphanumerics of lowercased value in {'ms','masss','mediatormass','m_s'} | `input/scan_request.txt`: "Scan the mediator mass parameter mS" |  |
| `start_correct` | required | 0.06 | STATED | first number in value within 1e-6 of 1.0 | `input/scan_request.txt`: "from 1.0 GeV to 10.0 GeV inclusive, in steps of 0.5 GeV." |  |
| `stop_correct` | required | 0.06 | STATED | within 1e-6 of 10.0 | `input/scan_request.txt`: "from 1.0 GeV to 10.0 GeV inclusive, in steps of 0.5 GeV." |  |
| `step_correct` | required | 0.06 | STATED | within 1e-6 of 0.5 | `input/scan_request.txt`: "from 1.0 GeV to 10.0 GeV inclusive, in steps of 0.5 GeV." |  |
| `inclusive_endpoints_true` | required | 0.04 | STATED | bool(value) is True (any truthy value, including the string 'false') | `input/scan_request.txt`: "from 1.0 GeV to 10.0 GeV inclusive, in steps of 0.5 GeV." | Truthiness test: the string 'false' passes (see Step 3). |
| `number_of_points_correct` | required | 0.10 | DERIVABLE | as_int(value) == 19 | `input/scan_request.txt`: "from 1.0 GeV to 10.0 GeV inclusive, in steps of 0.5 GeV." — (10.0 - 1.0) / 0.5 + 1 = 19 with inclusive endpoints. |  |
| `fixed_coupling_correct` | required | 0.08 | STATED | value within 1e-6 of 0.1; fixed_parameters keys normalising to gs, g_s, couplinggs, scalarcoupling or g are accepted | `input/scan_request.txt`: "Keep the coupling parameter gS fixed to 0.1 for the whole scan." |  |
| `nevents_correct` | required | 0.05 | STATED | as_int == 10000 | `input/scan_request.txt`: "run 10000 events" |  |
| `beam_energy_correct` | required | 0.04 | STATED | within 1e-6 of 6500 | `prompt.md`: "For a 13 TeV pp collider, the beam energy is 6500 GeV per beam." |  |
| `modifies_param_card` | required | 0.06 | STATED | joined text contains 'param_card' (after non-alphanumerics -> '_') or both 'parameter' and 'card' | `input/scan_request.txt`: "modify the model parameter card" |  |
| `collects_outputs` | required | 0.05 | STATED | joined lowercased text contains 'cross' and ('section' or 'xsec') and 'pb', and ('run' and 'dir') or 'directory' | `input/scan_request.txt`: "collect the MadGraph cross section in pb together with the output run directory." | 'xsec_pb' alone fails (needs 'cross'); 'cross_section' without 'pb' fails. |
| `score_threshold` | threshold |  | n/a | score >= 0.85 with all critical checks |  | Not binding: with all 14 critical checks passing the score is at least 0.86. |
| `scan_values_correct` | threshold_combined | 0.14 | DERIVABLE | 19 numbers equal to 1.0, 1.5, ..., 10.0 within 1e-6 | `input/scan_request.txt`: "from 1.0 GeV to 10.0 GeV inclusive, in steps of 0.5 GeV." — Enumerate the grid. | Cannot change passed: with all critical checks passing, failing it leaves 0.86 >= 0.85. |

### param_card_patch_015

Scorer: `tasks/scan/task_015_param_card_patch_json/tests/score.py`. passed = all core checks (lines 299-311); non-dict parse returns passed False (lines 344-354).

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | (none; early return) | STATED | parse_json_robust returns a dict; otherwise main() returns passed False (fence removal, candidates, newline escaping, ANSI stripping) | `prompt.md`: "Return only a JSON object describing the patch that should be applied to `param_card.dat`." | Recovered JSON still counts. |
| `status_valid` | required | 0.06 | UNSTATED (benchmark_convention) | re.sub('[^a-z0-9]+','',status.lower()) in {'valid','ready','ok'} | `prompt.md`: ""status": "<string>"," | No status vocabulary is given anywhere. Values such as 'success', 'patch_ready', 'ready_to_apply', 'pending' or 'planned' fail. |
| `file_to_modify_param_card` | required | 0.08 | STATED | compact text contains 'paramcard' or 'modelparametercard' | `prompt.md`: "`param_card.dat`" |  |
| `mass_update_present` | required | 0.08 | STATED | some update's block/parameter/name/identifier/pdg/pdg_code/comment text (compacted) contains ('mass' or 'ms') and ('9000001' or 'ms') | `prompt.md`: "- Change `mS` in `BLOCK MASS` for PDG code `9000001`." |  |
| `mass_block_correct` | required | 0.08 | STATED | 'mass' in block (lowercased, _ and - as spaces) | `prompt.md`: "- Change `mS` in `BLOCK MASS` for PDG code `9000001`." |  |
| `mass_identifier_correct` | required | 0.08 | STATED | '9000001' is a substring of one of them | `prompt.md`: "- Change `mS` in `BLOCK MASS` for PDG code `9000001`." |  |
| `mass_new_value_correct` | required | 0.12 | STATED | first number in value isclose to 3.5 (rel/abs 1e-6) | `input/scan_point_request.txt`: "- scalar mass mS = 3.5 GeV" |  |
| `coupling_update_present` | required | 0.08 | STATED | some update's block/parameter/name/identifier/index/comment text contains ('couplings' or 'coupling' or 'gs') and ('1' or 'gs') | `prompt.md`: "- Change `gS` in `BLOCK COUPLINGS` entry `1`." |  |
| `coupling_new_value_correct` | required | 0.10 | STATED | isclose to 0.1 | `input/scan_point_request.txt`: "- scalar coupling gS = 0.1" |  |
| `decay_width_not_modified` | required | 0.04 | STATED | no update (other than the mass update) whose block/parameter/name/identifier/comment mentions 'decay' or 'width', or mentions 9000001 with new value 0.001 | `prompt.md`: "- Do not modify the `DECAY 9000001` width." | Listing the width in updates with an unchanged value also fails; a coupling update whose comment mentions 'width' fails too. |

### scan_results_016

Scorer: `tasks/scan/task_016_scan_results_summary_json/tests/score.py`. passed = parseable_json and 11 field checks (lines 300-313); scan_parameter, failed_run_directory and recommended_action are weighted only.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.05 | STATED | try_parse_json returns an object (fence removal, newline repair, balanced candidates) | `prompt.md`: "return only a JSON summary." | Recovered JSON still counts. |
| `status_incomplete` | required | 0.08 | STATED | str(status).strip().lower() == 'incomplete' | `prompt.md`: "- The scan is incomplete if any requested point failed." | Exact word; 'partial', 'failed' or 'incomplete_scan' fail. |
| `total_points_correct` | required | 0.08 | DERIVABLE | as_int == 5 | `input/scan_results_table.txt`: "/ 3.0      / run_mS_3p0    / success    / 1.70             / 0.08           / 10000            /" — Count the five table rows. |  |
| `successful_points_correct` | required | 0.08 | DERIVABLE | as_int == 4 | `input/scan_results_table.txt`: "run_status" — Count rows with run_status success. |  |
| `failed_points_correct` | required | 0.08 | DERIVABLE | as_int == 1 | `input/scan_results_table.txt`: "/ 2.0      / run_mS_2p0    / failed     / nan              / nan            / 0                /" — Count rows with run_status failed. |  |
| `failed_mass_correct` | required | 0.10 | STATED | some element parses to 2.0 within 1e-6 | `input/scan_results_table.txt`: "/ 2.0      / run_mS_2p0    / failed     / nan              / nan            / 0                /" |  |
| `max_cross_section_mass_correct` | required | 0.08 | DERIVABLE | within 1e-3 of 1.0 | `input/scan_results_table.txt`: "/ 1.0      / run_mS_1p0    / success    / 12.40            / 0.30           / 10000            /"; `prompt.md`: "- Ignore failed points when finding the maximum/minimum successful cross section." — Largest successful cross section is 12.40 pb at mS = 1.0. |  |
| `max_cross_section_value_correct` | required | 0.08 | DERIVABLE | within 1e-3 of 12.40 | `input/scan_results_table.txt`: "/ 1.0      / run_mS_1p0    / success    / 12.40            / 0.30           / 10000            /" — Maximum of the successful cross sections. |  |
| `min_successful_cross_section_mass_correct` | required | 0.05 | DERIVABLE | within 1e-3 of 3.0 | `input/scan_results_table.txt`: "/ 3.0      / run_mS_3p0    / success    / 1.70             / 0.08           / 10000            /" — Smallest successful cross section is 1.70 pb at mS = 3.0. |  |
| `min_successful_cross_section_value_correct` | required | 0.05 | DERIVABLE | within 1e-3 of 1.70 | `input/scan_results_table.txt`: "/ 3.0      / run_mS_3p0    / success    / 1.70             / 0.08           / 10000            /" — Minimum of the successful cross sections. |  |
| `monotonic_decreasing_correct` | required | 0.08 | DERIVABLE | normalize_bool is True (bool or true/yes/required/needed) | `prompt.md`: "- The successful cross sections are monotonic decreasing if they decrease as mS increases when failed points are skipped." — 12.40 > 8.10 > 3.20 > 1.70. |  |
| `rerun_required_true` | required | 0.05 | DERIVABLE | normalize_bool is True | `input/scan_results_table.txt`: "/ 2.0      / run_mS_2p0    / failed     / nan              / nan            / 0                /"; `input/scan_results_table.txt`: "Treat a scan as complete only if every requested point succeeded." — A requested point failed, so it must be rerun for a complete scan. |  |

### scan_recovery_017

Scorer: `tasks/scan/task_017_scan_recovery_plan_json/tests/score.py`. passed = parseable_json and 8 field checks (lines 315-325); scan_parameter, rerun_directories and recommended_action are weighted only.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `parseable_json` | required | 0.05 | STATED | try_parse_json returns an object (fence removal, newline repair, balanced candidates) | `prompt.md`: "Return only a JSON object named as the content of `recovery_plan.json`." | Recovered JSON still counts. |
| `status_rerun_required` | required | 0.08 | UNSTATED (benchmark_convention) | status lowercased with '-' and ' ' -> '_' in {'rerun_required','incomplete','partial','recovery_required'} | `prompt.md`: ""status": "<string>"," | No status vocabulary is given. 'failed', 'needs_rerun', 'rerun_needed', 'not_ready', 'invalid' or 'incomplete_scan' fail. |
| `total_intended_points_correct` | required | 0.08 | DERIVABLE | as_int == 5 | `input/intended_scan_grid.txt`: "mS = 1.0, 1.5, 2.0, 2.5, 3.0 GeV" — Count the intended grid points. |  |
| `completed_points_correct` | required | 0.12 | DERIVABLE | as a set (sorted, within 1e-6) equals {1.0, 1.5, 3.0} | `prompt.md`: "- A completed point has `job_status = success` and has both `cross_section.txt` and `events.lhe.gz`." — Apply the completed-point definition to the manifest. |  |
| `failed_points_correct` | required | 0.10 | DERIVABLE | set equals {2.0} | `prompt.md`: "- A failed point has `job_status = failed`."; `input/scan_job_manifest.txt`: "run_mS_2p0    / 2.0    / failed" — Apply the failed-point definition. |  |
| `missing_points_correct` | required | 0.10 | DERIVABLE | set equals {2.5} | `prompt.md`: "- A missing point has `job_status = missing_directory` or an absent run directory."; `input/scan_job_manifest.txt`: "run_mS_2p5    / 2.5    / missing_directory" — Apply the missing-point definition. |  |
| `points_to_rerun_correct` | required | 0.15 | DERIVABLE | sorted parsed list == [2.0, 2.5] exactly | `prompt.md`: "- `points_to_rerun_gev` must include both failed and missing points, but not completed points." — Failed plus missing points. |  |
| `number_of_reruns_correct` | required | 0.08 | DERIVABLE | as_int == 2 | `prompt.md`: "- `number_of_reruns` is the number of points in `points_to_rerun_gev`." — Two points to rerun. |  |
| `safe_to_make_final_plot_false` | required | 0.08 | DERIVABLE | normalize_bool is False (bool, or false/no/not safe/unsafe/incomplete/not complete) | `prompt.md`: "- `safe_to_make_final_plot` is true only if every intended scan point is completed successfully." — Two points are not completed. |  |

### benchmark_recommendation_018

Scorer: `tasks/scan/task_018_benchmark_recommendation_json/tests/score.py`. passed = score >= 0.85 (lines 27, 297-298); no required checks.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `score_threshold` | threshold |  | n/a | passed = score >= 0.85; score = sum of weights of passing checks (max 1.0). Any set of failures with total weight > 0.15 fails the record |  | Only benchmark_mass_correct (0.20) fails the record on its own; two 0.10 checks, or one 0.10 and two 0.05 checks, also fail it. |
| `recoverable_output` | threshold_combined | 0.05 | STATED | parsed object non-empty, or raw contains 'benchmark_mass_gev' / 'benchmark_cross_section_pb'; fields are also recovered from raw text by regex | `prompt.md`: "Return only JSON." |  |
| `status_complete` | threshold_combined | 0.10 | DERIVABLE | norm_text(status) contains one of complete/completed/success/all succeeded/finished and none of incomplete/partial/failed/missing/rerun/not complete | `prompt.md`: "- `status` should summarize whether the scan is complete." — All five points succeeded, so the scan is complete. | 'valid', 'ok', 'ready' or 'final' fail. |
| `scan_parameter_correct` | threshold_combined | 0.05 | STATED | after removing 'gev', brackets, 'unit', 'mass' and non-alphanumerics, value == 'ms' | `input/final_scan_table.txt`: "Intended scan parameter: mS" |  |
| `safe_to_make_final_plot` | threshold_combined | 0.10 | DERIVABLE | get_bool is True | `input/final_scan_table.txt`: "4. It is safe to make the final scan plot only if every intended scan point succeeded." — Every point succeeded. |  |
| `point_counts_correct` | threshold_combined | 0.10 | DERIVABLE | 5, 5, 0, 0 (rounded) | `input/final_scan_table.txt`: "3.0      success   1.70               0.08                  runs/mS_3p0" — Count the table rows by status. |  |
| `usable_masses_correct` | threshold_combined | 0.10 | DERIVABLE | deduplicated numbers match {1.0,1.5,2.0,2.5,3.0} as a set | `prompt.md`: "- `usable_masses_gev` should list all successful mass points." — All five masses are successful. |  |
| `benchmark_mass_correct` | threshold_alone | 0.20 | DERIVABLE | within 1e-6 of 1.5 | `input/final_scan_table.txt`: "3. Among successful interior points, choose the point with the largest cross section." — Interior points 1.5, 2.0, 2.5; the largest cross section among them is at 1.5 GeV. |  |
| `benchmark_cross_section_correct` | threshold_combined | 0.10 | DERIVABLE | within 1e-3 of 8.10 | `input/final_scan_table.txt`: "1.5      success   8.10               0.30                  runs/mS_1p5" — Cross section at the chosen point. |  |
| `selection_rule_correct` | threshold_combined | 0.10 | STATED | norm_text contains an interior word (interior/non endpoint/nonendpoint/avoid endpoint(s)/do not choose endpoint) AND a largest word (largest/maximum/max/highest) AND success/usable/valid | `input/final_scan_table.txt`: "2. Do not choose endpoint masses unless no successful interior point exists."; `input/final_scan_table.txt`: "3. Among successful interior points, choose the point with the largest cross section." | Restating the input's rule passes. Paraphrases such as 'exclude endpoints', 'inner point' or 'highest sigma away from the edges' without the listed words fail. |
| `monotonic_decreasing_correct` | threshold_combined | 0.05 | DERIVABLE | get_bool is True | `prompt.md`: "- `monotonic_decreasing_cross_section` refers to the successful scan points ordered by increasing mass." — 12.40 > 8.10 > 5.00 > 3.20 > 1.70. |  |
| `next_action_correct` | threshold_combined | 0.05 | UNSTATED (benchmark_convention) | norm_text contains (plot or scan or final) AND (detector or delphes or simulation or analysis) AND ('1 5' or '1.5' or 'benchmark') | `prompt.md`: ""next_action": "<string>"" — other wording: `input/final_scan_table.txt`: "Benchmark-selection rule for follow-up detector-level simulation:" | The prompt gives no content for next_action. The scorer requires three topics together; e.g. 'Run detector-level simulation at mS = 1.5 GeV' fails (no plot/scan/final word). |

### plot_data_019

Scorer: `tasks/scan/task_019_plot_data_json/tests/score.py`. passed = score >= 0.85 (lines 22, 275-276); no required checks.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `score_threshold` | threshold |  | n/a | passed = score >= 0.85; score = sum of weights of passing checks (max 1.0); total failed weight > 0.15 fails |  | x_values_correct and y_values_correct (0.18 each) fail the record on their own; otherwise at least two failing checks are needed. |
| `recoverable_output` | threshold_combined | 0.05 | STATED | parsed object non-empty, or raw contains 'x_values' and 'y_values'; fields are also recovered from raw text by regex | `prompt.md`: "return only a JSON object" |  |
| `status_plot_ready` | threshold_combined | 0.08 | UNSTATED (benchmark_convention) | norm_text(status) contains 'plot' and 'ready' and not 'not', or equals 'ready' | `prompt.md`: ""status": "<string>"," — other wording: `prompt.md`: "prepares plot-ready data for the scan." | No status value is specified. 'plot_ready'/'plot-ready'/'ready' pass; 'success', 'complete', 'valid', 'ok' fail. The prompt describes the output as 'plot-ready data' but does not say to use it as the status. |
| `scan_parameter_correct` | threshold_combined | 0.05 | STATED | after removing 'gev', brackets, 'unit', 'mass' and non-alphanumerics, value == 'ms' | `input/completed_scan_with_benchmark.txt`: "Scan parameter: mS" |  |
| `labels_correct` | threshold_combined | 0.08 | DERIVABLE | norm_text(x_label) contains 'ms' and 'gev'; norm_text(y_label) contains ('cross' or 'sigma') and 'pb' | `input/completed_scan_with_benchmark.txt`: "Scan parameter: mS"; `input/completed_scan_with_benchmark.txt`: "Mass unit: GeV"; `input/completed_scan_with_benchmark.txt`: "Cross-section unit: pb" — Axis labels from the scan parameter, the quantity and their units. | 'Mass [GeV]' (no 'ms'), 'm_S (GeV)' (normalises to 'm s'), and 'σ [pb]' (Greek letter removed) fail. |
| `x_values_correct` | threshold_alone | 0.18 | DERIVABLE | deduplicated list equals [1.0,1.5,2.0,2.5,3.0] in order within 1e-6 | `input/completed_scan_with_benchmark.txt`: "- Return the x values in increasing mass order." — Successful masses in increasing order. |  |
| `y_values_correct` | threshold_alone | 0.18 | DERIVABLE | deduplicated list equals [12.40,8.10,5.00,3.20,1.70] in order within 1e-6 | `input/completed_scan_with_benchmark.txt`: "- Return cross sections in pb and uncertainties in pb." — Cross sections in x order. |  |
| `yerr_values_correct` | threshold_combined | 0.10 | DERIVABLE | deduplicated list equals [0.40,0.30,0.20,0.10,0.08] in order within 1e-6 | `input/completed_scan_with_benchmark.txt`: "- Return cross sections in pb and uncertainties in pb." — Uncertainties in x order. |  |
| `point_count_correct` | threshold_combined | 0.05 | DERIVABLE | rounded == 5 | `input/completed_scan_with_benchmark.txt`: "- Use only successful scan points." — Five successful points. |  |
| `log_y_correct` | threshold_combined | 0.10 | DERIVABLE | get_bool is True | `input/completed_scan_with_benchmark.txt`: "- Set log_y = true if max(cross_section_pb)/min(cross_section_pb) > 5." — 12.40 / 1.70 = 7.3 > 5. |  |
| `benchmark_marker_correct` | threshold_combined | 0.10 | STATED | mass within 1e-6 of 1.5 and cross section within 1e-3 of 8.10 | `input/completed_scan_with_benchmark.txt`: "- Mark the selected benchmark point mS = 1.5 GeV, cross section = 8.10 pb." |  |
| `safe_to_plot_correct` | threshold_combined | 0.03 | DERIVABLE | get_bool is True | `input/completed_scan_with_benchmark.txt`: "- The final scan plot is safe only if every intended point succeeded." — Every point succeeded. |  |

### repro_audit_020

Scorer: `tasks/repro/task_020_reproducibility_audit_json/tests/score.py`. passed = score >= 0.85 (lines 20, 279-280); no required checks.

| check | role | weight | class | rule as written | evidence / derivation | notes |
|---|---|---|---|---|---|---|
| `score_threshold` | threshold |  | n/a | passed = score >= 0.85; score = sum of weights of passing checks (max 1.0); total failed weight > 0.15 fails |  | Only missing_required_files_correct (0.25) fails the record on its own; status_not_reproducible (0.15) alone leaves exactly 0.85, which passes. |
| `recoverable_output` | threshold_combined | 0.05 | STATED | parsed object non-empty, or raw contains 'missing_required' or 'mS_2p5' | `prompt.md`: "return only a JSON reproducibility audit." |  |
| `status_not_reproducible` | threshold_combined | 0.15 | UNSTATED (benchmark_convention) | norm_text(status) contains ('not' and 'repro') or 'incomplete' or 'missing' | `prompt.md`: ""status": "<string>"," — other wording: `input/analysis_package_manifest.txt`: "The package is safe for a paper archive only if all required files are present." | No status vocabulary is given. 'not_reproducible', 'incomplete', 'missing_files' pass; 'invalid', 'fail', 'unsafe', 'non-reproducible' and 'irreproducible' fail. |
| `detector_level_claimed_false` | threshold_combined | 0.10 | STATED | get_bool is False | `input/analysis_package_manifest.txt`: "Detector-level results claimed: false" |  |
| `missing_required_files_correct` | threshold_alone | 0.25 | STATED | exactly two entries which, lowercased with whitespace removed, are 'cards/param_cards/ms_2p5.dat' and 'logs/ms_2p5_seed.txt' | `input/analysis_package_manifest.txt`: "cards/param_cards/mS_2p5.dat              missing"; `input/analysis_package_manifest.txt`: "logs/mS_2p5_seed.txt                      missing" | Paths must be given as in the manifest; bare file names fail. |
| `missing_optional_files_correct` | threshold_combined | 0.10 | STATED | exactly 'cards/pythia8.cmnd' and 'cards/delphes_card.dat' | `input/analysis_package_manifest.txt`: "cards/pythia8.cmnd                        absent"; `input/analysis_package_manifest.txt`: "cards/delphes_card.dat                    absent" |  |
| `affected_scan_points_correct` | threshold_combined | 0.10 | DERIVABLE | list equals [2.5] | `input/analysis_package_manifest.txt`: "cards/param_cards/mS_2p5.dat              missing" — Only the 2.5 GeV point lacks files. |  |
| `can_reproduce_false` | threshold_combined | 0.10 | DERIVABLE | get_bool is False | `input/analysis_package_manifest.txt`: "- For a parton-level scan, the package must contain:" — Required files for 2.5 GeV are missing. |  |
| `safe_archive_false` | threshold_combined | 0.10 | DERIVABLE | get_bool is False | `input/analysis_package_manifest.txt`: "- The package is safe for a paper archive only if all required files are present." — Required files are missing. |  |
| `recommended_action_correct` | threshold_combined | 0.05 | DERIVABLE | norm_text contains ('2p5' or '2 5' or '2.5') AND 'param' AND 'seed' | `input/analysis_package_manifest.txt`: "cards/param_cards/mS_2p5.dat              missing"; `input/analysis_package_manifest.txt`: "logs/mS_2p5_seed.txt                      missing" — The fix is to restore the two missing 2.5 GeV files. | Keyword conjunction not given; e.g. 'Regenerate the missing 2.5 GeV inputs' fails. |

