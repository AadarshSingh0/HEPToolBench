# Notes to `deployment_config.csv` (Brief C, Part 1)

Generated 2026-12-26 by `config/scripts/build_config.py`. The script is read-only. It made no model generation calls, did not restart Ollama and did not touch any driver.

**Sources.** Every value comes from the raw records of the 1302 v1.2.1 records (42 deployments × 31 tasks):
- **Local (930 records):** the per-record `ollama_http_metadata.json`, the run manifests and `serving_configuration.json`.
- **Hosted (372 records):** the stored result JSON, the archived runners, the API logs, the exception-audit merge manifest and the v1.2.1 Sarvam recovery manifests.

**Cross-checks only.** Read-only `/api/tags`, `/api/show` and a journal extract from host B were used to check values, not to supply them.

**Redaction.** Private addresses are written as `host A` (the address in the run records) and `host B` (the current address of the Ollama machine). The runner, this computer, is written as `runner`.

**Count notation.** In the CSV, `value:n` and `value [n]` both mean "n records".

## 1. What every local record has in common

- **Request body.** The body sent by `runners/ollama_http_transport.py::generate()` (archived copy, sha256 `08954107…`) is exactly `{"model", "prompt", "stream": false, "options": {"num_ctx": N}}` to `/api/generate`.
  - The stored `request` block equals this body minus the prompt.
  - All 930 records have the keys `model`, `options` and `stream`. The only option is `num_ctx`.
  - So no `think`, `system`, `temperature`, `seed`, `top_p`, `top_k`, `repeat_penalty` or `num_predict` was sent. The exception is qwen3.5 (section 2.4).
- **Run manifests.** They agree: `generation_options = {num_ctx, num_predict: "model_default", seed: "unset", temperature: "model_default"}`.
- **Defaults in the CSV.** Where the CSV says `model default (Modelfile: x)`, the value comes from the run-time `model_identity.parameters` string (the `/api/show` parameters captured by the runner). It is identical, as a set, to host B's current `/api/show` for the same digest.
- **Values not in the Modelfile.** `model default (not set in Modelfile)` means Ollama's built-in runtime default applies. That built-in value is not recorded anywhere in the runs (section 3).
- **Other Modelfile parameters, not CSV columns:**
  - `presence_penalty 1.5` for qwen3.5:27b and qwen3.5:35b;
  - `num_keep 24` for llama3:8b;
  - `num_ctx 4096` and `num_gpu 0` for the derived tag `gemma4-31b-cpu:repair`;
  - the per-model `stop` tokens.
- **Identity and HTTP status.** All 930 records have HTTP 200, endpoint `/api/generate` and transport `ollama_http_generate_stream_false`.
- **Cross-check with host B.** For all 31 tags used:
  - the recorded digest, `modified_at` (to the nanosecond) and template sha256 equal host B's `/api/tags` and `/api/show` today;
  - every record matches a `200 POST /api/generate` line in host B's Ollama journal at the record's `created_at` (927 at the same second, 3 one second later). All of these come from the same server process, Ollama 0.31.1. See `HARDWARE_REPORT.md`.
- **Default system message.** Here "default system message" means text the model receives even though the runner sends none:
  - **Modelfile `SYSTEM` present:** devstral:24b, mistral-small3.2:24b, phi4-reasoning:plus, qwen2.5-coder:14b and qwen2.5-coder:7b.
    - Their Modelfile sha256 on host B equals the run-time `modelfile_sha256`, so the same `SYSTEM` text was in force.
    - With `/api/generate` and no `system` field, Ollama uses the Modelfile `SYSTEM`.
    - The text sha256 and length are in the CSV.
  - **System text built into the template:**
    - gpt-oss:20b and gpt-oss:120b (`You are ChatGPT …`, plus `Reasoning: medium` when think is not set);
    - granite4:32b-a9b-h (`You are a helpful assistant. Please ensure …`);
    - ministral-3:14b (a long built-in `[SYSTEM_PROMPT]`);
    - phi4-reasoning:plus (a fixed `You are Phi …` block).
  - **Not determinable from the template:** gemma4 (5 tags), qwen3.5 (2) and qwen3-coder-next. Their template is a passthrough (`{{ .Prompt }}`), and the prompt is built by an Ollama built-in `RENDERER` (`gemma4`, `qwen3.5`, `qwen3-coder`), whose code is not part of the records.
