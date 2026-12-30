# Run E: decisions and deviations

Every entry gives the time (IST and UTC) and the reason. Fallback-table entries refer to BRIEF_M2_extension_E.md.

## 2026-12-27 12:19 IST (06:49Z) E-D1: main disk has 9.7 GB free, below the 15 GB precondition
- **Situation:** `/` (nvme0n1p3) shows 9.7 GB available of 196 GB (95 % used). The brief asks for at least 15 GB. The vol drive has 559 GB available (precondition of 60 GB met).
- **Decision:** proceed. Run E writes nothing to the main disk:
  - all run outputs, MG run dirs, logs and raw responses go to `<WORK>` and `<MG_RUNS>`;
  - TMPDIR is set to `<WORK>/tmp`;
  - Python runs with `-I -B` and PYTHONDONTWRITEBYTECODE=1;
  - the MG configuration guard (A6) restores `/opt/MG5_aMC/input/mg5_configuration.txt` in place if a model-written `set` changes it (A3 D9).
- **Monitoring:** the driver records main-disk free space in every STATUS line. If it falls below 3 GB, new MG executions pause (model calls go on), and an entry is added here.
- **Not done:** no user data or system files were deleted to free space.

## 2026-12-27 12:19 IST (06:49Z) E-D2: snap hold not possible
- **Situation:** `sudo -n true` returns "a password is required", so `sudo snap refresh --hold=72h` cannot be run unattended.
- **Decision:** proceed without the hold (allowed by the brief). In A3, a snap refresh filled the main disk (D7). That risk remains; the main-disk monitor in E-D1 covers it.

## 2026-12-27 12:30 IST (07:00Z) E-D3: E0 environment record (observation)
- **Ollama:** host B runs Ollama 0.32.13, the same version as A3. Before E2, `/api/ps` showed no loaded model.
- **Deployments:** the 30 `route=local` deployments of `config/deployment_config.csv` (v1.2.2 package). For all 30, the `/api/tags` digest on host B equals the canonical digest. For gemma4:31b, the CSV cell lists two digests; the `gemma4:31b` tag matches its own canonical digest 6316f0629137. No deployment is excluded.
- **Tools:** MadGraph 3.5.12, Pythia 8.316 (`pythia8-config --version`), Delphes 3.5.1 (CHANGELOG head).
- **MG config:** `/opt/MG5_aMC/input/mg5_configuration.txt` sha256 692fbe33…, equal to the A6 known-good snapshot.
- **DY template:** the mg_runcard_004 DY_rc template from A3 (`<MG_RUNS>/DY_rc_template`, created 2026-12-25T14:26Z) is reused unchanged. It is the same handling as in A3.

## 2026-12-27 12:34 IST (07:04Z) E-D4: E1 freeze and implementation choices (fixed in RULES_E.md before the first call)
- **Freeze:** FREEZE_E.txt was written at 07:04:49Z with 56 checked lines (copies in `frozen/`, chmod 444). The first model call followed at 07:04:54Z.
- **Choices the brief leaves open, fixed in RULES_E.md:**
  - **CPU fallback:** same tag with `options.num_gpu=0`; no new tag is created on host B. Once used, it is sticky for that deployment.
  - **"Unload other models":** `keep_alive: 0` for every other model in `/api/ps`. Host B may be shared with another job (A3 D4); any unload is logged in the call record.
  - **30-min limit:** 1800 s client socket timeout, with stream false.
  - **Context check:** done_reason `length`, or prompt+eval ≥ num_ctx, or prompt growth below c/8 (truncated history). A pre-check sends 32768 directly when the history alone exceeds 16384.
  - **Host gate:** no give-up deadline.
  - **Transport `infra_fail`:** one final pass, as in A3.
  - **Exclusion rule for `infra_fail`/`not_loaded`/`digest_mismatch` units:** excluded from every condition, C1 and C4 included.
  - **C1 tolerant source:** package `symmetric/symmetric_records.csv` (official equals the main CSV for all 150 units).
  - **One-sided alternatives:** D>C1, S2cap5>D, S2cap5>S2cap3, C4>S2cap5.
- **Message builder check:** E's builder reproduces all 96 stored A3 requests byte for byte.

## 2026-12-27 12:41 IST (07:11Z) E-D5: resume test (plumbing check, no design change)
- **What was done:** during the first deployment, the driver was killed on purpose (TERM to its own process group) while the gemma3:270m mg_basic_001 answer 3 call was in flight. No MG run was active. The driver was relaunched at 12:41:33.
- **Result:** the answer was requested again with the identical stored request (the equality assertion passed), and the run continued.
- **Effect:** the interrupted call stored no answer. It counts like a transport retry and is not a model answer.

## 2026-12-27 22:17 IST (16:47Z) E-D6: first 30-min timeouts (observation; fallback table applied, no design change)
- **Event:** gemma4:12b (thinking capable), mg_basic_001, answer 1. The call was aborted at 1800 s, retried once, and aborted again at 1800 s. It is recorded as `infra_fail` (reason `timeout`) and the unit stops there. This follows the brief's fallback table.
- **Context:** host B's GPU is a Quadro P1000 with 3.9 GiB usable (config/HARDWARE_REPORT.md). `/api/ps` showed gemma4:12b with 2.8 of 8.1 GB in VRAM, so most layers of every model above about 3B run on the CPU (i7-11700). Measured generation so far: about 5 tok/s for qwen2.5-coder:7b. Thinking models that reason at length at num_ctx 16384 can therefore exceed 30 min.
- **Expected effect:** more `infra_fail` timeouts for the larger and thinking deployments, each costing up to 1 h of wall time. Such units are excluded from the comparisons and listed separately (RULES_E sections 5 and 6). The 30-min limit is part of the frozen design and is not changed.

