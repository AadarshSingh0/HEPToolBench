# Symmetric extraction rule for the HEPToolBench matched pairs

Frozen before any model response was read for this analysis. Hashes and the time are in `FREEZE.txt`.

## Why

Official scoring is asymmetric.
- **Native** responses (MadGraph card or command text) are scored verbatim. A Markdown fence or a `<think>` block is a formatting
  hard failure in the native scorers.
- **Structured** responses (JSON) are first recovered by the scorer. JSON is taken from a fence, or from surrounding text.

The rule below scores both sides of each matched pair under one common convention, in two ways: both sides verbatim, or both sides
tolerant of wrappers.

## What a "response" is

The response is the exact file the official scorer read for that record, taken from the restored archive through
`response_index_v121.csv` and `index_details_v121.jsonl`.
- **Local deployments:** the Ollama `response` text as saved by the runner: `stdout.strip() + "\n"`.
- **API deployments:** the provider's visible message text, saved as `answer.txt`. The API runners already drop
  provider-separated reasoning blocks (`thinking` / `reasoning` content blocks) before saving. Think removal can therefore only
  act on text the model wrote inline.

The scorers are the v1.2.2 scorers in `HEPToolBench_v122`, branch `v1.2.2-contract-corrections`, unchanged. They are run
through `local_llm_benchmark/runners/evaluate_submission.py --task <id> --submission <file>`. The file has the task's
artifact name (`proc_card.dat`, `run_card.dat`, `mg5_script.txt`, `params.json`, ...) and sits in a fresh temporary directory.

## The three views

All three use the same matched units, the same scorers and the same aggregation.

| view | native side | structured side |
|---|---|---|
| OFFICIAL | official v1.2.2 result (verbatim file) | official v1.2.2 result (scorer recovers JSON from fences and surrounding text) |
| VERBATIM | official v1.2.2 result (verbatim file) | score = the scorer's own score; **pass = `passed` AND `strict_passed`** |
| TOLERANT | native scorer applied to `extract_native(response)` | official v1.2.2 result |

**`strict_passed`.** This is the structured scorer's own strict flag. In the five matched structured scorers it is
`passed and strict_json_only`, and `strict_json_only` is True only when `json.loads(raw.strip())` succeeds with no fence and
no surrounding text. The other fifteen structured main-suite scorers use the same idea with small local differences, for
example ANSI/terminal control characters removed first. They are used as they are and described in the report.

**Verbatim view.** Both sides must be clean files as written. Only the structured pass changes relative to official; the
structured score stays the scorer's score. So the verbatim view's mean-score statistics equal the official ones by
construction, and only pass counts and pass-fraction statistics differ.

**Tolerant view.** Both sides may be wrapped. Native responses get the cleanup below, then the unchanged native scorer.
Structured responses keep their official result.

**The asymmetry this rule does not remove.** In the tolerant view, a structured response can still pass when its JSON
sits inside unfenced prose: the scorer cuts the JSON object out of the surrounding text. **Recovering a card from unfenced
surrounding prose has no native counterpart in this rule.** `extract_native` never deletes prose lines that are not inside a
fence, and never rewrites commands. The tolerant view is therefore symmetric for fences and inline reasoning only, not for
free prose around the answer. The report counts how many tolerant-view native failures still contain prose lines.

## The cleanup `extract_native` (file `extract_native.py`)

Applied in this order:

**(a) Think removal.**
- Every complete `<think>...</think>` block is removed: the shortest match, across lines, with the tags matched
  case-insensitively as the native scorers do.
- If the remaining text then begins, after optional whitespace, with a `<think>` tag that has no `</think>` after it, the text
  is removed from that tag up to the start of the first fence-opening line after it, or to the end of the text.

**(b) Fence extraction.** If the remaining text contains a fenced block, only the content of the first fenced block is kept,
whatever its language tag. Otherwise the text is unchanged.

**(c) Trim.** Leading and trailing whitespace is stripped, and the text ends with exactly one newline.

**Nothing else changes.** Each of the following is left as it is and counted in the report, without widening the rule:
- unfenced prose lines;
- wrong or non-MadGraph commands;
- a stray `</think>` with no opening tag;
- an unterminated `<think>` that is not at the start;
- `<thinking>` or other tags;
- chat-template tokens such as `<|im_start|>`;
- tilde (`~~~`) fences;
- a one-line ```` ```...``` ```` span, which is inline code in CommonMark, not a fence;
- a fence-opening line that is never closed.