- **Thinking actually returned** (`response.thinking` non-empty; counts only, no text read):
  - 31/31 records each for deepseek-r1:70b, gpt-oss:20b, gpt-oss:120b, qwen3-next:80b, qwen3:14b and qwen3:8b (186 in total);
  - 0 for every other deployment, including the thinking-capable gemma4 tags, phi4-reasoning:plus and qwen3.5 (think=false).

## 2. Values that differ within a deployment, and why

The reasons come from the superseded canonical records, which are still in the run folders: their `done_reason`, `http_status` and `failure_modes`.

### 2.1 num_ctx

| deployment | num_ctx counts | why |
|---|---|---|
| gemma4:12b | 4096:23; 8192:7; 16384:1 | In the remaining20 run, 8 records ended with `done_reason=length` at 4096 (HTTP 200).<br>7 were re-run at 8192 in `httpclean_targeted_repair_nonoom_r01_20260803_*`: mg_basic_001, mg_debug_002, mg_debug_003, mg_workflow_005, cutflow_diagnosis_013, param_card_patch_015, mg_debug_structured_003.<br>1 was re-run at 16384 in `httpclean_repair_gemma4_12b_final_r01_20260803_001`: mg_debug_001. |
| gemma4:26b | 4096:26; 8192:4; 16384:1 | In the core10 run, `context_retry_history` records "Five Gemma4-26B evaluations ended with Ollama done_reason=length at num_ctx=4096", so they were retried at 8192.<br>One of them (mg_debug_002) ended with `done_reason=length` again at 8192. It was re-run at 16384 in `…targeted_repair_nonoom…_009`. |
| qwen3-next:80b | 4096:28; 8192:3 | In remaining20, 3 records ended with `done_reason=length` at 4096. They were re-run at 8192: cutflow_diagnosis_013, param_card_patch_015, benchmark_recommendation_018.<br>1 record returned HTTP 500. It was re-run at 4096: mg_basic_001. |

The core10 `run_manifest.json` has a top-level `num_ctx` of 8192 but `generation_options.num_ctx` of 4096. The top-level value reflects the context retry. The per-record `request.options.num_ctx`, which the CSV uses, shows what was actually sent.

### 2.2 Ollama tag and digest: gemma4:31b

- 16 records use `gemma4:31b` (digest `6316f0629137…`), from the remaining20 run.
- 15 records use `gemma4-31b-cpu:repair` (digest `727cf6f3c097…`). This tag was created on 2026-08-03 at 16:43 IST, after the canonical run, which had 13 records with HTTP 500 and 2 with `deferred_infrastructure_cuda_oom`.
  - It has `parent_model gemma4:31b` and the same weights blob (`sha256-280af6832eca…`), with `PARAMETER num_gpu 0` and `num_ctx 4096`. In other words, it is CPU-only inference of the same weights.
  - The runs are `httpclean_gemma31_cpu_smoke_r01_20260803_001` (mg_debug_structured_001) and 14 `httpclean_gemma31_cpu_remaining14_r01_20260803_*` runs.
- Sampling parameters are the same in both Modelfiles (temperature 1, top_k 64, top_p 0.95). `num_ctx` is 4096 for all 31 records.

### 2.3 Run IDs, same settings

- **gpt-oss:120b:** mg_basic_001 and mg_basic_002 returned HTTP 500 in remaining20. They were re-run with identical settings at 4096 (`…targeted_repair_nonoom…_010/_011`).
- **Other local deployments:** each comes from a single run (core10, remaining20, `httpclean_qwen2_5_coder_7b_full31_r01_20260804`, or the two qwen3.5 runs).

