#!/usr/bin/env python3
"""A6 shared definitions: the stricter success rule S2 (RULES_A6.md) and the unit layout.

S2 = the frozen Part A success rule (harness.py: exit 0, no ERROR_PATTERNS line, events file if `launch`)
     AND not degenerate AND no log line matching NOT_RECOGNIZED.
Original attempts live in runs/A (never modified); A6 writes only under runs/A6.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

I = Path("<HTB_RESTORE>/iterative")
RUNS_A = I / "runs/A"
RUNS_A6 = I / "runs/A6"
MODELS = ["gemma3:4b", "gemma4:26b", "granite4:32b-a9b-h", "llama3.3:70b", "phi4:14b", "qwen2.5-coder:14b",
          "qwen2.5-coder:7b", "qwen3-coder-next:Q4_K_M", "qwen3.5:27b", "qwen3:8b"]
TASKS5 = ["mg_basic_001", "mg_basic_002", "mg_basic_003", "mg_runcard_004", "mg_workflow_005"]
MAX_ATTEMPTS = 3

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
# MG's skipped-command message, both forms seen in MG 3.5.12 logs:
#   Command "<line>" not recognized, please try again
#   Command <word> not recognized. Did you mean '<suggestion>'?. Please try again
NOT_RECOGNIZED = re.compile(r"Command .+ not recognized")
# Same "MadGraph command" definition as the A5 degenerate count (report_iterative.py MG_CMD).
MG_CMD = re.compile(r"^\s*(import|define|generate|add|output|launch|set|shower|detector|madspin|analysis|done|0)\b")


def safe(name: str) -> str:
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in name)


def rc_lines_applied(result: dict) -> int:
    return sum(a.get("action") in ("replaced", "appended") for a in result.get("run_card_actions") or [])


def is_degenerate(task: str, artifact: str, result: dict) -> bool:
    if task == "mg_runcard_004":
        return rc_lines_applied(result) == 0
    return not any(MG_CMD.match(ln) for ln in artifact.splitlines())


def not_recognized_lines(log_text: str) -> int:
    return sum(1 for ln in ANSI.sub("", log_text).splitlines() if NOT_RECOGNIZED.search(ln))


def s2_eval(task: str, artifact: str, result: dict | None, log_text: str) -> tuple[bool, str]:
    """(s2_success, s2_reason). s2_reason names the S2-only condition that turns a frozen-rule success into an
    S2 failure: 'degenerate' (checked first) or 'not_recognized'; 'none' otherwise (S2 success, or a failure
    already under the frozen rule)."""
    if not result or not result.get("mg_success"):
        return False, "none"
    if is_degenerate(task, artifact, result):
        return False, "degenerate"
    if not_recognized_lines(log_text):
        return False, "not_recognized"
    return True, "none"


def attempt_dir(model: str, task: str, k: int, final_a: int) -> Path:
    """Attempts up to the original final attempt are the stored Part A attempts; later ones are A6 attempts."""
    base = RUNS_A if k <= final_a else RUNS_A6
    return base / safe(model) / task / f"attempt_{k}"


def eval_attempt(model: str, task: str, k: int, final_a: int) -> tuple[bool, str, dict | None]:
    a = attempt_dir(model, task, k, final_a)
    rp = a / "mg/result.json"
    if not rp.exists():
        return False, "none", None
    res = json.loads(rp.read_text())
    art = (a / "artifact.txt").read_text() if (a / "artifact.txt").exists() else ""
    log = (a / "mg/mg_log.txt").read_text(errors="replace") if (a / "mg/mg_log.txt").exists() else ""
    ok, why = s2_eval(task, art, res, log)
    return ok, why, res


def original_final(model: str, task: str) -> dict:
    return json.loads((RUNS_A / safe(model) / task / "unit_final.json").read_text())
