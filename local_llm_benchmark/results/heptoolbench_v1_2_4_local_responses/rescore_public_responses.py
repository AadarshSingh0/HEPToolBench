#!/usr/bin/env python3
"""Rescore the released answers of the 30 locally served deployments with the public HEPToolBench scorers.

Run from any folder of a clone (Python 3.10 or newer, standard library only):

    python3 -B local_llm_benchmark/results/heptoolbench_v1_2_4_local_responses/rescore_public_responses.py

What it does:
- checks the size and SHA-256 of every file listed in manifest.csv (this folder) and in
  ../heptoolbench_v1_2_local_native_responses/manifest.csv;
- scores every answer through local_llm_benchmark/runners/evaluate_submission.py, the public entry point, with the
  answer written to <temporary folder>/submission/<artifact name of the task>;
- compares score, pass and failure modes with the published rows:
    sets A and B and the 240 native answers: ../heptoolbench_v1_2_2/data/HEPToolBench_v1_2_2_42deployments_31tasks.csv
      (set A also against ../heptoolbench_v1_2_2/symmetric/symmetric_records.csv, official view;
       the native answers also against the official and tolerant views of symmetric_records.csv),
    set C: official and tolerant field-list columns of ../heptoolbench_v1_2_2/ablation/ablation_records.csv,
    set D: official and tolerant columns of ../heptoolbench_v1_2_2/iterative_E/records_E.csv;
- checks that every published row has a released file or a line in not_released.csv;
- prints a summary and the known totals, and exits with status 1 if anything differs.

known_differences.csv lists the rows whose failure_modes in the main CSV do not describe the scored answer (all are
answers from a targeted repair, a full rerun or a full run added to the roster; score and pass are not affected).
For these rows the script requires exactly the listed published and rescored failure modes, and fails if a listed
difference does not occur.

Views:
- official: the bytes the benchmark scored. Sets A and B and the native answers are stored exactly as scored.
  Sets C and D store the model text as returned; the scored file is that text with surrounding whitespace removed
  and one newline added (as the runners save it). The script rebuilds it and checks its SHA-256 against the
  published artifact_sha256.
- tolerant (sets C and D, native answers): extract_native() of ../heptoolbench_v1_2_2/symmetric/extract_native.py,
  applied to the scored file (set C, native) or to the model text (set D), as in the original analyses.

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
NATIVE = RESULTS / "heptoolbench_v1_2_local_native_responses"
ENTRY = LLB / "runners" / "evaluate_submission.py"

sys.path.insert(0, str(LLB))
sys.path.insert(0, str(PKG / "symmetric"))
from runners.run_ollama_task import TASKS  # noqa: E402  (artifact file name of each task)
from extract_native import extract_native  # noqa: E402

FIVE = ["mg_structured_001", "mg_structured_002", "mg_structured_003", "mg_runcard_structured_004",
        "mg_workflow_structured_005"]
DEBUG3 = ["mg_debug_structured_001", "mg_debug_structured_002", "mg_debug_structured_003"]
NATIVE8 = ["mg_basic_001", "mg_basic_002", "mg_basic_003", "mg_debug_001", "mg_debug_002", "mg_debug_003",
           "mg_runcard_004", "mg_workflow_005"]
KNOWN = {  # totals that the published analyses report
    "five matched structured tasks, local models, official passes": (112, 150),
    "run E first answer, tolerant passes": (27, 145),
    "run E final answer (S2cap5), tolerant passes": (26, 140),
}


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
        res = {"score": float(r["score"]), "passed": bool(r["passed"]), "failure_modes": fm_list(r["failure_modes"])}
    with _lock:
        _cache[key] = res
    return res


def compare(res: dict, score_s: str, passed_s: str, fm_s, label: str, known=None) -> list:
    """Differences between a scorer result and a published (score, passed, failure modes) triple.
    known: (published, rescored) failure-mode lists from known_differences.csv, or None."""
    if "error" in res:
        return ["%s: %s" % (label, res["error"])]
    out = []
    if abs(res["score"] - float(score_s)) > 1e-9:
        out.append("%s score %s != published %s" % (label, res["score"], score_s))
    if str(res["passed"]) != passed_s:
        out.append("%s passed %s != published %s" % (label, res["passed"], passed_s))
    got, want = res["failure_modes"], fm_list(fm_s)
    if known is not None:
        if (want, got) != known:
            out.append("%s failure modes are not as listed in known_differences.csv: %s, published %s"
                       % (label, got, want))
    elif got != want:
        kind = "order only" if sorted(got) == sorted(want) else "content"
        out.append("%s failure modes differ (%s): %s != published %s" % (label, kind, got, want))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--jobs", type=int, default=8)
    args = ap.parse_args()

    main_csv = {(r["model"], r["task_id"]): r
                for r in read_csv(PKG / "data" / "HEPToolBench_v1_2_2_42deployments_31tasks.csv")
                if r["deployment_group"] == "local"}
    sym = {(r["model"], r["task_id"], r["side"]): r for r in read_csv(PKG / "symmetric" / "symmetric_records.csv")
           if r["route"] == "local"}
    abl = {(r["deployment"], r["task_id"]): r for r in read_csv(PKG / "ablation" / "ablation_records.csv")
           if r["route"] == "local"}
    rec = {(r["model"], r["task"], int(r["answer"])): r for r in read_csv(PKG / "iterative_E" / "records_E.csv")
           if r["infra_fail"] != "1" and r["answer"] != "0"}
    struct20 = sorted({t for (_, t, side) in sym if side == "structured"})
    manifest = read_csv(HERE / "manifest.csv")
    held = read_csv(HERE / "not_released.csv")
    native = read_csv(NATIVE / "manifest.csv")
    known = {(r["set"], r["model"], r["task_id"]): (fm_list(r["published_failure_modes"]),
                                                    fm_list(r["rescored_failure_modes"]))
             for r in read_csv(HERE / "known_differences.csv")}

    problems: list = []
    jobs = []  # (set, key, path, task, expected...)
    for r in manifest:
        p = HERE / r["file"]
        if not p.is_file():
            problems.append("missing file %s" % r["file"])
            continue
        data = p.read_bytes()
        if sha(data) != r["sha256"] or len(data) != int(r["bytes"]):
            problems.append("hash or size differs from manifest.csv: %s" % r["file"])
            continue
        jobs.append((r["set"], (r["model"], r["task_id"], int(r["answer"])), data, r))
    for r in native:
        p = NATIVE / r["raw_response_file"]
        data = p.read_bytes() if p.is_file() else b""
        if not p.is_file() or sha(data) != r["raw_response_sha256"]:
            problems.append("native answer missing or hash differs: %s" % r["raw_response_file"])
            continue
        jobs.append(("native", (r["deployment_label"], r["task_id"], 1), data, r))

    # every published row must be released or listed in not_released.csv
    have = {(s, k) for s, k, _, _ in jobs} | {(r["set"], (r["model"], r["task_id"], int(r["answer"]))) for r in held}
    want = {("A", (m, t, 1)) for (m, t) in main_csv if t in struct20}
    want |= {("B", (m, t, 1)) for (m, t) in main_csv if t in DEBUG3}
    want |= {("C", (m, t, 1)) for (m, t) in abl}
    want |= {("D", k) for k in rec}
    want |= {("native", (m, t, 1)) for (m, t) in main_csv if t in NATIVE8}
    for s, k in sorted(want - have):
        problems.append("set %s: published row %s has no released file and is not in not_released.csv" % (s, k))
    for s, k in sorted(have - want):
        problems.append("set %s: %s is not a published row" % (s, k))

    def run(job):
        s, (m, t, k), data, _ = job
        diffs, res_off, res_tol = [], None, None
        if s in ("A", "B", "native"):
            row = main_csv[(m, t)]
            res_off = score(t, data)
            diffs += compare(res_off, row["score"], row["passed"], row["failure_modes"], "official vs main CSV",
                             known.get((s, m, t)))
            if s == "A":
                sr = sym[(m, t, "structured")]
                diffs += compare(res_off, sr["official_score"], sr["official_passed"],
                                 res_off.get("failure_modes", []), "official vs symmetric_records")
            if s == "native":
                sr = sym[(m, t, "native")]
                diffs += compare(res_off, sr["official_score"], sr["official_passed"],
                                 res_off.get("failure_modes", []), "official vs symmetric_records")
                res_tol = score(t, extract_native(data.decode("utf-8")).encode("utf-8"))
                diffs += compare(res_tol, sr["tolerant_score"], sr["tolerant_passed"],
                                 res_tol.get("failure_modes", []), "tolerant vs symmetric_records")
        elif s == "C":
            row = abl[(m, t)]
            art = (data.decode("utf-8").strip() + "\n").encode("utf-8")
            if sha(art) != row["artifact_sha256"]:
                diffs.append("rebuilt scored file differs from artifact_sha256")
            res_off = score(t, art)
            res_tol = score(t, extract_native(art.decode("utf-8")).encode("utf-8"))
            diffs += compare(res_off, row["fieldlist_official_score"], row["fieldlist_official_passed"],
                             row["fieldlist_official_failure_modes"], "official vs ablation_records")
            diffs += compare(res_tol, row["fieldlist_tolerant_score"], row["fieldlist_tolerant_passed"],
                             row["fieldlist_tolerant_failure_modes"], "tolerant vs ablation_records")
        else:  # D
            row = rec[(m, t, k)]
            text = data.decode("utf-8")
            tol_in = extract_native(text).encode("utf-8")
            if sha(tol_in) != row["artifact_sha256"]:
                diffs.append("extract_native(answer) differs from artifact_sha256")
            res_off = score(t, (text.strip() + "\n").encode("utf-8"))
            res_tol = score(t, tol_in)
            diffs += compare(res_off, row["official_score"], row["official_passed"], row["official_failure_modes"],
                             "official vs records_E")
            diffs += compare(res_tol, row["tolerant_score"], row["tolerant_passed"], row["tolerant_failure_modes"],
                             "tolerant vs records_E")
        return s, (m, t, k), res_off, res_tol, diffs

    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as ex:
        results = list(ex.map(run, jobs))

    for (s, m, t) in sorted(set(known) - {(s, k[0], k[1]) for s, k, _, _ in jobs}):
        problems.append("known_differences.csv lists %s %s %s, which was not rescored" % (s, m, t))
    summary: dict = {}
    for s, key, _, _, diffs in results:
        n = summary.setdefault(s, {"files": 0, "equal": 0})
        n["files"] += 1
        n["equal"] += not diffs
        for d in diffs:
            problems.append("set %s %s answer %d: %s" % (s, key[0] + " " + key[1], key[2], d))
    held_n: dict = {}
    for r in held:
        held_n[r["set"]] = held_n.get(r["set"], 0) + 1

    print("HEPToolBench v1.2.4: rescoring of the public local-model answers")
    kn: dict = {}
    for (s, _, _) in known:
        kn[s] = kn.get(s, 0) + 1
    print("%-8s %8s %12s %26s %14s" % ("set", "files", "as expected", "of which known_differences", "not released"))
    for s in ("A", "B", "C", "D", "native"):
        n = summary.get(s, {"files": 0, "equal": 0})
        print("%-8s %8d %12d %26d %14d" % (s, n["files"], n["equal"], kn.get(s, 0), held_n.get(s, 0)))

    # known totals; an answer listed in not_released.csv counts with its published value
    by = {(s, k): (o, t) for s, k, o, t, _ in results}
    totals = {}
    a = [(by.get(("A", (m, t, 1))) or (None, None))[0] for (m, t) in main_csv if t in FIVE]
    totals["five matched structured tasks, local models, official passes"] = (
        sum(1 for x in a if x and x.get("passed")), len(a), 0)

    def e_total(rows):
        passes = n_pub = 0
        for key, r in rows:
            got = by.get(("D", key))
            if got and got[1] is not None and "error" not in got[1]:
                passes += got[1]["passed"]
            else:
                passes += r["tolerant_passed"] == "True"
                n_pub += 1
        return passes, len(rows), n_pub

    totals["run E first answer, tolerant passes"] = e_total([(k, r) for k, r in rec.items() if k[2] == 1])
    totals["run E final answer (S2cap5), tolerant passes"] = e_total(
        [(k, r) for k, r in rec.items() if r["final_S2cap5"] == "True"])
    print("known totals:")
    for name, (p, n, n_pub) in totals.items():
        want_p, want_n = KNOWN[name]
        ok = (p, n) == (want_p, want_n)
        extra = " (%d not released: published value used)" % n_pub if n_pub else ""
        print("  %s: %d of %d%s  [%s, expected %d of %d]" % (name, p, n, extra, "ok" if ok else "DIFFERS",
                                                            want_p, want_n))
        if not ok:
            problems.append("known total differs: %s" % name)
    nat = [o for s, _, o, _, _ in results if s == "native"]
    print("  native answers (for information), official passes: %d of %d" %
          (sum(1 for x in nat if x and x.get("passed")), len(nat)))

    if problems:
        print("\n%d DIFFERENCES:" % len(problems))
        for p in problems[:200]:
            print("  " + p)
        return 1
    print("\nAll released answers rescore to the published values (failure modes: as published, or as listed in "
          "known_differences.csv).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
