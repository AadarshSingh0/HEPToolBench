# Run E: rules (frozen before the first model call)

Run E extends the A3 iterative study to all 30 locally served deployments, with up to 5 answers per unit and the S2 success rule fixed in advance as the primary rule. Brief: `<PATCH_DIR>/BRIEF_M2_extension_E.md`. A3 rules: `iterative/RULES.md`. S2: `iterative/RULES_A6.md` section 1. Everything not stated here is as in A3. The A3 and A6 files and data are not modified.

## 1. Units and inputs
- **Deployments:** the 30 `route=local` deployments of `config/deployment_config.csv` in the v1.2.2 package (`frozen/models_E.json`).
  - Weights: the canonical digest. All 30 matched host B at E0.
  - Before a deployment's first call its digest is checked again. A deployment whose digest differs or is missing is not run (`digest_mismatch`), and this is recorded.
  - Run order: parameter size ascending ("M" read as millions), ties broken by deployment name.
  - A deployment is finished, its MG executions included, before the next one starts.
- **Tasks:** the 5 matched native requests mg_basic_001, mg_basic_002, mg_basic_003, mg_runcard_004 and mg_workflow_005. 30 × 5 = 150 units.
- **First turn:** the frozen A3 `prompts/<task>_first_turn.txt`, byte for byte. This is the native prompt plus the frozen A3 `docs_block.txt` (sha256 9e4b99f8…, as in A3 FREEZE.txt) via `prompt_template.txt`. Copies are in `frozen/`, and hashes in FREEZE_E.txt.
- **Feedback:** the frozen A3 `feedback_template.txt`. The placeholder is replaced by the harness feedback body: the last 60 lines of the combined MG stdout and stderr, at most 4000 characters, with the 45-min timeout header when MG timed out.

## 2. Conversation, answer cap and stop rule
- **Conversation as in A3:** one `/api/chat` conversation per unit. Answer 1 is sent with the first turn only; this is the docs-only condition. The history carries each answer's `message.content` exactly as returned. `message.thinking` is stored locally but not sent back.
- **Answer cap:** at most 5 answers per unit.
- **Primary success rule: S2 (RULES_A6 section 1, `a6_common.s2_eval`, unchanged).** S2 is the frozen A3 rule, and also:
  - the answer is not degenerate (it has at least one MG command; for 004, at least one run-card line applied);
  - no MG log line matches `Command .+ not recognized`.
- **Stop rule:** a unit stops at the first answer that is an S2 success. After an answer that fails S2, with k < 5, the feedback turn is sent and answer k+1 is requested. This includes an answer that passes the frozen A3 rule S1 but fails S2.
- **S1 is recorded too:** for every executed answer, the frozen A3 rule (harness `mg_success`) is recorded.
- **S2 failure reason per executed answer:**
  - `error`: frozen-rule failure other than a missing events file, including MG timeout;
  - `no_events`: the run was launched but no events file exists;
  - `degenerate`;
  - `not_recognized`;
  - `none` for an S2 success.

## 3. Generation and the context limit
- **Generation as in A3:** canonical per-model settings with num_ctx 16384 (`frozen/generation_settings_E.json`).
  - stream false;
  - `think:false` for qwen3.5:27b and qwen3.5:35b (canonical serving), not sent otherwise;
  - temperature, seed, num_predict, keep_alive and system prompt not sent.
- **Context check.** A call counts as hitting the context limit if any of the following holds:
  - (i) done_reason is `length`;
  - (ii) prompt_eval_count + eval_count ≥ the num_ctx of the call;
  - (iii) for answer k ≥ 2, prompt_eval_count(k) < prompt_eval_count(k−1) + floor(c/8), where c is the number of characters of answer k−1 plus feedback k−1. This means Ollama dropped earlier messages. On the A3 data the increase per turn was 2.65 to 4.16 characters per token, with no case below c/8 in 46 turns.
- **Pre-check:** if prompt_eval_count(k−1) + floor(c/8) ≥ 16384, the history already exceeds 16384 tokens, so the call is sent at num_ctx 32768 directly (`ctx_retry=1`).
- **Retry:** otherwise, a call that hits the context limit is repeated once at num_ctx 32768 (`ctx_retry=1`). The 32768 answer is kept even if it hits the limit again; `ctx_still_hit` records which condition.
  - If the retry itself fails (infrastructure), the 16384 answer is kept (`ctx_retry_failed`).
  - An HTTP 4xx that names the context is treated as a context hit.
