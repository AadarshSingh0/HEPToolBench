#!/usr/bin/env python3
"""Run E shared definitions: paths, frozen inputs, model list, unit layout, S1/S2 evaluation, conditions.

Protocol: RULES_E.md (frozen in FREEZE_E.txt). Imports the A3/A6 code unchanged:
  harness.py (A3 MG harness), scripts/a6_common.py (S2 rule), ../symmetric/extract_native.py.
Layout per unit: raw/runs/<model>/<task>/
  answer_<k>/request_messages.json  messages sent for answer k
  answer_<k>/calls/<tag>/           one directory per completed model call (c1 = first, c2 = ctx retry)
  answer_<k>/response_raw.txt       content of the kept call (what goes back into the history)
  answer_<k>/artifact.txt           extract_native(response) = what MG runs (tolerant view)
  answer_<k>/answer.json            written last: marks the answer complete (kept call, ctx/cpu/infra flags)
  answer_<k>/infra_fail.json        the answer could not be produced (fallback table); the unit stops there
  answer_<k>/mg/                    harness output (+ kept_cards/)
  answer_<k>/feedback_message.txt   next user turn (after an S2 failure, k < 5)
  unit_final.json                   outcome: s2_success | answers_exhausted | infra_fail | not_loaded | digest_mismatch
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

# Paths anchored to this file: local_llm_benchmark/results/heptoolbench_v1_2_2/iterative_E/scripts/e_common.py
E = Path(__file__).resolve().parents[1]  # iterative_E/
PKG = E.parent  # heptoolbench_v1_2_2/
FROZEN = E / "frozen"
RUNS = E / "raw/runs"  # local only: model responses and MadGraph logs are not released
WORK = E / "work"  # local only
I = PKG / "iterative"  # the A3/A6 files
V122 = PKG.parents[1]  # local_llm_benchmark/
for p in (str(V122), str(I), str(I / "scripts"), str(PKG / "symmetric")):
    if p not in sys.path:
        sys.path.insert(0, p)

import a6_common  # noqa: E402  (S2 rule, unchanged)
from extract_native import extract_native  # noqa: E402,F401

TASKS5 = ["mg_basic_001", "mg_basic_002", "mg_basic_003", "mg_runcard_004", "mg_workflow_005"]
MAX_ANSWERS = 5
NUM_CTX = 16384
CTX_RETRY = 32768
CALL_TIMEOUT = 1800  # fallback table: a call longer than 30 min is aborted
PLACEHOLDER = "<last 60 lines of the combined stdout and stderr, at most 4000 characters>"


def sha(b: bytes | str) -> str:
    return hashlib.sha256(b.encode("utf-8") if isinstance(b, str) else b).hexdigest()


def safe(name: str) -> str:
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in name)


def write_atomic(p: Path, data: str | bytes) -> None:
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)
    os.replace(tmp, p)


def write_json(p: Path, obj) -> None:
    write_atomic(p, json.dumps(obj, indent=1, sort_keys=True, default=str) + "\n")


def read_json(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


# ---------------------------------------------------------------- frozen inputs
def check_freeze() -> None:
    """Every line of FREEZE_E.txt (sha256  path) must match; paths are absolute or relative to E."""
    for line in (E / "FREEZE_E.txt").read_text().splitlines():
        if line and not line.startswith("#"):
            h, p = line.split(None, 1)
            q = Path(p.strip())
            q = q if q.is_absolute() else E / q
            assert sha(q.read_bytes()) == h, f"FREEZE_E mismatch: {p}"


def load_frozen() -> dict:
    fb = (FROZEN / "feedback_template.txt").read_text()
    assert fb.count(PLACEHOLDER) == 1
    first = {t: (FROZEN / f"prompts/{t}_first_turn.txt").read_text() for t in TASKS5}
    return {"feedback_template": fb, "first_turn": first}


def load_models() -> list[dict]:
    """Run order (smallest to largest), with canonical digest, model id and think setting."""
    return json.loads((FROZEN / "models_E.json").read_text())["models"]


# ---------------------------------------------------------------- layout
def unit_dir(model: str, task: str) -> Path:
    return RUNS / safe(model) / task


def answer_dir(model: str, task: str, k: int) -> Path:
    return unit_dir(model, task) / f"answer_{k}"


def build_messages(first_turn: str, history: list[tuple[str, str]]) -> list[dict]:
    """A3 conversation: user first turn, then (assistant raw content, user feedback) per earlier answer."""
    msgs = [{"role": "user", "content": first_turn}]
    for resp, fb in history:
        msgs.append({"role": "assistant", "content": resp})
        msgs.append({"role": "user", "content": fb})
    return msgs


# ---------------------------------------------------------------- S1 / S2 per executed answer
def eval_answer(task: str, a: Path) -> dict | None:
    """None if MG has not run. Else s1 (frozen A3 rule = harness mg_success), s2 (RULES_A6 S2) and the
    S2 failure reason: none | error | no_events | degenerate | not_recognized."""
    res = read_json(a / "mg/result.json")
    if res is None:
        return None
    art = (a / "artifact.txt").read_text() if (a / "artifact.txt").exists() else ""
    log = (a / "mg/mg_log.txt").read_text(errors="replace") if (a / "mg/mg_log.txt").exists() else ""
    s2, why = a6_common.s2_eval(task, art, res, log)
    if s2:
        reason = "none"
    elif not res.get("mg_success"):
        reason = "no_events" if res.get("mg_error_category") == "no_events" else "error"
    else:
        reason = why  # degenerate | not_recognized
    return {"s1": bool(res.get("mg_success")), "s2": bool(s2), "s2_failure_reason": reason,
            "mg_error_category": res.get("mg_error_category"), "not_recognized_lines": a6_common.not_recognized_lines(log),
            "degenerate": a6_common.is_degenerate(task, art, res), "result": res}


# ---------------------------------------------------------------- conditions (RULES_E section 6)
def condition_final(evals: dict[int, dict | None], n_answers: int, rule: str, cap: int) -> int | None:
    """Final answer of a condition within one unit's conversation.
    evals: k -> eval_answer(...) for the answers that exist (1..n_answers, consecutive).
    rule 's1' or 's2'; cap = answer cap. Returns k, or None when the unit has no answer at the needed position
    (infra_fail before the condition is decided)."""
    for k in range(1, cap + 1):
        if k > n_answers:
            return None
        ev = evals.get(k)
        if ev is None:
            return None
        if ev[rule]:
            return k
    return cap
