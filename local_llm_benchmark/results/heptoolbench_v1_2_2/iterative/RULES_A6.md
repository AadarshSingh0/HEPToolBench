# RULES_A6: stricter success rule S2 and the Part A replay (addendum A6)

**This rule was defined after the Part A results were seen.** Section 3 of ITERATIVE_REPORT.md found two blind spots in the frozen success rule (RULES.md, harness.py), and A6 measures how much the iterative baseline changes when they are treated as failures. It is a sensitivity analysis, not a replacement for the frozen protocol. Source brief: <PATCH_DIR>/BRIEF_M2_addendum_A6.md.

## 1. S2

An MG execution is an **S2 success** if and only if all of the following hold:

1. **Frozen rule.** It is a success under the frozen Part A rule: exit code 0, no log line matching the harness ERROR_PATTERNS, and an events file if the executed input contains `launch`. The value is `mg_success` in `mg/result.json`, unchanged.
2. **No skipped command.** No line of the combined MG log (`mg/mg_log.txt`, ANSI escape codes removed, tested line by line) matches
   `Command .+ not recognized`
   (Python `re.search`, case-sensitive). This covers both forms MadGraph 3.5.12 prints when it skips an input line:
   - `Command "<line>" not recognized, please try again`
   - `Command <word> not recognized. Did you mean '<suggestion>'?. Please try again`
3. **Not degenerate.**
   - **Tasks mg_basic_001, mg_basic_002, mg_basic_003, mg_workflow_005:** the executed artifact has at least one line matching
     `^\s*(import|define|generate|add|output|launch|set|shower|detector|madspin|analysis|done|0)\b`
     This is the same "MadGraph command" definition as the A5 degenerate count (report_iterative.py, `MG_CMD`).
   - **Task mg_runcard_004:** at least one artifact line was applied to the run card, meaning its harness action is `replaced` or `appended` in `result.json` `run_card_actions`. This is `mg_rc_lines_applied > 0` in iterative_records.csv.

**`s2_reason`** gives the S2-only condition that turns a frozen-rule success into an S2 failure:
- `degenerate`, tested first;
- otherwise `not_recognized`;
- `none` for an S2 success, and for an execution that already fails the frozen rule.

**Observed but not part of S2.** `WARNING: invalid set command ...` appears 3 times, in phi4:14b mg_workflow_005 attempts 1 to 3. All three fail the frozen rule, so whether S2 includes this message changes nothing. It is left out so that S2 stays the two conditions named in the brief.

The implementation is `scripts/a6_common.py` (`s2_eval`), frozen together with this file in FREEZE_A6.txt.

## 2. Replay (A6.2)

For each of the 50 Part A units, read the stored attempts in order and evaluate each under S2 from its stored `mg/result.json`, `mg/mg_log.txt` and `artifact.txt`. Nothing stored is re-executed. Attempts that fail the frozen rule also fail S2, so only a unit's original final attempt can change status.

- **Unit ended `attempts_exhausted`:** unchanged. No S2 success; its final attempt stays.
- **Unit ended `mg_success` at attempt k, and attempt k is an S2 success:** unchanged.
- **Unit ended `mg_success` at attempt k < 3, and attempt k fails S2:** extended. The same conversation continues from attempt k:
  - The next user turn is the frozen `feedback_template.txt`, filled with attempt k's stored `mg/feedback_body.txt`. This is the last 60 ANSI-stripped log lines, at most 4000 characters, exactly as A3 builds it.
  - Each new answer is extracted with `extract_native` and executed with the unchanged harness (`harness.run_artifact`), then judged with S2.
  - The loop stops at the first S2 success or after attempt 3, which is the cap.
- **Unit ended `mg_success` at attempt 3, and attempt 3 fails S2:** not extended. Its final attempt stays, and its S2 outcome is `attempts_exhausted`.

**Settings unchanged from A3:**
- the same 10 deployments and canonical digests, checked again at A6 start; on a mismatch the model is skipped, never pulled;
- `/api/chat` with the full message history, `num_ctx` 16384, `think: false` only for qwen3.5:27b, no temperature, seed or `num_predict`, timeout 6000 s;
- the same frozen first turns and feedback template, verified against FREEZE.txt;
- the same extraction and harness: 45 min timeout, the same error patterns and categories, at most 2 MG runs at once.

Model calls run one at a time, and units run one after another.

**Layout.**
- New attempts: `runs/A6/<model>/<task>/attempt_<k>/`, with the same files as A3.
- Feedback built from an original attempt: `runs/A6/<model>/<task>/attempt_<k>/feedback_message.txt`. `runs/A` is never modified.
- Per-unit outcome: `runs/A6/<model>/<task>/unit_final_s2.json`, for all 50 units.

## 3. Additions needed for A6.4 (no effect on outcomes)

- **Run cards kept for A6 executions.** Just before the harness deletes an A6 run directory, the A6 driver copies these files into `mg/kept_cards/`:
  - `Cards/run_card.dat`
  - `Cards/proc_card_mg5.dat`
  - `Cards/param_card.dat`
  - `Events/*/*banner.txt`

  It does this by giving the harness a `shutil` proxy whose `rmtree` copies the cards first; the harness code is unchanged. A6.4 can then confirm a setting from the run card MG actually used. For original Part A executions the run directories are already deleted. There, the run card used is MG's default card plus the changes MG logged (`modify parameter <name> of the run_card.dat to <value>`). The MG 3.5.12 default beam energy is 6500 GeV per beam, as the stored DY default card confirms.
