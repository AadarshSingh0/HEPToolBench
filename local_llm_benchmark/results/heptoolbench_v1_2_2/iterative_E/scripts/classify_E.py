#!/usr/bin/env python3
"""Run E, step E3b: classes (a)-(e) for every S2cap5 final answer that is an S2 success but fails the scorer
(tolerant view), with the A6 classifier (a6_classify.classify, unchanged; RULES_A6 section 5, RULES_E section 6).

Writes:
  raw/dossier/<model>__<task>.txt   LOCAL ONLY (artifact text and MG log lines) for the hand review
  work/classes_E_auto.csv           provisional class (basis auto)
  classes_E.csv                     reviewed class (basis reviewed) once work/classes_E_review.json has an entry
                                    for every row; labels, values and a one-line reason only (no response text)
Review file format: {"<model>|<task>|<answer>": {"class": "a".."e", "reason": "<one line, no quotes>"}}
Usage: /usr/bin/python3 -I -B classify_E.py
"""
from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e_common as ec  # noqa: E402
import a6_classify as a6c  # noqa: E402  (A6 classifier, unchanged; its main() is not run)

DOSSIER = ec.E / "raw/dossier"
COLS = ["model", "task", "final_answer", "class", "auto_class", "detail", "reason", "basis", "card_source",
        "tolerant_score", "tolerant_failed_pass_critical", "official_passed"]


def main() -> None:
    if not ec.RUNS.is_dir():  # released copy: never overwrite the shipped classes_E.csv
        sys.exit(f"{ec.RUNS} not found: classify_E.py needs the model responses and MadGraph logs, which are not released")
    DOSSIER.mkdir(parents=True, exist_ok=True)
    recs = list(csv.DictReader(open(ec.E / "records_E.csv")))
    rows = []
    for r in recs:
        if r["final_S2cap5"] != "True" or r["s2_success"] != "True" or r["tolerant_passed"] == "True":
            continue
        m, t, k = r["model"], r["task"], int(r["answer"])
        a = ec.answer_dir(m, t, k)
        cl, detail, src, ev = a6c.classify(t, r, a, None)
        # a6_classify's label names the A6 run; in E the kept banner/run_card come from the E execution
        src = src.replace("kept from the A6 execution", "kept from the E execution")
        ev = [e.replace("kept from the A6 execution", "kept from the E execution") for e in ev]
        rows.append({"model": m, "task": t, "final_answer": k, "class": cl, "auto_class": cl, "detail": detail,
                     "reason": "", "basis": "auto", "card_source": src, "tolerant_score": r["tolerant_score"],
                     "tolerant_failed_pass_critical": r["tolerant_failed_pass_critical"],
                     "official_passed": r["official_passed"]})
        art = (a / "artifact.txt").read_text() if (a / "artifact.txt").exists() else ""
        (DOSSIER / f"{ec.safe(m)}__{t}.txt").write_text(
            "\n".join([f"{m} {t} answer {k}", f"auto class {cl}: {detail}",
                       f"tolerant failed pass-critical: {r['tolerant_failed_pass_critical']}",
                       f"MG: S1={r['s1_success']} S2={r['s2_success']} category={r['mg_error_category']}",
                       "--- artifact", art, "--- evidence"] + ev) + "\n")
    with open(ec.WORK / "classes_E_auto.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    rv_p = ec.WORK / "classes_E_review.json"
    review = json.loads(rv_p.read_text()) if rv_p.exists() else {}
    missing = [f"{x['model']}|{x['task']}|{x['final_answer']}" for x in rows
               if f"{x['model']}|{x['task']}|{x['final_answer']}" not in review]
    print("auto:", dict(Counter(x["class"] for x in rows)), "rows", len(rows), "unreviewed", len(missing))
    if missing:
        for k in missing:
            print("  needs review:", k)
        return
    for x in rows:
        rv = review[f"{x['model']}|{x['task']}|{x['final_answer']}"]
        x["class"], x["reason"], x["basis"] = rv["class"], rv["reason"], "reviewed"
    tmp = ec.E / "classes_E.csv.tmp"
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, ec.E / "classes_E.csv")
    print("reviewed:", dict(Counter(x["class"] for x in rows)),
          "changed by review:", sum(x["class"] != x["auto_class"] for x in rows))


if __name__ == "__main__":
    main()
