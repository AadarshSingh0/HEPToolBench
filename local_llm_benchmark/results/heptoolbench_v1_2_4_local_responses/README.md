# HEPToolBench v1.2.4: answers of the 30 locally served deployments

This folder holds the text of the answers that the 30 locally served deployments gave in HEPToolBench, so that anyone can score them again with the public scorers. It adds 1,308 answers to the 240 native answers in [`../heptoolbench_v1_2_local_native_responses/`](../heptoolbench_v1_2_local_native_responses/). No score, scorer, prompt or result changed, and no model was called for this release.

**The files are unedited model output.** Nothing was corrected or normalised. An answer may be wrong or malformed, and it may contain Markdown, explanations or reasoning text.

**Only the locally served deployments are included.** These are not released:
- the answers of the hosted models (GPT-4.1, Gemini, Mistral API, Sarvam and GitHub Models); these were released later, in v1.2.5, in [`../heptoolbench_v1_2_5_responses/`](../heptoolbench_v1_2_5_responses/);
- MadGraph logs and run folders;
- the conversation files of run E, its feedback messages and the thinking text returned by the server.

## Contents

| Set | Folder | Answers to | Answers |
|---|---|---|---|
| A | `structured_main/<task_id>/responses/<model>.txt` | the 20 structured main-suite tasks, one answer per deployment | 600 |
| B | `structured_debug/<task_id>/responses/<model>.txt` | the 3 structured debugging tasks (`mg_debug_structured_001` to `003`), one answer per deployment | 90 |
| C | `field_list/<task_id>/responses/<model>.txt` | the 5 native tasks with the field list (`../heptoolbench_v1_2_2/ablation/`), one answer per deployment | 150 |
| D | `iterative_E/<task_id>/<model>/answer_<k>.txt` | run E (`../heptoolbench_v1_2_2/iterative_E/`): answer k = 1 to 5 of each deployment and task | 468 |

In total there are 1,308 answers. The other 8 answers of run E are not released; `not_released.csv` lists them with the reason.

`<model>` is the deployment name with `:` replaced by `_`, as in the native folder. For example, `deepseek-r1:70b` becomes `deepseek-r1_70b.txt`.

## Which bytes are stored

- **Sets A and B: the file that the scorer read.** The runner (`runners/run_ollama_task.py`) saved the visible output with surrounding whitespace removed and one newline added. Thinking text that the server returned separately is not part of it.
  - The SHA-256 of each set A file equals `response_sha256` in `../heptoolbench_v1_2_2/symmetric/symmetric_records.csv`.
  - Each answer is the one from the source run named in `../heptoolbench_v1_2_2/data/HEPToolBench_v1_2_2_42deployments_31tasks.csv` (`source_run_id`; also the `source` column of `manifest.csv`).
- **Set C: the text that the model returned.** Its SHA-256 is `response_raw_sha256` in `../heptoolbench_v1_2_2/ablation/ablation_records.csv`. The scored file is this text with surrounding whitespace removed and one newline added; its SHA-256 is `artifact_sha256` there.
- **Set D: the text of answer k.** Its SHA-256 is `response_sha256` in `../heptoolbench_v1_2_2/iterative_E/records_E.csv`. Rows marked `infra_fail` have no answer.
  - The official view scores the text with surrounding whitespace removed and one newline added.
  - The tolerant view scores `extract_native()` of the text, whose SHA-256 is `artifact_sha256`.

## Prompts

- **Sets A and B:** `prompt.txt` in each task folder is the exact prompt that was sent. It is built by `build_prompt()` in `runners/run_ollama_task.py`, and its SHA-256 equals the prompt hash recorded for each of the 30 deployments.
- **Set C:** the prompt is already public, as `../heptoolbench_v1_2_2/ablation/prompts/<task_id>_fieldlist_sent_prompt.txt`. Its SHA-256 is `prompt_sha256` in `ablation_records.csv`.
- **Set D:**
  - The first message is already public, as `../heptoolbench_v1_2_2/iterative_E/frozen/prompts/<task_id>_first_turn.txt`. It is identical to the message sent to each deployment.
  - Answers 2 to 5 came after a feedback message built from `frozen/feedback_template.txt`. That message holds the end of the MadGraph output for the previous answer. It contains MadGraph logs and is not released.
  - Some later answers repeat lines of that MadGraph output.

