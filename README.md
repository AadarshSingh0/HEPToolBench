# HEPToolBench

HEPToolBench is a deterministic benchmark for evaluating language models on
high-energy-physics software workflows.

The repository contains the frozen HEPToolBench v1.2 task suite, model runners,
artifact-based validators, deterministic scorers, result-analysis utilities,
and reproducibility metadata used for the benchmark paper.

HEPToolBench is the benchmark repository only. The companion agent software is
maintained separately in the `HEPLocalAgent` repository.

## Main features

- 31 benchmark tasks covering MadGraph, Pythia8, Delphes, structured debugging,
  artifact inspection, scans, plotting, and reproducibility checks.
- Deterministic scoring without an LLM judge.
- Freeform and schema-described response formats.
- Local Ollama runners and provider/API runners.
- Per-task partial scores and strict binary pass indicators.
- Resumable runs with separate output directories.
- Utilities for producing long-form CSV files, score matrices, summaries, and
  paper figures.

## Prerequisites

For local Ollama evaluation you need:

- Git
- Bash
- Python 3.10 or newer
- Ollama installed locally, or access to a remote Ollama server
- At least one Ollama model for local runs

The local runner uses only the Python standard library; no extra pip packages are required.

On Linux, install Ollama with the official installer:

```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen3:8b
ollama list
```

For macOS and Windows, use the official Ollama download page: https://ollama.com/download.

## Quick start

Clone the repository and prepare the benchmark launcher:

```bash
git clone https://github.com/AadarshSingh0/HEPToolBench.git
cd HEPToolBench
chmod +x install.sh run_benchmark.sh
./install.sh
```

Launch the guided benchmark interface:

```bash
./run_benchmark.sh
```

The setup command does not install or start Ollama and does not download model
weights.

## Examples

Run every installed Ollama model on the full 31-task suite:

```bash
./run_benchmark.sh \
  --models all-installed \
  --suite full31 \
  --yes
```

Use a separately hosted Ollama service:

```bash
./run_benchmark.sh \
  --ollama-host http://HOST:11434 \
  --models llama3:8b qwen3:8b \
  --suite full31 \
  --yes
```

Resume an interrupted run:

A resumed run preserves the Ollama serving settings stored in its manifest. Start a new run ID to change serving settings.

```bash
./run_benchmark.sh --resume RUN_ID
```

See:

```text
local_llm_benchmark/docs/RUN_LOCAL_MODELS.md
```

for the complete local-model evaluation guide.

## Output layout

Each benchmark invocation receives a separate run directory. Typical generated
files include:

```text
local_llm_benchmark/runs/<run_id>/individual_scores.csv
local_llm_benchmark/runs/<run_id>/score_matrix.csv
local_llm_benchmark/runs/<run_id>/summary_by_model.csv
local_llm_benchmark/runs/<run_id>/summary_by_task.csv
local_llm_benchmark/results/all_runs_long.csv
```

### Which result file should I open?

- `summary_by_model.csv` — quick overall summary for each evaluated model.
- `individual_scores.csv` — complete task-by-task scores, pass/fail values, repeats, timing, and failure information.
- `score_matrix.csv` — compact matrix of scores across models and tasks.
- `summary_by_task.csv` — aggregate performance for each benchmark task.
- `integrity_audit.json` — verifies whether the run completed cleanly; a valid completed run should report `PASS`.
- `results/all_runs_long.csv` — cumulative long-form results across benchmark runs on that checkout.

For most users, start with `summary_by_model.csv` for the overall result and `individual_scores.csv` for the detailed task-level results.

Existing runs are not overwritten, and interrupted runs can be resumed.

## Repository structure

```text
local_llm_benchmark/
├── tasks/              Task families, prompts, inputs, and deterministic scorers
├── runners/            Ollama and provider-specific model runners
├── scripts/            Evaluation, auditing, and aggregation utilities
├── tests/              Offline transport and generation-setting tests
├── docs/               Usage, suite, and transport documentation
├── submissions/        Runtime model artifacts; normally untracked
├── runs/               Isolated benchmark invocations; ignored by Git
└── results/            Curated public results and generated summaries
```

## Reproducibility and privacy

Generated event files, local model weights, secrets, temporary environments,
runtime caches, and machine-local logs should not be committed.

