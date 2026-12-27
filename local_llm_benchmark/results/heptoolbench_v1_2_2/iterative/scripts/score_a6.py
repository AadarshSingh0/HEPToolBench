#!/usr/bin/env python3
"""Step A6.3: score the S2 run and write iterative_records_S2.csv (scores, flags, hashes, short labels only).

Rows: every attempt of the S2 run (original Part A attempts, then A6 attempts), built with the A4 code path
(score_iterative.view, same columns). Score columns of original attempts must equal iterative_records.csv
(checked; a mismatch stops the script). Extra columns: s2_success, s2_reason, extended_from_attempt.
Usage: /usr/bin/python3 -I -B score_a6.py [output.csv]
"""
from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path

I = Path("<HTB_RESTORE>/iterative")
sys.path.insert(0, str(I / "scripts"))
import score_iterative as si  # noqa: E402  (A4)
import a6_common as c  # noqa: E402

COLUMNS = si.COLUMNS + ["s2_success", "s2_reason", "extended_from_attempt"]
UNIT_LEVEL = {"is_final_attempt", "unit_outcome", "attempts_used"}


def attempt_row(m: str, t: str, k: int, a: Path, logf) -> dict:
    """Same fields and computations as score_iterative.main (A4), for one attempt directory."""
    raw = (a / "response_raw.txt").read_bytes()
    art = (a / "artifact.txt").read_bytes()
    md = json.loads((a / "call_metadata.json").read_text())
    resp = md.get("response") or {}
    mg = json.loads((a / "mg/result.json").read_text()) if (a / "mg/result.json").exists() else {}
    saved = (raw.decode("utf-8").strip() + "\n").encode("utf-8")
    off = si.view(t, saved, logf, f"{m}|{t}|{k}|official")
    tol = si.view(t, art, logf, f"{m}|{t}|{k}|tolerant")
    td = resp.get("total_duration")
    return {
        "model": m, "task": t, "attempt": k,
        "mg_success": mg.get("mg_success", ""), "mg_error_category": mg.get("mg_error_category", "not_run"),
        "mg_exit_code": mg.get("exit_code", ""), "mg_timed_out": mg.get("timed_out", ""),
        "mg_events_required": mg.get("events_required", ""),
        "mg_events_file_exists": mg.get("events_file_exists", ""),
        "mg_n_error_hits": mg.get("n_error_hits", ""), "mg_runtime_s": mg.get("runtime_s", ""),
        "mg_rc_lines_applied": sum(x.get("action") in ("replaced", "appended")
                                   for x in mg.get("run_card_actions") or []) if t == "mg_runcard_004" else "",
        "mg_rc_lines_ignored": sum(x.get("action", "").startswith("ignored")
                                   for x in mg.get("run_card_actions") or []) if t == "mg_runcard_004" else "",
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
        "response_chars": len(raw.decode("utf-8")), "response_sha256": si.sha(raw),
        "artifact_chars": len(art.decode("utf-8")), "artifact_sha256": si.sha(art),
    }


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else (I / "iterative_records_S2.csv").resolve()
    orig = {(r["model"], r["task"], r["attempt"]): r for r in csv.DictReader(open(I / "iterative_records.csv"))}
    rows, mismatches = [], []
    with open(I / "work/score_a6_log.jsonl", "w") as logf:
        for m in c.MODELS:
            for t in c.TASKS5:
                uf_p = c.RUNS_A6 / c.safe(m) / t / "unit_final_s2.json"
                uf = json.loads(uf_p.read_text()) if uf_p.exists() else None
                of = c.original_final(m, t)
                kf = int(of["final_attempt"])
                if uf is None:
                    outcome, last, ext = ("not_run_infrastructure" if (uf_p.parent / "infra_pending.json").exists()
                                          else "incomplete"), None, None
                else:
                    outcome, last, ext = uf["s2_outcome"], int(uf["final_attempt"]), uf.get("extended_from_attempt")
                ks = [k for k in range(1, c.MAX_ATTEMPTS + 1)
                      if (c.attempt_dir(m, t, k, kf) / "call_metadata.json").exists()]
                used = last if last is not None else max(ks)
                for k in ks:
                    if k > used:
                        continue
                    a = c.attempt_dir(m, t, k, kf)
                    r = attempt_row(m, t, k, a, logf)
                    if k <= kf:  # original attempt: must reproduce A4
                        o = orig[(m, t, str(k))]
                        for col in si.COLUMNS:
                            if col in UNIT_LEVEL:
                                continue
                            v = r.get(col, "")
                            v = "" if v is None else str(v)  # csv.DictWriter writes None as ""
                            if v != o[col]:
                                mismatches.append((m, t, k, col, o[col], v))
                    ok, why, _ = c.eval_attempt(m, t, k, kf)
                    r.update(is_final_attempt=(k == used), unit_outcome=outcome, attempts_used=used,
                             s2_success=ok, s2_reason=why, extended_from_attempt=ext if ext is not None else "")
                    rows.append(r)
    if mismatches:
        (I / "work/score_a6_mismatches.json").write_text(json.dumps(mismatches, indent=1))
        print(f"A6.3: {len(mismatches)} mismatches with iterative_records.csv (work/score_a6_mismatches.json)")
        sys.exit(2)
    tmp = out.with_name(out.name + ".tmp")
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, restval="")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, out)
    n_exc = sum(1 for r in rows if r.get("official_scorer_exception") or r.get("tolerant_scorer_exception"))
    n_new = sum(1 for r in rows if r["extended_from_attempt"] != "" and r["attempt"] > r["extended_from_attempt"])
    print(f"A6.3: {len(rows)} rows ({n_new} new attempts) -> {out}; scorer exceptions {n_exc}; A4 rows reproduced")


if __name__ == "__main__":
    main()
