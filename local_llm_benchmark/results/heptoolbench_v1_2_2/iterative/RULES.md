# RULES.md: iterative native baseline (R1 M2), frozen before any model call

These rules fix the protocol of Part A. Nothing here may change after the freeze. Any forced deviation goes to DECISIONS.md with its time and reason.

## Models, tasks and prompts
- **Models:** the 10 stability-study deployments: gemma3:4b, gemma4:26b, granite4:32b-a9b-h, llama3.3:70b, phi4:14b, qwen2.5-coder:14b, qwen2.5-coder:7b, qwen3-coder-next:Q4_K_M, qwen3.5:27b, qwen3:8b.
  - Before a model's first call, its Ollama digest must equal the canonical July digest (`canonical_digest` in ablation/request_settings.json). A model whose digest differs, or that is missing, is marked `digest_mismatch` and skipped in Parts A and B. A different version is never pulled.
- **Tasks:** mg_basic_001, mg_basic_002, mg_basic_003, mg_runcard_004, mg_workflow_005.
- **Native prompt:** `runners/run_ollama_task.build_prompt(task_id)` from the v1.2.2 working copy, unchanged. These are the same bytes the canonical runs sent.
- **First turn:** `prompt_template.txt` = `{native_prompt}\n{docs_block}`.
  - The native prompt ends with a newline, so one blank line separates the prompt from `docs_block.txt`.
  - The five rendered first turns are in `prompts/<task>_first_turn.txt`.
- **docs_block.txt:** one header line (`Excerpts from the MadGraph5_aMC@NLO documentation:`) followed by three parts, separated by one blank line:
  1. MG 3.5.12's own `help` output for import, define, generate, output, launch and set;
  2. the default `Cards/run_card.dat` of the A1 DY directory;
  3. the launch switch menu block from the A1 smoke-test log of the mg_workflow_005 reference, where Pythia8 and Delphes are available.

  The only edit is the removal of ANSI colour escape sequences (`\x1b[...m`). No text is written by hand.

## Extraction
- The frozen `symmetric/extract_native.py` is used unchanged: `extract_native(raw_response)`, which removes think blocks, takes the first fenced block and trims.
- MadGraph runs the extracted text.
- The official view scores the raw response, saved as the canonical runner saves it (`response.strip()` plus a newline, run_ollama_task.run_single_attempt). The tolerant view scores the extracted text.

## Execution (harness.py)
- **Run directory and timeout:** a fresh temporary directory on <DATA_VOLUME>/htb_iterative_mg, and a wall-clock timeout of 45 min. On timeout the whole process group is killed.
- **Tasks 001, 002, 003, 005:** the extracted text is written to a file and run as `mg5_aMC <file>`, with stdin = /dev/null. No line is added, removed or reordered.
- **Task 004:**
  - A fixed DY process directory is generated once (`import model sm`, `define p = g u c d s u~ c~ d~ s~`, `generate p p > e+ e-`, `output DY_rc`).
  - Per attempt it is copied and its default run card is taken.
  - For each line of the extracted text of the form `value = name`, the card line whose parameter name equals `name` (case-insensitive) is replaced by the model's line, unchanged. If the card has no such line, the model's line is appended unchanged. Other lines are not applied, and are recorded as ignored.
  - The harness then runs `launch DY_rc -f`.
  - Shower, detector and MadSpin are off: their cards are removed from the copy, so the launch switches default to OFF.
- **MG environment:**
  - XDG_STATE_HOME points to a folder whose mg5_configuration.txt sets only `automatic_html_opening = False`, so MG does not start a browser (DECISIONS D2).
  - DISPLAY and WAYLAND_DISPLAY are unset.
  - The MG install's own configuration, including multicore, is unchanged.
- **Log handling:** the combined stdout+stderr is kept as the MG log. The list of produced files with their sizes, and whether an events file exists, are recorded. The MG output directory is then deleted.

## Success rule
An execution succeeds when all three hold:
1. **Exit code 0.**
2. **No error line.** No line of the ANSI-stripped combined log matches any of these case-sensitive regular expressions, each searched anywhere in the line:
   - `Error`
   - `InvalidCmd`
   - `Command ".*" interrupted`
   - `No amplitudes generated`
   - `failed`