For the public release, retained historical result metadata has machine-specific
absolute filesystem roots and private network addresses normalized to
repository-relative paths or explicit placeholders. Model responses, scores,
pass/fail values, task identifiers, timestamps, and stability statistics are
not changed by this publication-only normalization.

The curated [local native-response archive](local_llm_benchmark/results/heptoolbench_v1_2_local_native_responses/)
provides the model-facing prompts, raw local outputs, provenance, and checksums.

HEPToolBench v1.2.5 is the current release. It publishes the answers of the 12 hosted deployments, of the ten-model, five-repeat stability runs and of the B2 context rerun in [`heptoolbench_v1_2_5_responses/`](local_llm_benchmark/results/heptoolbench_v1_2_5_responses/), with a script that rescores them with the public scorers and checks the strict view, and it adds `make_common_rule.py` for Fig. 5 and Tables 5, 6 and 11 of the revised paper. The scorers, prompts and results are unchanged (see the [changelog](CHANGELOG.md)). v1.2.4 published the answers of the 30 locally served deployments to the structured tasks, the field-list ablation and run E in [`heptoolbench_v1_2_4_local_responses/`](local_llm_benchmark/results/heptoolbench_v1_2_4_local_responses/) and reworded two figure labels of Paper A. v1.2.3 added run E, the documentation-and-feedback study on 30 local deployments, to the v1.2.2 result package as [`iterative_E/`](local_llm_benchmark/results/heptoolbench_v1_2_2/iterative_E/). The scorers tie every scored check to the prompt or input line that states it (rules A, B and C1 to C9 in the [changelog](CHANGELOG.md)), and the [v1.2.2 result package](local_llm_benchmark/results/heptoolbench_v1_2_2/) provides the rescored 42 x 31 and stability datasets, regenerated Paper A assets, and the scorer-contract audit, symmetric rescoring, field-list ablation, iterative baseline, context-window, taxonomy, statistics and configuration analyses.

HEPToolBench v1.2.1 is the scoring contract used in [arXiv:2608.28232](https://arxiv.org/abs/2608.28232). The [v1.2.1 correction package](local_llm_benchmark/results/heptoolbench_v1_2_1_correction/) provides the corrected 42 x 31 dataset, score-change ledger, recovered Sarvam provenance, regenerated Paper A assets, and validation evidence. The historical v1.2 tag and artifacts remain available for reproducibility.

## Companion software

The deterministic local workflow agent described in the companion paper is
distributed separately as `HEPLocalAgent`.

## Ollama generation controls

HEPToolBench sends local-model requests directly to Ollama through the
non-streaming HTTP `/api/generate` endpoint. It does not capture model
generations from `ollama run`.

For a newly installed Ollama model, the normal command is:

```bash
./run_benchmark.sh \
  --models MODEL_NAME \
  --suite full31 \
  --yes
```

The default serving configuration is:

- `num_ctx = 4096`
- `think = auto`
- `temperature = auto`
- `seed = auto`
- `num_predict = auto`

Here, `auto` means HEPToolBench does not override the corresponding
Ollama/model default. The 4096-token context window is the explicit
HEPToolBench default and can be changed by the user.

Advanced users can override the serving configuration:

```bash
./run_benchmark.sh \
  --models MODEL_NAME \
  --suite full31 \
  --num-ctx 8192 \
  --think false \
  --temperature 0.2 \
  --seed 7 \
  --num-predict 2048 \
  --yes
```

Available controls are:

- `--num-ctx N`: context window.
- `--think VALUE`: `auto`, `true`, `false`, `low`, `medium`, `high`, or `max`.
- `--temperature VALUE`: sampling temperature.
- `--seed VALUE`: integer random seed.
- `--num-predict VALUE`: maximum generation-token budget.

The selected serving configuration is stored in `run_manifest.json` under
`ollama_generation_settings`. Each attempt also stores the exact HTTP request
and response metadata in `ollama_http_metadata.json`.

If generation ends because of length, try increasing `--num-ctx` or
`--num-predict`. If reasoning consumes the response budget, try
`--think false` when supported. Reduce `--num-ctx` for memory pressure,
and consider a lower `--temperature` or an explicit `--seed` when
investigating unstable output.

Generation settings affect model behavior, so non-default serving settings
should be reported when benchmark scores are published or compared.