- **MG configuration guard.** MG saves options set by `set <option>` into `/opt/MG5_aMC/input/mg5_configuration.txt` (DECISIONS D9). A6 snapshots that file at its start. After every A6 MG execution it compares the file with the snapshot. If the file changed, the changed version is copied to `work/` and the snapshot is restored before the next execution, and the event is logged. So one answer's configuration change cannot affect a later run.
- **Host-down deadline.** "Retry every 15 min until 08:00 IST" uses the first 08:00 IST after the A6 start, stored in `work/a6_host_deadline_epoch`.

## 4. Records (A6.3)

`iterative_records_S2.csv` has the columns of iterative_records.csv plus `s2_success`, `s2_reason` and `extended_from_attempt`. It holds one row per attempt in the S2 run: the original attempts and then the A6 attempts.
- Score columns of original attempts are recomputed with the A4 code path and must equal iterative_records.csv.
- New attempts are scored the same way: v1.2.2 native scorers, official view = response.strip() plus a newline, tolerant view = extracted artifact.
- `is_final_attempt`, `unit_outcome` and `attempts_used` describe the S2 run. `unit_outcome` is `mg_success` for an S2 success and `attempts_exhausted` otherwise.
- `extended_from_attempt` is the original final attempt on every row of an extended unit, and empty otherwise.

**C3-S2** is the final attempt of each unit in the S2 run.

## 5. Classes of final failing artifacts (A6.4)

**Which artifacts.** Every final artifact that fails the scorer in the **tolerant view**, in the original run and in the S2 run. The tolerant artifact is what MG executed. `official_passed` is listed too.

**Exactly one class**, decided in the order **e > d > c > b > a**: the first class that applies is assigned.

- **(e) MG failed.** No frozen-rule MG success at the final attempt. Detail: the harness MG error category.
- **(d) Nothing executed.** This follows the addendum's wording literally: no process generated, or no run launched.
  - **Tasks 001, 002, 003, 005, no process generated:** no `generate` or `add process` line was executed (none was written, or MG skipped it). Detail: `no process generated`.
  - **Same tasks, no run launched:** no `launch` was executed with an events file produced. Detail: `process generated, no run launched`, so these can be counted separately.
  - **Why a card without a launch counts as (d):** every task's pass-critical beam checks require the answer to set 13 TeV beams, and only a launched run can apply them. So a card without a launch never executes the requested collisions.
  - **Task 004 is never (d)**, because the harness always launches the DY process. A card with no applied line runs MG's default card and is judged under (b).
  - **Consequence:** (a) and (b) are assigned only to launched runs, which have a banner or an events file.
- **(c) Process differs.** The generated process or model differs from the request. Requested: `p p > e+ e-` (001), `p p > t t~` (002, 005), `p p > h j` (003) with `define p = define j = g u c d s u~ c~ d~ s~`, all in the SM. Categories:
  - different final state;
  - decay chain added (`,`);
  - particles excluded (`/`, `$`);
  - coupling-order tag (`QCD=`, `QED<=` and similar);
  - other, with the reason: NLO tag `[QCD]`, a non-SM model, or a different multiparticle definition.
- **(b) Setting differs.** MG executed a run in which a requested setting differs from the request. Requested settings:
  - every task: `ebeam1 = ebeam2 = 6500`;
  - 004: also `nevents 10000`, `iseed 42`, `ptl 20`, `etal 2.5`;
  - 005: also `nevents 10000`, `iseed 42`, Pythia8 shower on, Delphes on, MadSpin off. Shower, detector and MadSpin are judged from the produced files.

  Detail: `<parameter> requested <value>, used <value>`.

  **Where the used value comes from (`card_source`), in this order:**
  1. For 004, the harness's `run_card_used.dat`.
  2. For A6 attempts, the run banner kept from the execution, else its `Cards/run_card.dat`.
  3. For original attempts, the same files from the card capture re-execution (`scripts/a6_cards.py`, `runs/A6_cards`). This executes the stored artifact again with the unchanged harness and is used only as evidence for this class.
  4. Only when none exists: MG's default card (6500 GeV per beam) plus the changes MG logged. `card_source` then says so.
- **(a) Requested physics executed.** None of the above applies. The remaining pass-critical failures are then beam-energy lines that are absent or skipped while MG used 6500 GeV per beam, an output-directory name, or format. Detail: the failing pass-critical checks.

**Revision before any A6 model call (DECISIONS D12).** The first freeze (04:40:43Z) exempted tasks 001 to 003 from the launch condition of (d). That contradicted the addendum's wording, so it was changed to the literal reading above and re-frozen. The first version is kept at work/RULES_A6_v1_43c95fe3.md.

**Procedure.** `scripts/a6_classify.py` writes a local evidence file per artifact (`work/a6_dossier/`, never shared) and a provisional class (`final_artifact_classes_auto.csv`, basis `auto`). Every artifact is then read by hand: the response, the MG log and the card. The reviewed class goes in `final_artifact_classes.csv` (basis `reviewed`), which holds labels and values only. Where review changes the automatic class, the reason is given in `detail`.
