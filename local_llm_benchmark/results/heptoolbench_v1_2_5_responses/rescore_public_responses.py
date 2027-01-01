#!/usr/bin/env python3
"""Rescore the answers released in v1.2.5 with the public HEPToolBench scorers, and check the strict view.

Run from any folder of a clone (Python 3.10 or newer, standard library only):

    python3 -B local_llm_benchmark/results/heptoolbench_v1_2_5_responses/rescore_public_responses.py

What it does:
- checks the size and SHA-256 of every file listed in manifest.csv (this folder), in
  ../heptoolbench_v1_2_4_local_responses/manifest.csv (set A) and in ../heptoolbench_v1_2_local_native_responses/manifest.csv;
- checks that every published row of the three sets below has a released file or a line in not_released.csv;
- scores every answer through local_llm_benchmark/runners/evaluate_submission.py, the public entry point, with the
  answer written to <temporary folder>/submission/<artifact name of the task>, and compares with the published rows:
    H (hosted answers): score and pass in ../heptoolbench_v1_2_2/data/HEPToolBench_v1_2_2_42deployments_31tasks.csv;
      where a row exists in ../heptoolbench_v1_2_2/symmetric/symmetric_records.csv, also the official, strict
      (verbatim_passed) and tolerant columns;
    R (repeated runs): score and pass in ../heptoolbench_v1_2_2/data/HEPToolBench_stability_v1_2_2_10models_x5.csv, and
      strict_passed wherever the scorer reports one (the native scorers report none);
    W (context rerun): score and pass in ../heptoolbench_v1_2_2/context/b2_context_rerun_records.csv;
- rescores the strict view of the 150 matched structured answers (../heptoolbench_v1_2_4_local_responses, set A) and
  the 150 matched native answers (../heptoolbench_v1_2_local_native_responses) of the local deployments against
  symmetric_records.csv;
- recomputes repeated_native_common_rule.csv (the 250 repeated answers of the five matched native tasks, official
  and tolerant) and compares it with the file in this folder;
- prints a summary and the totals of the matched units, and exits with status 1 if anything differs.

Views (as in ../heptoolbench_v1_2_2/symmetric/RULES.md):
- official (the benchmark rule): the scorer's score and pass on the file the benchmark scored;
- strict: native = official; structured = official pass AND the scorer's own strict_passed flag;
- tolerant: native = the native scorer applied to extract_native() of the scored file
  (../heptoolbench_v1_2_2/symmetric/extract_native.py); structured = official.
Sets H and R are stored exactly as scored. Set W stores the model text as returned; the scored file is that text with
surrounding whitespace removed and one newline added (as the runner saves it). The script rebuilds it and checks its
SHA-256 against the published artifact_sha256.

Failure modes: where the rescored failure modes differ from the published ones while score and pass agree, the row
is listed as a known issue of the published CSV (it is not corrected there) and is not counted as a difference.

Nothing is written into the repository. Use --jobs N to set the number of parallel scorer calls (default 8).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent
LLB = RESULTS.parent
PKG = RESULTS / "heptoolbench_v1_2_2"
V124 = RESULTS / "heptoolbench_v1_2_4_local_responses"
NATIVE = RESULTS / "heptoolbench_v1_2_local_native_responses"
ENTRY = LLB / "runners" / "evaluate_submission.py"

sys.path.insert(0, str(LLB))
sys.path.insert(0, str(PKG / "symmetric"))
from runners.run_ollama_task import TASKS  # noqa: E402  (artifact file name of each task)
from extract_native import extract_native  # noqa: E402

NATIVE8 = ["mg_basic_001", "mg_basic_002", "mg_basic_003", "mg_debug_001", "mg_debug_002", "mg_debug_003",
           "mg_runcard_004", "mg_workflow_005"]
NATIVE5 = ["mg_basic_001", "mg_basic_002", "mg_basic_003", "mg_runcard_004", "mg_workflow_005"]
TOTALS = {  # matched units: (units, strict passes, tolerant passes, benchmark passes), as published
    ("local", "native"): (150, 9, 11, 9),
    ("local", "structured"): (150, 58, 112, 112),
    ("api", "native"): (58, 12, 21, 12),
    ("api", "structured"): (58, 29, 57, 57),
}
REPEATED_NATIVE_BENCHMARK_PASSES = (9, 250)
STEP5_COLS = ["model", "task_id", "repeat", "official_score", "official_passed", "tolerant_score", "tolerant_passed"]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def read_csv(p: Path) -> list:
    with open(p, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def fm_list(s) -> list:
    """Failure modes as a list. Only the separator is normalised ('; ', ';' or '|'); the order is kept."""
    if isinstance(s, list):
        return [str(x) for x in s]
    s = (s or "").replace("|", ";")
    return [x.strip() for x in s.split(";") if x.strip()]


_cache: dict = {}
_lock = threading.Lock()


def score(task: str, data: bytes) -> dict:
    key = (task, sha(data))
    with _lock:
        if key in _cache:
            return _cache[key]
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    with tempfile.TemporaryDirectory(prefix="htb_rescore_") as tmp:
        sub = Path(tmp) / "submission" / TASKS[task]["artifact"]
        sub.parent.mkdir()
        sub.write_bytes(data)
        proc = subprocess.run([sys.executable, "-B", str(ENTRY), "--task", task, "--submission", str(sub)],
                              cwd=tmp, env=env, capture_output=True, text=True, timeout=600)
    if proc.returncode != 0:
        res = {"error": "scorer exit status %d: %s" % (proc.returncode, proc.stderr.strip()[-300:])}
    else:
        r = json.loads(proc.stdout)
        res = {"score": float(r["score"]), "passed": bool(r["passed"]), "failure_modes": fm_list(r["failure_modes"]),
               "strict_flag": r.get("strict_passed")}
    with _lock:
        _cache[key] = res
    return res


def tolerant(task: str, scored: bytes) -> dict:
    return score(task, extract_native(scored.decode("utf-8")).encode("utf-8"))


def strict_of(res: dict, native: bool) -> bool:
    return bool(res["passed"]) if native else bool(res["passed"] and res["strict_flag"] is True)


def same(res: dict, score_s: str, passed_s: str) -> bool:
    return "error" not in res and abs(res["score"] - float(score_s)) < 1e-9 and str(res["passed"]) == passed_s


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--jobs", type=int, default=8)
    args = ap.parse_args()

    main_api = {(r["model"], r["task_id"]): r
                for r in read_csv(PKG / "data" / "HEPToolBench_v1_2_2_42deployments_31tasks.csv")
                if r["deployment_group"] == "api"}
    stab = {(r["model"], r["task_id"], int(r["repeat"])): r
            for r in read_csv(PKG / "data" / "HEPToolBench_stability_v1_2_2_10models_x5.csv")}
    b2 = {(r["deployment"], r["task_id"]): r for r in read_csv(PKG / "context" / "b2_context_rerun_records.csv")}
    sym_rows = read_csv(PKG / "symmetric" / "symmetric_records.csv")
    sym = {(r["deployment_group"], r["model"], r["task_id"]): r for r in sym_rows}
    manifest = read_csv(HERE / "manifest.csv")
    held = read_csv(HERE / "not_released.csv")
    problems: list = []

    # ---- file checks and coverage
    jobs = []  # (set, (model, task, repeat), data, scored)
    for r in manifest:
        p = HERE / r["file"]
        data = p.read_bytes() if p.is_file() else None
        if data is None or sha(data) != r["sha256"] or len(data) != int(r["bytes"]):
            problems.append("missing file, or hash or size differs from manifest.csv: %s" % r["file"])
            continue
        key = (r["model"], r["task"], int(r["repeat"]))
        scored = data
        if r["set"] == "W":
            scored = (data.decode("utf-8").strip() + "\n").encode("utf-8")
            if sha(scored) != b2[(key[0], key[1])]["artifact_sha256"]:
                problems.append("set W %s %s: rebuilt scored file differs from artifact_sha256" % key[:2])
        jobs.append((r["set"], key, data, scored))
    have = {(s, k) for s, k, _, _ in jobs} | {(r["set"], (r["model"], r["task"], int(r["repeat"]))) for r in held}
    want = {("H", (m, t, 1)) for (m, t) in main_api} | {("R", k) for k in stab} | \
           {("W", (m, t, 1)) for (m, t) in b2}
    for s, k in sorted(want - have):
        problems.append("set %s: published row %s has no released file and is not in not_released.csv" % (s, k))
    for s, k in sorted(have - want):
        problems.append("set %s: %s is not a published row" % (s, k))

    # local matched answers released earlier (strict view)
    a_files = {(r["model"], r["task_id"]): r for r in read_csv(V124 / "manifest.csv") if r["set"] == "A"}
    n_files = {(r["deployment_label"], r["task_id"]): r for r in read_csv(NATIVE / "manifest.csv")}
    for r in sym_rows:
        if r["deployment_group"] != "local" or r["in_matched_208"] != "True":
            continue
        m, t = r["model"], r["task_id"]
        if r["side"] == "structured":
            f = a_files.get((m, t))
            p, h = (V124 / f["file"], f["sha256"]) if f else (None, None)
        else:
            f = n_files.get((m, t))
            p, h = (NATIVE / f["raw_response_file"], f["raw_response_sha256"]) if f else (None, None)
        data = p.read_bytes() if p is not None and p.is_file() else None
        if data is None or sha(data) != h:
            problems.append("local matched %s answer missing or hash differs: %s %s" % (r["side"], m, t))
            continue
        jobs.append(("L" + r["side"][0].upper(), (m, t, 1), data, data))

    # ---- scoring
    def run(job):
        s, (m, t, k), _, scored = job
        native = t in NATIVE8
        off = score(t, scored)
        tol = tolerant(t, scored) if native else None
        diffs, fm = [], None
        if "error" in off:
            return s, (m, t, k), off, tol, ["official: " + off["error"]], None
        if tol is not None and "error" in tol:
            return s, (m, t, k), off, tol, ["tolerant: " + tol["error"]], None
        if s == "H":
            row = main_api[(m, t)]
            if not same(off, row["score"], row["passed"]):
                diffs.append("official %s/%s != main CSV %s/%s" % (off["score"], off["passed"], row["score"],
                                                                   row["passed"]))
            elif off["failure_modes"] != fm_list(row["failure_modes"]):
                fm = (fm_list(row["failure_modes"]), off["failure_modes"])
        elif s == "R":
            row = stab[(m, t, k)]
            if not same(off, row["score"], row["passed"]):
                diffs.append("official %s/%s != stability CSV %s/%s" % (off["score"], off["passed"], row["score"],
                                                                        row["passed"]))
            elif off["strict_flag"] is not None and str(off["strict_flag"]) != row["strict_passed"]:
                diffs.append("strict_passed differs from stability CSV")
            elif off["failure_modes"] != fm_list(row["failure_modes"]):
                fm = (fm_list(row["failure_modes"]), off["failure_modes"])
        elif s == "W":
            row = b2[(m, t)]
            if not same(off, row["score"], row["passed"]):
                diffs.append("official %s/%s != b2_context_rerun_records %s/%s" % (off["score"], off["passed"],
                                                                                  row["score"], row["passed"]))
            elif off["failure_modes"] != fm_list(row["failure_modes"]):
                fm = (fm_list(row["failure_modes"]), off["failure_modes"])
        group = {"H": "api", "LS": "local", "LN": "local"}.get(s)
        sr = sym.get((group, m, t)) if group else None
        if sr is not None and sr["available"] == "True":
            if not same(off, sr["official_score"], sr["official_passed"]):
                diffs.append("official differs from symmetric_records")
            if str(strict_of(off, native)) != sr["verbatim_passed"]:
                diffs.append("strict %s != symmetric_records verbatim_passed %s" % (strict_of(off, native),
                                                                                   sr["verbatim_passed"]))
            t_res = tol if native else off
            if not same(t_res, sr["tolerant_score"], sr["tolerant_passed"]):
                diffs.append("tolerant differs from symmetric_records")
        return s, (m, t, k), off, tol, diffs, fm

    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        results = list(ex.map(run, jobs))

    summary: dict = {}
    fm_known = []
    for s, key, _, _, diffs, fm in results:
        n = summary.setdefault(s, {"files": 0, "equal": 0, "fm": 0})
        n["files"] += 1
        n["equal"] += not diffs
        if fm and not diffs:
            n["fm"] += 1
            fm_known.append((s, key, fm))
        for d in diffs:
            problems.append("set %s %s %s repeat %d: %s" % (s, key[0], key[1], key[2], d))
    held_n: dict = {}
    for r in held:
        held_n[r["set"]] = held_n.get(r["set"], 0) + 1
    by = {(s, k): (o, t) for s, k, o, t, _, _ in results}

    # ---- repeated native answers of the five matched tasks: official and tolerant
    step5_pub = read_csv(HERE / "repeated_native_common_rule.csv")
    step5_keys = sorted(k for k in stab if k[1] in NATIVE5)
    if sorted((r["model"], r["task_id"], int(r["repeat"])) for r in step5_pub) != step5_keys:
        problems.append("repeated_native_common_rule.csv does not list exactly the %d repeated native answers"
                        % len(step5_keys))
    step5_unchecked = 0
    for r in step5_pub:
        k = (r["model"], r["task_id"], int(r["repeat"]))
        row = stab.get(k)
        if row is None:
            continue
        if abs(float(r["official_score"]) - float(row["score"])) > 1e-9 or r["official_passed"] != row["passed"]:
            problems.append("repeated_native_common_rule.csv official differs from stability CSV: %s" % (k,))
        got = by.get(("R", k))
        if got is None:
            step5_unchecked += 1  # answer not released: only the official columns can be checked
            continue
        off, tol = got
        if not same(off, r["official_score"], r["official_passed"]) or not same(tol, r["tolerant_score"],
                                                                                 r["tolerant_passed"]):
            problems.append("repeated_native_common_rule.csv differs from the rescored answer: %s" % (k,))
    bench = sum(r["official_passed"] == "True" for r in step5_pub)
    if (bench, len(step5_pub)) != REPEATED_NATIVE_BENCHMARK_PASSES:
        problems.append("repeated native answers: %d of %d pass under the benchmark rule, expected %d of %d"
                        % (bench, len(step5_pub), *REPEATED_NATIVE_BENCHMARK_PASSES))

    # ---- output
    if fm_known:
        print("Failure-mode-only differences (score and pass agree; known issue of the published CSV, "
              "not corrected there, not counted as differences):")
        for s, key, (pub, got) in sorted(fm_known):
            print("  %s %s %s repeat %d: published [%s], rescored [%s]" % (s, key[1], key[0], key[2],
                                                                           ";".join(pub), ";".join(got)))
        print()
    print("HEPToolBench v1.2.5: rescoring of the public answers")
    names = {"H": "H hosted", "R": "R repeated runs", "W": "W context rerun", "LS": "local matched structured",
             "LN": "local matched native"}
    print("%-26s %7s %12s %22s %14s" % ("set", "files", "as expected", "failure modes only", "not released"))
    for s in ("H", "R", "W", "LS", "LN"):
        n = summary.get(s, {"files": 0, "equal": 0, "fm": 0})
        print("%-26s %7d %12d %22d %14d" % (names[s], n["files"], n["equal"], n["fm"], held_n.get(s, 0)))

    print("\nMatched units (symmetric_records.csv, in_matched_208):")
    print("%-18s %6s %7s %9s %10s" % ("", "units", "strict", "tolerant", "benchmark"))
    for (g, side), want_t in TOTALS.items():
        u = st = to = be = n_pub = 0
        s = {"api": "H", "local": "L" + side[0].upper()}[g]
        for r in sym_rows:
            if r["deployment_group"] != g or r["side"] != side or r["in_matched_208"] != "True":
                continue
            u += 1
            got = by.get((s, (r["model"], r["task_id"], 1)))
            if got is None or "error" in got[0] or (got[1] is not None and "error" in got[1]):
                n_pub += 1  # not released here: published value
                st += r["verbatim_passed"] == "True"
                to += r["tolerant_passed"] == "True"
                be += r["official_passed"] == "True"
                continue
            off, tol = got
            st += strict_of(off, side == "native")
            to += (tol if side == "native" else off)["passed"]
            be += off["passed"]
        label = "%s %s" % ({"api": "Hosted", "local": "Local"}[g], side)
        ok = (u, st, to, be) == want_t
        print("%-18s %6d %7d %9d %10d  [%s%s]" % (label, u, st, to, be, "ok" if ok else "DIFFERS, expected %s" % (want_t,),
                                                  ", %d published values used" % n_pub if n_pub else ""))
        if not ok:
            problems.append("matched-unit totals differ: %s" % label)

    print("\nRepeated native answers of the five matched tasks (repeated_native_common_rule.csv): "
          "%d of %d pass under the benchmark rule, %d under the tolerant view%s"
          % (bench, len(step5_pub), sum(r["tolerant_passed"] == "True" for r in step5_pub),
             "; %d row(s) from answers not released, official columns checked only" % step5_unchecked
             if step5_unchecked else ""))

    if problems:
        print("\n%d DIFFERENCES:" % len(problems))
        for p in problems[:200]:
            print("  " + p)
        return 1
    print("\nAll released answers rescore to the published values (%d failure-mode-only differences listed above)."
          % len(fm_known))
    return 0


if __name__ == "__main__":
    sys.exit(main())
