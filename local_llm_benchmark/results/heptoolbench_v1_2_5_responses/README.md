# HEPToolBench v1.2.5: hosted answers, repeated runs and the context rerun

This folder holds the text of the answers behind three published result sets, so that anyone can score them again with the public scorers. With this release, the scores in the paper can be recomputed from public files, except those of three Sarvam-105B answers that were never saved, eight run E answers that repeat a local file path, and the first ten-model iterative study. No score, scorer, prompt or result changed, and no model was called for this release.

**The files are unedited AI output.** Nothing was corrected or normalised. An answer may be wrong or malformed, and it may contain Markdown, explanations or reasoning text. The answers are released only so that the scores can be checked.

**Terms of the hosted providers.** The answers in `hosted/` were produced by models of other companies, served by GitHub Models (the OpenAI GPT-4.1 models and Meta's Llama-3.3-70B-Instruct), Google (Gemini), Mistral AI (Codestral, Devstral, Magistral, Mistral Large and Mistral Medium) and Sarvam AI (Sarvam-105B). Their use stays subject to the terms of these providers and of the models' own licences, for example the terms on using outputs to train competing models.

## Contents

| Set | Folder | Answers of | Published rows | Released |
|---|---|---|---|---|
| H | `hosted/<task_id>/responses/<model>.txt` | the 12 hosted deployments on all 31 tasks, one answer per deployment and task (main CSV) | 372 | 369 |
| R | `repeated_runs/<task_id>/<model>/repeat_<k>.txt` | the five repeated runs of 10 local deployments on all 31 tasks, k = 1 to 5 (stability CSV) | 1,550 | 1,550 |
| W | `context_rerun/<task_id>/responses/<model>.txt` | the B2 rerun of 4 local deployments at `num_ctx` 32768 on all 31 tasks (`../heptoolbench_v1_2_2/context/`) | 124 | 124 |

In total there are 2,043 answers. The other 3 answers are not released; `not_released.csv` lists them with the reason.

`<model>` is the deployment name with `:` and every character other than letters, digits, `_`, `.` and `-` replaced by `_` (`safe_model_name()` in `runners/run_ollama_task.py`, as in the v1.2.4 folder). For example, `gemma4:26b` becomes `gemma4_26b.txt`, and `Llama-3.3-70B-Instruct (GitHub Models)` becomes `Llama-3.3-70B-Instruct_GitHub_Models_.txt`. `manifest.csv` gives the deployment name of every file.

## Which bytes are stored

- **Set H: the file that the scorer read.** The API runners saved it as `answer.txt` or under the task's artifact name (for example `proc_card.dat` or `params.json`); all are stored here with the extension `.txt`. The API runners dropped provider-separated reasoning blocks before saving (`../heptoolbench_v1_2_2/symmetric/RULES.md`). No API JSON, request ID, header, account or usage data is included.
  - Where `../heptoolbench_v1_2_2/symmetric/symmetric_records.csv` has a row for the deployment and task, the SHA-256 of the file equals its `response_sha256`.
- **Set R: the file that the scorer read.** The runner saved the visible output, which is also the submitted artifact. Thinking text that the server returned separately is not part of it.
- **Set W: the text that the model returned.** Its SHA-256 is `response_sha256` in `../heptoolbench_v1_2_2/context/b2_context_rerun_records.csv`. The scored file is this text with surrounding whitespace removed and one newline added; its SHA-256 is `artifact_sha256` there.

The prompts are not repeated here. For sets R and W, the prompt hash recorded for every answer equals the SHA-256 of `build_prompt()` in `runners/run_ollama_task.py`; the same prompts are in `../heptoolbench_v1_2_local_native_responses/<task_id>/prompt.txt` (native tasks) and `../heptoolbench_v1_2_4_local_responses/structured_*/<task_id>/prompt.txt` (structured tasks). For set H the request files of the API runners are not released, and this release does not check the hosted prompts.

## Score the answers again

From the top folder of a clone:

```
python3 -B local_llm_benchmark/results/heptoolbench_v1_2_5_responses/rescore_public_responses.py
```

The script needs Python 3.10 or newer and the standard library only. With the default of 8 parallel scorer calls it takes about a minute on an 8-core machine. It writes nothing into the repository.

**What the script does:**
- It checks every file against `manifest.csv`, and the earlier local answers it uses against their own manifests.
- It checks that every published row of the three sets has a file here or a line in `not_released.csv`.
- It scores each answer with the public entry point `runners/evaluate_submission.py` and compares the result with the published rows:

| Answers | Compared with |
|---|---|
| set H | score and pass in `../heptoolbench_v1_2_2/data/HEPToolBench_v1_2_2_42deployments_31tasks.csv`; where a row exists in `symmetric_records.csv`, also its official, strict (`verbatim_passed`) and tolerant columns |
| set R | score and pass in `../heptoolbench_v1_2_2/data/HEPToolBench_stability_v1_2_2_10models_x5.csv`, and `strict_passed` wherever the scorer reports one (the native scorers report none) |
| set W | score and pass in `b2_context_rerun_records.csv` |
| the 150 matched structured answers of the local deployments (`../heptoolbench_v1_2_4_local_responses/`) and their 150 matched native answers (`../heptoolbench_v1_2_local_native_responses/`) | the official, strict and tolerant columns of `symmetric_records.csv` |

- It prints the passes of the matched units in the three views:

| Matched answers | Units | Strict | Tolerant | Benchmark |
|---|---|---|---|---|
| Local native | 150 | 9 | 11 | 9 |
| Local structured | 150 | 58 | 112 | 112 |
| Hosted native | 58 | 12 | 21 | 12 |
| Hosted structured | 58 | 29 | 57 | 57 |

- It recomputes `repeated_native_common_rule.csv` (below) and compares it with the file.
- It exits with status 1 if any score, pass or total differs, any file is missing or any published row is unaccounted for.

**The three views** are those of `../heptoolbench_v1_2_2/symmetric/RULES.md`:
- **Benchmark** (the official rule): the scorer's pass on the scored file.
- **Strict:** native answers as in the benchmark rule; structured answers must also pass the scorer's own `strict_passed` check (bare JSON, no fence and no surrounding text).
- **Tolerant:** native answers are scored after `extract_native()` (`../heptoolbench_v1_2_2/symmetric/extract_native.py`: `<think>` blocks removed, the first fenced block kept, whitespace trimmed); structured answers as in the benchmark rule. This is the same clean-up for both forms that `../heptoolbench_v1_2_2/paper_a/scripts/make_common_rule.py` uses.

**Known issue in the failure modes of the main CSV:** for the hosted rows, the `failure_modes` column of the main CSV is empty in 348 of 372 rows. For 202 released hosted answers the scorer reports failure modes while score and pass agree. The script lists these rows and does not count them as differences. The CSV is not changed. Scores and passes are not affected.

## Repeated native answers under the tolerant view

`repeated_native_common_rule.csv` gives, for the 250 repeated answers of the five matched native tasks (`mg_basic_001`, `mg_basic_002`, `mg_basic_003`, `mg_runcard_004` and `mg_workflow_005`; 10 deployments x 5 repeats), the official score and pass and the tolerant score and pass. The tolerant values come from the unchanged `extract_native()` and the public scorers. Under the benchmark rule 9 of the 250 answers pass, and under the tolerant view 11.

## What is not public

- the 3 hosted answers listed in `not_released.csv` (Sarvam-105B on `benchmark_recommendation_018`, `mg_basic_002` and `mg_runcard_004`), which were never saved; their published scores are carried from v1.2.1, as `../heptoolbench_v1_2_2/README.md` describes;
- the 8 answers of run E that contain a local file path (`../heptoolbench_v1_2_4_local_responses/not_released.csv`);
- MadGraph logs and run folders, the feedback messages of the iterative studies, thinking text returned separately by the servers, and the raw API responses;
- the answers of the first ten-model iterative study (`../heptoolbench_v1_2_2/iterative/`).

## Files

| File | Contents |
|---|---|
| `manifest.csv` | One row per released answer: `set`, `task`, `model`, `repeat`, `file`, `sha256`, `bytes`, and `score` and `passed` as published (main CSV for set H, stability CSV for set R, `b2_context_rerun_records.csv` for set W). |
| `not_released.csv` | The answers that are left out, with the reason. |
| `repeated_native_common_rule.csv` | The 250 repeated native answers: `model`, `task_id`, `repeat`, `official_score`, `official_passed`, `tolerant_score`, `tolerant_passed`. |
| `rescore_public_responses.py` | The rescoring script. |
| `CHECKSUMS.sha256` | The SHA-256 of every other file in this folder. Run `sha256sum -c CHECKSUMS.sha256` here to check them. |