3. **Events when launched.** If the executed input contains `launch` (a line whose first word is `launch`), an events file `Events/*/unweighted_events.lhe[.gz]` exists.
   - For task 004 the harness always launches, so the events file is always required.

A timeout is an unsuccessful execution with category `timeout`.

**Degenerate successes.** The rule is applied as written, so an execution with nothing to fail also succeeds: an empty artifact, or one with no MadGraph command for 001/002/003/005 (exit 0, no error line, no `launch`), and a 004 answer of which no line is applied (the default card is launched and produces events). Such a unit stops as an MG success. A5 reports these cases separately from silent failures, identified by `artifact_chars`, `length_stop` and, for 004, the number of applied run-card lines.

**Output outside the run directory.** If an `output` line names a path outside the run directory (absolute, `~` or `../`), MG writes there. The harness also looks for the events file there, logs the files with sizes, and deletes the directory if this run created it.

## Error categories (mg_error_category)
These are short labels taken from the log, checked in this order:
1. `timeout`;
2. `no_amplitudes`;
3. `invalid_model`;
4. `invalid_process`;
5. `bad_parameter`;
6. `invalid_command`;
7. `compilation_error` (MG's Fortran build of the launched process failed);
8. `other_error` (an error line matched but none of the above);
9. `nonzero_exit`;
10. `no_events` (launched, but no events file);
11. `none` (success).

The category is a descriptive label only; it does not enter the success rule, the feedback or the scores.

## Attempts and feedback
- **Attempts:** at most 3, the first answer plus two corrections. Stop at the first successful execution.
- **Feedback text:** after an unsuccessful execution (attempts 1 and 2), the next user turn is `feedback_template.txt` with its placeholder line replaced by the last 60 lines of the combined stdout and stderr. The ANSI colour codes are removed and the text is cut to at most 4000 characters, keeping the end.
- **Timeout feedback:** for a timeout, the placeholder is `MadGraph did not finish within 45 minutes.` followed by the last 60 lines, at most 4000 characters in total.

## Conversation
- **Format:** a multi-turn chat that keeps the full history, sent with Ollama `/api/chat`: user (first turn), assistant (response 1), user (feedback 1), assistant (response 2), user (feedback 2).
- **Assistant turns:** the history carries the raw response content exactly as returned. Ollama's separate `thinking` field is stored locally but not sent back.

## Generation settings
- **As in the canonical main runs** (`runners/ollama_generation_settings.py` with no HEPTOOLBENCH_OLLAMA_* variable set):
  - no temperature, seed or num_predict is sent (model defaults);
  - stream = false;
  - think is not sent, except `think: false` for qwen3.5:27b, as in its canonical run;
  - timeout 6000 s per call, the canonical `timeout_seconds`.
- **Exception:** `num_ctx = 16384` for every model.
- **Host:** host B (Ollama 0.32.13). The canonical runs used host A, and the host is recorded per call.

## Retries (not attempts)
- **What is retried:** an Ollama transport error (HTTP or connection error, timeout, malformed or incomplete reply, forbidden control characters) or an empty reply with done_reason other than `length`.
- **Schedule:** the same call is retried up to 5 times, waiting 1, 2, 4, 8 and 16 min. Retries are not attempts.
- **If all fail:** the unit is marked `not_run_infrastructure` and the run moves on. At the end there is one more pass over those units.
- **Host down:** before each call the host is pinged. While it is unreachable the run waits, checking every minute for the first hour and then every 15 min. It stops the script, leaving the remaining units untouched for a relaunch, only when the outage has lasted over 1 h and 08:00 IST (the morning after the first launch) has passed.
- **Length stops:** a reply that stops at num_ctx (done_reason `length`) is kept as the model's answer and recorded.

## Scoring (A4)
- **Scorers:** the v1.2.2 native scorers via `runners/evaluate_submission.py` from <HTB_RESTORE>/HEPToolBench_v122 (with C8/C9), in two views:
  - official: the raw response as the canonical runner saves it (`response.strip()` plus a newline);
  - tolerant: the extracted text.
- **Scoring exceptions:** a scorer exception gives score 0 and `scorer_exception`, with the traceback kept locally.
- **Pass-critical checks:** each scorer's required checks plus its hard failure modes. The list is checked against the scorer's own `passed` on every record.
