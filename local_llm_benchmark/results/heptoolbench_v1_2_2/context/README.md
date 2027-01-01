# Context-window sensitivity (B1 audit and B2 rerun)

Counts, scores and labels only; no model response is included in this folder. The 124 answers of the B2 rerun are in `../../heptoolbench_v1_2_5_responses/context_rerun/` (added in v1.2.5).

## B1: context audit (`context_audit.csv`)

For every local main-suite record (30 deployments x 31 tasks, 930 records) and every stability record (10 models x 31 tasks x 5 repeats, 1,550 records), this file gives the `num_ctx` actually sent, `done_reason`, `prompt_eval_count`, `eval_count`, their sum as a fraction of `num_ctx`, and flags for `length` stops and for records above 90% of the window. `metadata_path` and `metadata_sha256` identify the stored Ollama metadata file in the authors' archive; the archive itself is not part of the release.

Result: no main-suite record stopped on `length`. Four deployments had records above 90% of `num_ctx`: gemma4:12b (4), gemma4:26b (2), phi4-reasoning:plus (24) and qwen3-next:80b (4).

## B2: rerun at num_ctx 32768 (`b2_context_rerun_records.csv`)

Those four deployments ran the full 31-task main suite once more at `num_ctx` 32768. Everything else was canonical: the same Ollama model digests (checked before each call), prompts, generation settings and v1.2.2 scorers. One row per task, 124 rows. The columns are the deployment, the task, the window sent and the canonical window, digest and HTTP checks, `done_reason`, token counts, the context fraction, the v1.2.2 score, the pass flag and the failure-mode labels, plus the sha256 of the response and of the scored artifact.

| deployment | tasks | passes, canonical | passes, 32768 | mean score, canonical | mean score, 32768 | length stops, 32768 | records > 90%, canonical | records > 90%, 32768 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| gemma4:12b | 31 | 20 | 21 | 0.799 | 0.805 | 0 | 4 | 0 |
| gemma4:26b | 31 | 23 | 22 | 0.839 | 0.820 | 0 | 2 | 0 |
| phi4-reasoning:plus | 31 | 5 | 6 | 0.324 | 0.355 | 0 | 24 | 0 |
| qwen3-next:80b | 31 | 25 | 21 | 0.891 | 0.855 | 0 | 4 | 0 |

Canonical values come from `../data/HEPToolBench_v1_2_2_42deployments_31tasks.csv` (passes and means) and `context_audit.csv` (records above 90%). With the larger window no record exceeds 90% of the window and none stops on `length`. Records that were neither length-stopped nor above 90% of the window originally cannot have been affected by truncation. Changes in those records reflect sampling nondeterminism: no seed is sent, and the window differs. Records that were above 90% originally can be compared row by row in the two CSVs.
