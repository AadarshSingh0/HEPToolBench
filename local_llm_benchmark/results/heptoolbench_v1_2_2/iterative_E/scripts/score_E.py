#!/usr/bin/env python3
"""Run E, step E3a: score every answer in the official and tolerant views and write records_E.csv.

One row per answer (and one row with answer 0 for a unit that was never run). Scores, flags, hashes and short
labels only, never response text. Scorer: v1.2.2 native scorers via runners/evaluate_submission.py, through the
A3 functions score_iterative.view (official = response.strip() + newline; tolerant = extracted artifact).
Local log of scorer problems: work/score_E_log.jsonl.
Usage: /usr/bin/python3 -I -B score_E.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e_common as ec  # noqa: E402
import score_iterative as si  # noqa: E402  (A3 scoring functions, unchanged)
# Released copy: the packaged score_iterative.py holds a placeholder path, so point it at this package's scorer entry
si.ENTRY = ec.V122 / "runners/evaluate_submission.py"

OUT = ec.E / "records_E.csv"
COLUMNS = [
    "order", "model", "task", "answer", "unit_outcome", "unit_final_answer", "answers_in_unit",
    "final_D", "final_S1cap3", "final_S2cap3", "final_S2cap5",
    "response_sha256", "artifact_sha256", "response_chars", "artifact_chars",
    "tolerant_score", "tolerant_passed", "tolerant_failed_pass_critical", "tolerant_failure_modes",
    "official_score", "official_passed", "official_failed_pass_critical", "official_failure_modes",
    "scorer_exception", "pass_critical_consistent",
    "mg_executed", "s1_success", "s2_success", "s2_failure_reason", "mg_error_category", "mg_exit_code",
    "mg_timed_out", "mg_events_required", "mg_events_file_exists", "mg_not_recognized_lines", "degenerate",
    "mg_runtime_s", "mg_rc_lines_applied", "mg_conf_restored_after",
    "ctx_retry", "ctx_retry_reason", "ctx_retry_failed", "ctx_still_hit", "num_ctx",
    "cpu_fallback", "infra_fail", "infra_reason", "n_timeouts", "n_http500", "n_transport_retries",
    "prompt_eval_count", "eval_count", "done_reason", "thinking_chars", "call_wall_s", "total_duration_s",
    "n_messages_sent", "digest_matches_canonical", "host",
]


def b(x) -> str:
    return "" if x is None else str(bool(x))


def main() -> None:
    if not ec.RUNS.is_dir():  # released copy: never overwrite the shipped records_E.csv
        sys.exit(f"{ec.RUNS} not found: score_E.py needs the model responses and MadGraph logs, which are not released")
    models = ec.load_models()
    logf = open(ec.WORK / "score_E_log.jsonl", "w")
    guard = [json.loads(ln) for ln in open(ec.WORK / "mg5_configuration_guard.jsonl")] \
        if (ec.WORK / "mg5_configuration_guard.jsonl").exists() else []
    rows = []
    for m in models:
        for t in ec.TASKS5:
            ud = ec.unit_dir(m["deployment"], t)
            fin = ec.read_json(ud / "unit_final.json") or {}
            ks = sorted(int(p.name.split("_")[1]) for p in ud.glob("answer_*")
                        if (p / "answer.json").exists() or (p / "infra_fail.json").exists()) if ud.exists() else []
            base = {"order": m["order"], "model": m["deployment"], "task": t,
                    "unit_outcome": fin.get("outcome", "incomplete"), "unit_final_answer": fin.get("final_answer"),
                    "host": "host B"}
            done = [k for k in ks if (ud / f"answer_{k}/answer.json").exists()]
            evals = {k: ec.eval_answer(t, ud / f"answer_{k}") for k in done}
            n = len(done)
            fin_k = {"D": ec.condition_final(evals, n, "s2", 1), "S1cap3": ec.condition_final(evals, n, "s1", 3),
                     "S2cap3": ec.condition_final(evals, n, "s2", 3), "S2cap5": ec.condition_final(evals, n, "s2", 5)}
            if fin.get("outcome") in ("infra_fail", "not_loaded", "digest_mismatch"):
                fin_k["S2cap5"] = None
            if not ks:
                rows.append({**base, "answer": 0, "answers_in_unit": 0})
                continue
            for k in ks:
                a = ud / f"answer_{k}"
                row = {**base, "answer": k, "answers_in_unit": n}
                for c, v in fin_k.items():
                    row[f"final_{c}"] = b(v == k) if v is not None else ""
                if (a / "infra_fail.json").exists():
                    f = json.loads((a / "infra_fail.json").read_text())
                    row.update(infra_fail=1, infra_reason=f["reason"])
                    rows.append(row)
                    continue
                ans = json.loads((a / "answer.json").read_text())
                raw = (a / "response_raw.txt").read_bytes()
                art = (a / "artifact.txt").read_bytes()
                key = f"{m['deployment']}|{t}|{k}"
                off = si.view(t, (raw.decode("utf-8").strip() + "\n").encode("utf-8"), logf, key + "|official")
                tol = si.view(t, art, logf, key + "|tolerant")
                ev = evals[k]
                res = (ev or {}).get("result") or {}
                restored = [g for g in guard if g.get("after") == f"{m['deployment']} {t} answer {k}"]
                row.update(
                    response_sha256=ans["response_sha256"], artifact_sha256=ans["artifact_sha256"],
                    response_chars=len(raw.decode("utf-8")), artifact_chars=len(art.decode("utf-8")),
                    tolerant_score=tol["score"], tolerant_passed=tol["passed"], tolerant_failed_pass_critical=tol["failed_pc"],
                    tolerant_failure_modes=tol["failure_modes"],
                    official_score=off["score"], official_passed=off["passed"], official_failed_pass_critical=off["failed_pc"],
                    official_failure_modes=off["failure_modes"],
                    scorer_exception=b(off["exception"] or tol["exception"]),
                    pass_critical_consistent=b(off["consistent"] is not False and tol["consistent"] is not False),
                    mg_executed=b(ev is not None),
                    s1_success=b(ev["s1"]) if ev else "", s2_success=b(ev["s2"]) if ev else "",
                    s2_failure_reason=ev["s2_failure_reason"] if ev else "",
                    mg_error_category=res.get("mg_error_category", ""), mg_exit_code=res.get("exit_code", ""),
                    mg_timed_out=b(res.get("timed_out")) if res else "", mg_events_required=b(res.get("events_required")) if res else "",
                    mg_events_file_exists=b(res.get("events_file_exists")) if res else "",
                    mg_not_recognized_lines=ev["not_recognized_lines"] if ev else "", degenerate=b(ev["degenerate"]) if ev else "",
                    mg_runtime_s=res.get("runtime_s", ""),
                    mg_rc_lines_applied=ec.a6_common.rc_lines_applied(res) if t == "mg_runcard_004" and res else "",
                    mg_conf_restored_after=len(restored),
                    ctx_retry=ans["ctx_retry"], ctx_retry_reason=ans["ctx_retry_reason"],
                    ctx_retry_failed=ans["ctx_retry_failed"] or "", ctx_still_hit=ans["ctx_still_hit"], num_ctx=ans["num_ctx"],
                    cpu_fallback=ans["cpu_fallback"], infra_fail=0, infra_reason="",
                    n_timeouts=ans["n_timeouts"], n_http500=ans["n_http500"], n_transport_retries=ans["n_transport_retries"],
                    prompt_eval_count=ans["prompt_eval_count"], eval_count=ans["eval_count"], done_reason=ans["done_reason"],
                    thinking_chars=ans["thinking_chars"], call_wall_s=ans["wall_time_seconds"],
                    total_duration_s=round(ans["total_duration_s"], 3), n_messages_sent=ans["n_messages_sent"],
                    digest_matches_canonical=b(ans["digest_matches_canonical"]))
                rows.append(row)
    with open(OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, extrasaction="raise")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLUMNS})
    print(f"records_E.csv: {len(rows)} rows")


if __name__ == "__main__":
    main()