### 2.4 qwen3.5:27b and qwen3.5:35b: think and transport

- The records' `host` field is the loopback proxy `127.0.0.1:11435` on the runner.
- `serving_configuration.json` in each run folder records `upstream_ollama_host` = host A, `think: false`, `num_ctx: 4096`, and "All rows in this run use think=false".
- The runner payload has no `think` field. The proxy added it.
- The proxy script is not archived, so the request body as forwarded is not stored. Consistent with think=false, 0/31 responses carry a `thinking` field.
- Host B's journal shows these requests arriving from the runner.

### 2.5 Hosted deployments

| deployment | what differs | detail |
|---|---|---|
| Gemini 3.5 Flash | call date and runner copy | 9 records come from run `v12_api_frontier_all_all31_20260707_182959` (2026-07-07 18:30–18:55 IST).<br>22 records are regenerations from `HEPToolBench_exception_audit_20260723_114917` (2026-07-24 10:28–10:56 IST, "Gemini quota/rate-limit repair"). The original 2026-07-07 calls for these 22 returned HTTP 429. Their error records are still in `raw_api_json`.<br>In the rerun, scan_results_016 took three attempts with HTTP 429, then a fourth attempt with a second key. |
| Llama-3.3-70B-Instruct (GitHub Models) | call date | 27 records are from 2026-07-07.<br>4 are regenerations from the exception audit (2026-07-24 09:59–10:15 IST), because the original calls returned HTTP 429. |
| GPT-4.1 mini | call date | 30 records are from 2026-07-07.<br>1 (mg_runcard_structured_004) is a 2026-07-24 09:53 IST regeneration, because the original call broke with `IncompleteRead` (no HTTP status). |
| Sarvam-105B | call date and source | 27 records come from 2026-07-07: 22 from the sarvam_only run (`…_173218`) and 5 from the bad9 fill (`…sarvam_bad9_fill_20260707_191234`).<br>3 were regenerated on 2026-08-28 (v1.2.1 recovery manifests): benchmark_recommendation_018, mg_basic_002, mg_runcard_004.<br>1 is a preserved output of a 2026-06-29 run (mg_basic_003). |

**Exception-audit runner copies** (`run_gemini_task.py` sha `965b24ca…`, `run_github_models_one_task.py` sha `099d888e…`):
- They differ from the 2026-07-07 copies in one line only, the import `run_ollama_task2 -> run_ollama_task`. An unfiltered `diff` shows 2 changed lines per file: 1 removed, 1 added.
- The Gemini rerun script passed `--timeout 900`, where the 2026-07-07 runs used the argparse default of 600. This is a client-side wait, not a request field sent to the API.
- The payload, temperature, thinking setting and system text are identical. Both copies were checked by matching the system text in the source.

**GitHub Models, two overlapping runs:**
- Runs `…_182959` (18:29:59–23:02 IST) and `…_190758` (19:07:58–23:24 IST) overlapped, and both saved results for GPT-4.1 mini, GPT-4.1 nano and Llama-3.3.
- The logs have no per-line timestamps, so which run wrote the final stored file is not determinable. The CSV lists "`…_182959` or `…_190758`" for those records.
- GPT-4.1 was run only in `…_190758`.

**Sarvam `max_tokens`:**
- The 22 sarvam_only records match the runner state saved just before the 19:11 empty-content patch (`run_sarvam_one_task.py.before_empty_content_patch`, sha `54067333…`). It has `max_tokens` 4096 and `reasoning_effort` "low" hard-coded.
- The 5 bad9-fill records (19:12–19:29) used the runner after that patch, which is not archived. Its `max_tokens` was still 4096, for two reasons:
  - the 19:11 patch script (`patch_sarvam_runner_v12.py`) contains no `max_tokens` or `reasoning_effort` edit;
  - the 16384 default and the `[sarvam_config]` print both arrive with the 20:13 `patch_sarvam_max_tokens_v12.py`, and the bad9 log has no `[sarvam_config]` line.
