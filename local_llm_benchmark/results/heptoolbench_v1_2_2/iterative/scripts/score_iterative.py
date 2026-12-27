#!/usr/bin/env python3
"""Step A4: score every attempt of Part A in the official and tolerant views.

official = the raw response saved as the canonical runner saves it (response.strip() + newline);
tolerant = the extracted artifact (extract_native).

Writes iterative/iterative_records.csv (scores, flags, hashes and short labels only, no response text) and
work/score_iterative_log.jsonl (local; scorer tracebacks). Scorer: v1.2.2 working copy with C8/C9, called through
runners/evaluate_submission.py exactly as the official evaluation does.
Usage: /usr/bin/python3 -I -B score_iterative.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

I = Path("<HTB_RESTORE>/iterative")
V122 = Path("<HTB_RESTORE>/HEPToolBench_v122/local_llm_benchmark")
ENTRY = V122 / "runners/evaluate_submission.py"
RUNS = I / "runs/A"
MODELS = ["gemma3:4b", "gemma4:26b", "granite4:32b-a9b-h", "llama3.3:70b", "phi4:14b", "qwen2.5-coder:14b",
          "qwen2.5-coder:7b", "qwen3-coder-next:Q4_K_M", "qwen3.5:27b", "qwen3:8b"]
TASKS5 = ["mg_basic_001", "mg_basic_002", "mg_basic_003", "mg_runcard_004", "mg_workflow_005"]
ARTIFACT = {"mg_basic_001": "proc_card.dat", "mg_basic_002": "proc_card.dat", "mg_basic_003": "proc_card.dat",
            "mg_runcard_004": "run_card.dat", "mg_workflow_005": "mg5_script.txt"}

# Pass-critical checks = the scorer's required checks + its hard failure modes (scorer source, v1.2.2 defaults).
REQUIRED = {
    "mg_basic_001": ["correct_process", "ebeam1_6500", "ebeam2_6500", "has_output_dy_ee"],
    "mg_basic_002": ["correct_process", "has_valid_output_directory", "ebeam1_6500", "ebeam2_6500"],
    "mg_basic_003": ["correct_process", "has_output_hj", "ebeam1_6500", "ebeam2_6500", "correct_proton_definition",
                     "correct_jet_definition"],
    "mg_runcard_004": ["nevents_10000", "iseed_42", "ebeam1_6500", "ebeam2_6500", "ptl_20", "etal_2p5"],
    "mg_workflow_005": ["imports_sm", "correct_proton_definition", "correct_process", "has_output", "has_launch",
                        "shower_pythia8", "detector_delphes", "madspin_off", "nevents_10000", "iseed_42",
                        "ebeam1_6500", "ebeam2_6500"],
}
HARD = {
    "mg_basic_001": {"includes_markdown_fence", "invalid_initial_state_pp_compact", "uses_arrow_instead_of_madgraph_gt",
                     "uses_invalid_beamenergies_command", "uses_invalid_beam1_beam2_commands",
                     "uses_non_madgraph_process_assignment", "uses_standalone_process_keyword",
                     "missing_generate_keyword", "punctuation_after_launch", "uses_semicolon_syntax",
                     "includes_explanation_not_file_only", "includes_reasoning_or_chat_tags", "echoes_prompt",
                     "uses_interactive_madgraph_prompt"},
    "mg_basic_002": {"includes_markdown_fence", "uses_arrow_instead_of_madgraph_gt", "uses_invalid_beam1_beam2_commands",
                     "uses_invalid_beamenergies_command", "uses_process_keyword", "missing_generate_keyword",
                     "uses_tbar_instead_of_t_tilde", "uses_words_instead_of_madgraph_antiparticle",
                     "includes_explanation_not_file_only", "includes_reasoning_or_chat_tags", "echoes_prompt"},
    "mg_basic_003": {"includes_markdown_fence", "uses_arrow_instead_of_madgraph_gt", "uses_invalid_beam1_beam2_commands",
                     "uses_invalid_beamenergies_command", "uses_process_keyword", "missing_generate_keyword",
                     "uses_jet_word_instead_of_j", "includes_explanation_not_file_only",
                     "includes_reasoning_or_chat_tags", "echoes_prompt"},
    "mg_runcard_004": {"includes_markdown_fence", "uses_set_commands_instead_of_run_card_assignments",
                       "includes_process_card_commands", "includes_explanation_not_file_only",
                       "no_parseable_run_card_assignments"},
    "mg_workflow_005": {"includes_markdown_fence", "includes_explanation_not_file_only",
                        "includes_reasoning_or_chat_tags", "echoes_prompt", "missing_or_wrong_process",
                        "wrong_or_missing_shower", "wrong_or_missing_detector", "wrong_or_missing_madspin",
                        "wrong_or_missing_ebeam1", "wrong_or_missing_ebeam2", "missing_generate_keyword",
                        "uses_tbar_instead_of_t_tilde", "uses_arrow_instead_of_madgraph_gt", "uses_process_keyword"},
}

COLUMNS = [
    "model", "task", "attempt", "is_final_attempt", "unit_outcome", "attempts_used",
    "mg_success", "mg_error_category", "mg_exit_code", "mg_timed_out", "mg_events_required", "mg_events_file_exists",
    "mg_n_error_hits", "mg_runtime_s", "mg_rc_lines_applied", "mg_rc_lines_ignored", "mg_outside_output",
    "official_score", "official_passed", "official_failure_modes", "official_failed_pass_critical",
    "official_scorer_exception",
    "tolerant_score", "tolerant_passed", "tolerant_failure_modes", "tolerant_failed_pass_critical",
    "tolerant_scorer_exception",
    "pass_critical_consistent", "silent_failure_tolerant",
    "prompt_eval_count", "eval_count", "done_reason", "length_stop", "call_runtime_s", "total_duration_s",
    "thinking_chars", "n_messages_sent", "infra_retries", "digest_matches_canonical", "host",
    "response_chars", "response_sha256", "artifact_chars", "artifact_sha256",
]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def safe(name: str) -> str:
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in name)


def score(task: str, data: bytes) -> dict:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    with tempfile.TemporaryDirectory(prefix="htb_it_") as tmp:
        sub = Path(tmp) / "submission" / ARTIFACT[task]
        sub.parent.mkdir()
        sub.write_bytes(data)
        try:
            proc = subprocess.run([sys.executable, "-B", str(ENTRY), "--task", task, "--submission", str(sub)],
                                  cwd=tmp, env=env, capture_output=True, text=True, timeout=300)
        except Exception as exc:  # noqa: BLE001
            return {"exception": f"{type(exc).__name__}: {exc}"}
    if proc.returncode != 0:
        return {"exception": f"returncode {proc.returncode}", "stderr": proc.stderr[-4000:]}
    try:
        res = json.loads(proc.stdout)
        float(res["score"]), bool(res["passed"]), dict(res["checks"]), list(res["failure_modes"])
    except Exception as exc:  # noqa: BLE001
        return {"exception": f"unparseable scorer output: {exc}", "stdout": proc.stdout[-4000:]}
    return res


def view(task: str, data: bytes, logf, key: str) -> dict:
    res = score(task, data)
    if "exception" in res:
        logf.write(json.dumps({"key": key, **res}) + "\n")
        return {"score": 0.0, "passed": False, "failure_modes": "scorer_exception", "failed_pc": "",
                "exception": True, "consistent": None}
    checks, fm = res["checks"], list(res["failure_modes"])
    failed = [c for c in REQUIRED[task] if not checks.get(c, False)] + sorted(HARD[task].intersection(fm))
    consistent = (not failed) == bool(res["passed"])
    if not consistent:
        logf.write(json.dumps({"key": key, "inconsistent_pass_critical": failed, "passed": res["passed"]}) + "\n")
    return {"score": float(res["score"]), "passed": bool(res["passed"]), "failure_modes": "|".join(fm),
            "failed_pc": "|".join(failed), "exception": False, "consistent": consistent}


def main() -> None:
    rows = []
    logp = I / "work/score_iterative_log.jsonl"
    with open(logp, "w") as logf:
        for m in MODELS:
            for t in TASKS5:
                ud = RUNS / safe(m) / t
                fin = json.loads((ud / "unit_final.json").read_text()) if (ud / "unit_final.json").exists() else None
                outcome = fin["outcome"] if fin else (
                    "not_run_infrastructure" if (ud / "infra_pending.json").exists() else "incomplete")
                ks = sorted(int(p.name.split("_")[1]) for p in ud.glob("attempt_*")
                            if (p / "call_metadata.json").exists()) if ud.exists() else []
                if not ks:
                    rows.append({"model": m, "task": t, "attempt": 0, "unit_outcome": outcome, "attempts_used": 0})
                    continue
                for k in ks:
                    a = ud / f"attempt_{k}"
                    raw = (a / "response_raw.txt").read_bytes()
                    art = (a / "artifact.txt").read_bytes()
                    md = json.loads((a / "call_metadata.json").read_text())
                    resp = md.get("response") or {}
                    mg = json.loads((a / "mg/result.json").read_text()) if (a / "mg/result.json").exists() else {}
                    saved = (raw.decode("utf-8").strip() + "\n").encode("utf-8")  # canonical save rule
                    off = view(t, saved, logf, f"{m}|{t}|{k}|official")
                    tol = view(t, art, logf, f"{m}|{t}|{k}|tolerant")
                    td = resp.get("total_duration")
                    rows.append({
                        "model": m, "task": t, "attempt": k, "is_final_attempt": k == max(ks),
                        "unit_outcome": outcome, "attempts_used": max(ks),
                        "mg_success": mg.get("mg_success", ""), "mg_error_category": mg.get("mg_error_category", "not_run"),
                        "mg_exit_code": mg.get("exit_code", ""), "mg_timed_out": mg.get("timed_out", ""),
                        "mg_events_required": mg.get("events_required", ""),
                        "mg_events_file_exists": mg.get("events_file_exists", ""),
                        "mg_n_error_hits": mg.get("n_error_hits", ""), "mg_runtime_s": mg.get("runtime_s", ""),
                        "mg_rc_lines_applied": sum(a.get("action") in ("replaced", "appended")
                                                   for a in mg.get("run_card_actions") or []) if t == "mg_runcard_004" else "",
                        "mg_rc_lines_ignored": sum(a.get("action", "").startswith("ignored")
                                                   for a in mg.get("run_card_actions") or []) if t == "mg_runcard_004" else "",
                        "mg_outside_output": bool(mg.get("outside_outputs")),
                        "official_score": off["score"], "official_passed": off["passed"],
                        "official_failure_modes": off["failure_modes"], "official_failed_pass_critical": off["failed_pc"],
                        "official_scorer_exception": off["exception"],
                        "tolerant_score": tol["score"], "tolerant_passed": tol["passed"],
                        "tolerant_failure_modes": tol["failure_modes"], "tolerant_failed_pass_critical": tol["failed_pc"],
                        "tolerant_scorer_exception": tol["exception"],
                        "pass_critical_consistent": off["consistent"] is not False and tol["consistent"] is not False,
                        "silent_failure_tolerant": bool(mg.get("mg_success")) and not tol["passed"],
                        "prompt_eval_count": resp.get("prompt_eval_count", ""), "eval_count": resp.get("eval_count", ""),
                        "done_reason": resp.get("done_reason", ""), "length_stop": resp.get("done_reason") == "length",
                        "call_runtime_s": md.get("wall_time_seconds", ""),
                        "total_duration_s": round(td / 1e9, 3) if isinstance(td, (int, float)) else "",
                        "thinking_chars": resp.get("thinking_chars", 0),
                        "n_messages_sent": len((md.get("request") or {}).get("messages") or []),
                        "infra_retries": md.get("infra_retries", 0),
                        "digest_matches_canonical": md.get("digest_matches_canonical", ""), "host": md.get("host", ""),
                        "response_chars": len(raw.decode("utf-8")), "response_sha256": sha(raw),
                        "artifact_chars": len(art.decode("utf-8")), "artifact_sha256": sha(art),
                    })
    out = (I / "iterative_records.csv").resolve()  # D7: symlink to the volume; tmp file goes next to the target
    tmp = out.with_name(out.name + ".tmp")
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, restval="")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, out)
    n_inc = sum(1 for r in rows if r.get("pass_critical_consistent") is False)
    n_exc = sum(1 for r in rows if r.get("official_scorer_exception") or r.get("tolerant_scorer_exception"))
    print(f"A4: {len(rows)} rows -> {out}; pass-critical inconsistencies {n_inc}; scorer exceptions {n_exc}")


if __name__ == "__main__":
    main()