## Score the answers again

From the top folder of a clone:

```
python3 -B local_llm_benchmark/results/heptoolbench_v1_2_4_local_responses/rescore_public_responses.py
```

The script needs Python 3.10 or newer and the standard library only. With the default of 8 parallel scorer calls it takes about a minute on an 8-core machine. It writes nothing into the repository.

**What the script does:**
- It checks every file against `manifest.csv` and the native folder's `manifest.csv`.
- It scores each answer with the public entry point `runners/evaluate_submission.py`.
- It compares the score, the pass and the failure modes with the published rows:

| Answers | Compared with |
|---|---|
| sets A and B | the main CSV |
| set A, also | the official view of `symmetric_records.csv` |
| set C | the official and tolerant field-list columns of `ablation_records.csv` |
| set D | the official and tolerant columns of `records_E.csv` |
| the 240 native answers | the main CSV, and the official and tolerant views of `symmetric_records.csv` |

- It also prints these totals:
  - the five matched structured tasks: **112 passes of 150** for the local deployments;
  - run E, tolerant view: **27 of 145** first answers and **26 of 140** final answers.
- An answer listed in `not_released.csv` counts in these totals with its published value, and the script says how many did.
- It exits with status 1 if any value differs, any file is missing or any published row is unaccounted for.

**Known differences in the failure modes of the main CSV:** in 99 rows, the `failure_modes` column of the main CSV does not describe the scored answer. The script requires exactly the listed values for these rows. It fails if any of them differs from the list or no longer occurs.
- All 99 rows are among the 123 local rows whose answer comes from a targeted repair, a full rerun or a full run added to the roster (`source_kind` other than `reviewed_local_base`).
- In the 29 rows from runs added to the roster, the published failure modes are empty.
- In 61 of the 99 rows, the rescored failure modes equal the CSV's `run_failure_modes` column. In the other 38 they differ from it too.
- Scores and passes are not affected.
- `known_differences.csv` lists each row with the published and the rescored failure modes: 64 in set A, 13 in set B and 22 native answers.

## Files

| File | Contents |
|---|---|
| `manifest.csv` | One row per released answer. Columns:<br>- `set`, `task_id`, `model`, `answer`, `file`, `sha256` and `bytes`;<br>- `score`, `passed` and `failure_modes`: the official view, as published (for the 77 set A and B rows in `known_differences.csv`, `failure_modes` is the published value, not that of the scored answer);<br>- `tolerant_score`, `tolerant_passed` and `tolerant_failure_modes`: sets C and D only;<br>- `source`: the run ID for sets A and B, `fieldlist_ablation` for set C and `run_E` for set D. |
| `not_released.csv` | The answers that are left out, with the reason. |
| `known_differences.csv` | The 99 rows whose failure modes in the main CSV are not those of the scored answer. Columns: `set`, `task_id`, `model`, `source_kind`, `source_run_id`, `published_failure_modes` and `rescored_failure_modes`. |
| `rescore_public_responses.py` | The rescoring script. |
| `CHECKSUMS.sha256` | The SHA-256 of every other file in this folder. Run `sha256sum -c CHECKSUMS.sha256` here to check them. |

## Note on the native folder

`../heptoolbench_v1_2_local_native_responses/manifest.csv` and its task READMEs give the v1.2 scores. The scorer corrections of v1.2.2 changed some of these values:

| Value | Native answers changed |
|---|---|
| score | 35 of 240 |
| pass or fail | 3 |
| failure modes | 78 |

`rescore_public_responses.py` compares the native answers with the v1.2.2 values in the main CSV.