## 2026-12-28 06:20 IST (00:50Z) E-D7: status line fix (display only)
- **Fix:** `scripts/status_E.py` now names the deployment of the most recent call. Before, it named the first deployment with an unfinished unit, which was gemma4:12b because units stopped by `infra_fail` are finalized only at the end of the run. It also counts infra_fail-stopped units as done for the units/150 figure and the ETA.
- **Scope:** no effect on the run, the data or the protocol.

## 2026-12-28 10:05 IST (04:35Z) E-D8: analysis clarification for E4 (user request), recorded before any analysis
- **Request (the user's words):** "An infra_fail at answer k affects only the conditions that need answer k. D uses answer 1, so a unit counts in D if answer 1 exists. For S1 cap 3, S2 cap 3 and S2 cap 5, the unit is excluded only if the conversation in that condition would have reached answer k. Exclusion is paired. A unit excluded from a condition is also excluded from C1 and C4 in every comparison with that condition. Each test uses the same units on both sides. Report n for every condition and test. Sensitivity: repeat the main table and the tests with every infra_fail counted as a failure (score 0, not passed) in the condition where it occurs. List the infra_fail units by model, task and answer number, and give the time each call had used."
- **Recorded as:** Addendum 1, appended to `frozen/RULES_E.md` (sha256 0fdc3d66… → e109cb51…).
  - The original is kept as `frozen/RULES_E_v1_0fdc3d66.md`.
  - The checked line in FREEZE_E.txt was updated, with a history comment and a checked line for the original. All checked lines verify, so a restart of run_E.py passes the freeze check.
- **Scope:** it replaces the RULES_E section 6 rule that excluded an infra_fail unit from every condition. It does not change E2. The running driver was not stopped or changed. score_E.py is unchanged: its per-answer `final_*` flags already mark a condition as undecided only when it would need the missing answer. The new rules are implemented in report_E.py.
- **"Before any analysis":** no E4 analysis had been run. On 2026-12-27 12:46 IST the E3/E4 scripts were run once as a code test on the first deployment's 5 units (gemma3:270m). Those outputs were moved to `work/pipeline_test_20261227/` and are not results.
- **Situation at the time:** 6 units had stopped with a timeout `infra_fail`: gemma4:12b 001/003/005 and phi4-reasoning:plus 001/002/003. The run was at deployment 14 of 30.

## 2026-12-29 08:15 IST (02:45Z) E-D9: repeated empty replies (observation; frozen rule applied, no design change)
- **Event:** deepseek-r1:70b, mg_basic_002, answer 3. All 6 tries returned `done=true`, `done_reason=stop` and empty `message.content`, after 190–928 s each (2760 s in total).
- **Rule applied:** RULES_E section 5, as in A3. An empty reply whose done_reason is not `length` is retried as a transport problem (waits 60–960 s), then `infra_fail` with reason `transport`.
  - A transport `infra_fail` gets one final retry after all deployments.
  - Answers 1 and 2 of the unit exist.
  - Under Addendum 1 the unit counts in D. It is excluded only from the conditions that need answer 3.
- **Note:** failed tries are not stored, so their thinking text is not kept. The behaviour looks model-side: the same request gave the same empty result 6 times, and the host answered normally in between. It is listed separately (reason `transport`, failure mode `empty_response`) and is not counted as a model answer.

## 2026-12-30 00:22 IST (2026-12-29 18:52Z) E-D10: E2 complete, final pass, E3 review (record; no design change)
- **E2 finished** 2026-12-30 00:18 IST; score_E.py exited 0 at 00:19 IST. Unit outcomes: 69 `s2_success`, 71 `answers_exhausted`, 10 `infra_fail`. In all: 476 answers, 22 calls repeated at num_ctx 32768 (`ctx_retry`), 0 CPU fallbacks, 0 MG harness errors.
- **Final pass (RULES_E section 5):** the only transport `infra_fail` (deepseek-r1:70b mg_basic_002 answer 3, E-D9) was retried once.
  - The retry got one HTTP 500 (other models unloaded, then retried), then one empty reply (transport retry), then an answer after 963 s.
  - The unit then went on to answers 4 and 5 under the unchanged stop rule.
  - The unit is therefore complete and not an `infra_fail`.
- **The 10 remaining `infra_fail` units** are all `timeout` (two aborts at 1800 s):
  - gemma4:12b: 001 (answer 1), 003 (answer 3), 005 (answer 1);
  - phi4-reasoning:plus: 001 (answer 2), 002 (answer 1), 003 (answer 2), 004 (answer 2), 005 (answer 1);
  - gemma4:31b: 005 (answer 1);
  - qwen3-next:80b: 005 (answer 3).
- **E3 hand review (A6.4 procedure):**
  - All 43 S2cap5 finals that are S2 successes but fail the tolerant scorer were read by hand: the artifact, the MG log and the card.
  - Review changed 0 automatic classes. The result: (a) 15, (b) 11, (c) 2, (d) 15, (e) 0.
  - The review file is work/classes_E_review.json (labels and one-line reasons, no response text).
- **Label fix in classify_E.py (wording only):** `a6_classify.classify` is unchanged. Its card-source label says "kept from the A6 execution". classify_E.py rewrites this to "kept from the E execution" in `card_source` and the local dossiers, because in E the banner and run card come from the E run.