- The `max_tokens` values of 16384 and 32768 that appear in the logs belong only to the `bad4_fill` attempts. All of these were rejected (HTTP 403, then HTTP 400 "exceeds the maximum allowed … 4096"), and none produced a retained record.
- The final archived runner (sha `e2f52444…`, default `SARVAM_MAX_TOKENS=16384`) therefore produced no record in the dataset.

## 3. Values that could not be recovered

**Local:**
1. **Ollama built-in sampling defaults.** These apply where neither the request nor the Modelfile sets temperature, seed, top_p, top_k, repeat_penalty or num_predict. They are not recorded in any run file, so the CSV gives no number for them.
   - No deployment sets `seed` or `num_predict`. No seed was sent, so sampling was not seeded.
2. **Default system text for RENDERER models** (gemma4 ×5, qwen3.5 ×2, qwen3-coder-next). The template is a passthrough, and the built-in renderer is Ollama code, not stored in the records.
3. **Jinja templates.** deepseek-r1:70b and phi4-reasoning:plus have templates in Jinja syntax. The template text and its hash are recorded and match host B. How Ollama 0.31.1 applied a Jinja template to `/api/generate` is not recorded.
4. **qwen3.5 proxy.** The proxy script and the forwarded request body are not archived (section 2.4).
5. **Modelfile sha256 differences.** For 8 of the 31 tags, host B's Modelfile sha256 differs from the run-time `modelfile_sha256`: gemma3:12b, gemma3:270m, gemma4:12b, gemma4-31b-cpu:repair, gemma4:e4b, qwen3-coder-next:Q4_K_M, qwen3-next:80b and qwen3.5:27b.
   - The digest, `modified_at`, template and parameter set are all unchanged.
   - Only the hash of the run-time Modelfile text was stored, so the cause cannot be checked. A different order of the `PARAMETER` lines would explain it, but this is not verified.
   - None of these 8 tags has a Modelfile `SYSTEM`.
6. **Ollama version in the run manifests.** It is not recorded there. The CSV value 0.31.1 comes from host B's Ollama service journal instead (`HARDWARE_REPORT.md`).

**Hosted:**
7. **HTTP status of successful calls.** It is not stored. The runners save an artifact only when `requests` reports no HTTP error (or the google-genai SDK does not raise). Failed calls are stored with their error text; those status codes are given in the CSV.
8. **API-side timestamps.** None are stored. Dates are the modification times of the scored files, which were preserved through the archive. Sarvam's recovery dates come from the manifests.
9. **Provider-side model version behind an alias** (for example `openai/gpt-4.1` on GitHub Models). Not recorded: the runners store the requested identifier, not a served model version.
10. **Provider defaults for settings that were not sent:**
    - max output tokens for GitHub Models and Gemini;
    - the thinking level for Gemini 3.1 Flash-Lite;
    - reasoning for Magistral Medium 2509;
    - top_p and seed everywhere.
11. **Sarvam mg_basic_003.** It comes from a 2026-06-29 run. Its request configuration (max_tokens, reasoning_effort, runner version) and HTTP status are not recorded. The v1.2.1 files give only the date and the artifact sha256.

## 4. Discrepancies noticed while building the table

- **Canonical run date.** `sarvam_recovery_report.md` and `RECOVERY.md` give the canonical v1.2 run date as 2026-08-04. The 27 retained Sarvam records were written on 2026-07-07 (17:32–19:27 IST), per their file times and the API logs. The date 2026-08-04 fits the last local canonical runs instead.
- **Cause of the HTTP 400s.** The same report attributes the HTTP 400 records to a rescue attempt that forced `max_tokens=32768`. The logs show HTTP 400 at both 16384 and 32768, and HTTP 403 (bad key) in an earlier attempt. None of these attempts produced a retained output, so the stated retained configuration (4096, low) is unaffected.
- **Hardware.** The manuscript's local hardware sentence mixes two machines. See `HARDWARE_REPORT.md`.