- **Models that may cap num_ctx:** Ollama may cap num_ctx at a model's trained context length: llama3:8b 8192, phi4:14b 16384. These calls go through the same check, and the result is recorded.

## 4. Execution and scoring
- **Execution:** the A3 harness, unchanged (`harness.py` sha256 01ace899…):
  - MG 3.5.12, Pythia 8.316, Delphes 3.5.1;
  - a fresh run directory per execution and the 45-min limit;
  - the same mg_runcard_004 handling (the A3 DY_rc template, merge of `value = name` lines, launch);
  - at most two executions at once.
- **After each execution:** the log, the file list with sizes, whether an events file exists, and result.json are kept. The run directory is deleted.
- **Kept cards and MG config guard:**
  - Before deletion, the run, proc and param cards and the banner are copied to `mg/kept_cards/`, using a thread-local `shutil` proxy as in A6.
  - After each execution, the MG configuration guard restores `/opt/MG5_aMC/input/mg5_configuration.txt` to the known-good file (sha256 692fbe33…, A3 D9 / A6) if an answer changed it. Each restore is logged in `work/mg5_configuration_guard.jsonl`.
- **Extraction:** the frozen `symmetric/extract_native.py`. The tolerant artifact is what MG runs.
- **Scoring:** v1.2.2 native scorers through `runners/evaluate_submission.py`, called exactly as in A3 (`score_iterative.score`/`view`).
  - official view: the raw response as the canonical runner saves it (`response.strip()` plus a newline);
  - tolerant view: the extracted artifact;
  - the tolerant view is primary.

## 5. Fallback table (from the brief) and its implementation
| Problem | Action | Flag |
|---|---|---|
| Context limit (section 3) | repeat that call once at num_ctx 32768; if it still stops, keep the answer | `ctx_retry=1` |
| HTTP 500 or out of memory | unload every other model on host B (`keep_alive: 0` for each model in `/api/ps`), retry, twice; then serve on CPU with the same weights: same tag, `options.num_gpu=0`, no new tag created on host B. On CPU, one more try; then `infra_fail`. A deployment that needed the CPU fallback stays on CPU for the rest of run E. | `cpu_fallback=1` |
| Call longer than 30 min | the client aborts at 1800 s (socket timeout; stream false), retries once, then `infra_fail` at that answer | `infra_fail` |
| MG crash unrelated to the answer | fix the plumbing and re-execute the same answer; the model is never asked again | DECISIONS.md |
| Deployment cannot be loaded | if its first call ends in `infra_fail` after the HTTP 500 path or with 404, the deployment is skipped (`not_loaded`) and recorded | `not_loaded` |