**Fences** (backtick fences, CommonMark style):
- **Opening line:** optional spaces or tabs, three or more backticks, then an info string (the language tag) with no
  backtick. The info string is discarded, so anything written on the opening line after the backticks is lost.
- **Closing line:** a later line made only of at least as many backticks, with optional surrounding spaces or tabs.
- **Fenced block:** an opening line with its first closing line. Its content is the lines strictly between them.
- **Edge cases:** the first fenced block is used even when it is empty or is not the card; an empty block gives the file
  `"\n"`. An unclosed opening line forms no block, so (b) leaves the text unchanged.

Lines split on `\r\n`, `\r` or `\n`; output uses `\n`.

## Matched units (Steps 2–3)

The five pairs are: mg_basic_001/mg_structured_001, mg_basic_002/mg_structured_002, mg_basic_003/mg_structured_003,
mg_runcard_004/mg_runcard_structured_004, and mg_workflow_005/mg_workflow_structured_005. All 42 deployments are included,
which gives 210 units.

Sarvam-105B has no archived response for mg_basic_002 or mg_runcard_004. Those two pairs are dropped for Sarvam on both
sides, leaving **208 matched units**. Sarvam contributes 3 units, every other deployment 5. All three views are reported on
these 208 units.

## Statistics (fixed before any data)

**Per deployment and view:**
- the native pass fraction (passes/units) and structured pass fraction;
- the native mean score and structured mean score over that deployment's matched units;
- the matched difference, structured minus native.

Differences are computed exactly, with `fractions.Fraction` and scores read from their decimal strings, so equal differences
compare equal.

**Wilcoxon signed-rank, one-sided (structured > native), on the 42 deployment-level differences**, separately for pass
fractions and mean scores:
- **Zero differences** are dropped (Wilcoxon's convention, `zero_method="wilcox"`, the scipy and paper default). Their number
  is reported.
- **Primary p:** `scipy.stats.wilcoxon(nonzero_differences, alternative="greater", method="exact")` on the non-zero
  differences. Zeros must be removed first, because scipy 1.14.1 silently switches to the normal approximation when
  `method="exact"` receives zero differences.
- **Ties:** scipy's exact table assumes untied ranks. An exact sign-flip p-value is also reported. It is conditional on the
  observed midranks and computed by dynamic programming over all 2^n sign assignments, using doubled midranks. The normal
  approximation with tie correction is reported too.
- **Validation:** the exact sign-flip p must reproduce 14/2^42 on the paper's 210-unit official mean scores.

**Family level.** The same test runs on 12 families, using the grouping of the paper's family-level analysis
(`statistics/family_level_wilcoxon_RECONSTRUCTED.json`). Each family's value is the mean over its deployments of the
deployment-level value.

**Breakdowns:**
- per pair: 5 rows;
- size class: disclosed <50B, disclosed >=50B, undisclosed, from `build.py`'s `leaderboard()` metadata;
- route: local vs API.

**Improvement:** the number of deployments whose matched structured value is above, equal to, or below the native value is
reported for mean score and for pass fraction.

## Diagnostics (file `diagnostics.py`, descriptive only)

**Per native record:**
- which steps changed the text: think removed (complete or unterminated), fence extracted, trim only, none;
- whether the response contains unfenced prose, i.e. prose lines outside complete fenced blocks after think removal;
- whether the cleaned text still contains prose.

The line grammar is in `diagnostics.py`. It errs towards not calling a line prose.

**Rescues:** an official native failure that passes in the tolerant view. Each rescue is attributed to the steps that changed
its text: think only, fence only, or both. For "both", the report also gives whether a think-only cleanup (steps a and c) or a fence-only
cleanup (steps b and c, applied to the original text) would have been enough. These sub-cleanups use the frozen functions
`remove_think`, `extract_fence` and `trim`, and are descriptive only.

**Structured passes that fail the strict rule** are classified from the scorer's own failure modes:
- fence: `includes_markdown_fence`;
- surrounding text: `includes_explanation_not_json_only`;
- otherwise: other.

## Steps 4–5

**Step 4.** The tolerant view is applied to all 8 native main-suite tasks (mg_basic_001–003, mg_debug_001–003, mg_runcard_004,
mg_workflow_005). The strict pass rule is applied to all 20 structured main-suite tasks. Each is compared with official
results on the same records. Records without an archived response are excluded from both columns.

**Step 5.** The 100-generation qwen2.5-coder:7b top-pair probe is scored with the mg_basic_002 scorer, verbatim (official
v1.2.2) and with `extract_native`. The probe's own prompt differs from mg_basic_002's. This is stated in the report.