- **Other transport errors:**
  - Errors are: connection errors, malformed or incomplete replies, forbidden control characters, and an empty reply whose done_reason is not `length`.
  - They are retried as in A3, waiting 60, 120, 240, 480 and 960 s, with the host gate before each try, then `infra_fail` (reason `transport`).
  - A transport `infra_fail` gets one final retry after all deployments (as A3's final pass), with the model reloaded.
  - A timeout or HTTP 500 `infra_fail` is not retried again.
- **Host down:** the A3 host gate waits, checking `/api/version` every minute for the first hour and then every 15 min, with no give-up deadline.
- **Infrastructure events are not model failures.** They are listed separately.

## 6. Conditions and analysis (E4)
Per unit, all from the same conversation:
- **D:** answer 1 (docs only).
- **S1cap3:** the first answer k ≤ 3 that is an S1 success, else answer 3 (the A3 protocol).
- **S2cap3:** the same with S2.
- **S2cap5:** the first S2 success k ≤ 5, else answer 5. This is the full run and the primary condition.
- **C1:** native one-shot, canonical v1.2.2 run.
  - Official: the main CSV `data/HEPToolBench_v1_2_2_42deployments_31tasks.csv`.
  - Tolerant: the package `symmetric/symmetric_records.csv`, native side. Its official values equal the main CSV for all 150 units (checked at E1, no difference). This is the same source as A3's C1, `symmetric_records_c8c9.csv`, which is byte-identical.
- **C4:** structured, canonical v1.2.2 main CSV, paired structured task (mg_structured_001/002/003, mg_runcard_structured_004, mg_workflow_structured_005). Official view only, as in A3.

A condition's value per unit is the scorer score and pass of its final answer, in the tolerant view (primary) and the official view. C4 is always official.

- **Exclusions:**
  - A unit with `infra_fail`, `not_loaded` or `digest_mismatch` has no S2cap5 value. It is excluded from every condition, C1 and C4 included, so all conditions are compared on the same units. Denominators are shown.
  - C1 and C4 over all 150 units are given as a reference line.
  - Units with `ctx_retry` or `cpu_fallback` are included and listed.
- **Main table:** passes and mean score for C1, D, S1cap3, S2cap3, S2cap5 and C4. Tolerant and official views. All 5 tasks (/150) and without mg_basic_003 (/120).
- **Tests:**
  - Exact one-sided Wilcoxon signed-rank tests, with the code and conventions of the package `stats/family_tests.py`: `exact_wilcoxon`, `deptest`, `famtest` and `fam`, loaded from that file without running it; midranks, zero differences dropped, exact enumeration.
  - Deployment level: per-deployment mean over its included units.
  - Family level: family means of the deployment values (`fam()`).
  - Pairs and alternative hypotheses: D > C1; S2cap5 > D; S2cap5 > S2cap3; C4 > S2cap5. Each is tested on mean score and on pass fraction.
  - Primary: tolerant view, all 5 tasks. Also reported: official view.
- **Classes (E3, `classes_E.csv`):** one row per S2cap5 final answer that is an S2 success but fails the scorer in the tolerant view.
  - Classes (a)–(e) are as in RULES_A6 section 5, with precedence e > d > c > b > a.
  - Card source: for 004, the harness `run_card_used.dat`; otherwise the kept banner or run card; else MG's default card plus the changes MG logged.
  - Each row is reviewed by hand (A6.4 procedure). The reason is one line and does not quote the response.
- **Repeat comparison:** the 10 A3 deployments are shown with E next to A3 (C2, C3) and A6 (C3-S2). E is a repeat run, unseeded.

## 7. Data handling
- Responses, thinking, MG logs, kept cards and dossiers stay in `<WORK>/raw/` (local only).
- `records_E.csv` and `classes_E.csv` hold scores, flags, hashes and short labels only.
- Host B is named "host B"; no private address or home path appears in shared files.
- No hosted API and no keys. No commit, push, tag or release.

## Addendum 1 (2026-12-28 10:05 IST, 04:35Z): exclusion and sensitivity for E4

Added on request, during E2 and before any analysis. The running driver was not stopped or changed. This addendum replaces the exclusion rule in section 6 (a unit with infra_fail excluded from every condition). Everything else in section 6 stands.

1. **Per-condition exclusion.** An infra_fail at answer k affects only the conditions that need answer k.
   - D uses answer 1, so a unit counts in D if answer 1 exists.
   - For S1cap3, S2cap3 and S2cap5, the unit is excluded only if the conversation in that condition would have reached answer k: no S1 success (S1cap3) or S2 success (S2cap3, S2cap5) at an earlier answer, and k at most the cap. This is what `e_common.condition_final` returns on the answers that exist.
   - A `not_loaded` unit counts as an infra_fail at answer 1. A `digest_mismatch` unit is excluded from all E conditions. Neither has occurred so far.
2. **Paired exclusion.**
   - A unit excluded from a condition is also excluded from C1 and C4 in every comparison with that condition.
   - Each test uses the same units on both sides: the units the two conditions share.
   - n is reported for every condition and every test (units; deployments and families in the tests).
3. **Main table.** Each E condition is shown over its own units, with C1 and C4 on the same units next to it. C1 and C4 over all 150 units are reference rows.
4. **Sensitivity.** The main table and the tests are repeated with every infra_fail counted as a failure (score 0, not passed) in each condition where it occurs, meaning the conditions from which point 1 excludes the unit. All units then count in every condition.
5. **Listing.** The infra_fail units are listed by model, task and answer number. For each, the list gives the wall time each call try had used, the total, and the conditions it affects.
