#!/usr/bin/env python3
"""Step A6.4 (draft): evidence dossiers and a provisional class for every final artifact that fails the scorer.

Runs: original (iterative_records.csv) and S2 (iterative_records_S2.csv). "Fails the scorer" = tolerant view
(the artifact MG executed); official_passed is listed too. Class precedence e > d > c > b > a (RULES_A6 s.5).
Writes:
  work/a6_dossier/<run>__<model>__<task>.txt   LOCAL ONLY (contains artifact text and MG log lines)
  final_artifact_classes_auto.csv              labels and values only (basis = auto)
The reviewed file final_artifact_classes.csv (basis = reviewed) is written after reading the dossiers.
Usage: /usr/bin/python3 -I -B a6_classify.py
"""
from __future__ import annotations

import csv
import json
import os
import re
import sys
from pathlib import Path

I = Path("<HTB_RESTORE>/iterative")
sys.path.insert(0, str(I / "scripts"))
import a6_common as c  # noqa: E402

DOSSIER = I / "work/a6_dossier"
CARDS = I / "runs/A6_cards"
REQ_PROC = {"mg_basic_001": "p p > e+ e-", "mg_basic_002": "p p > t t~", "mg_basic_003": "p p > h j",
            "mg_workflow_005": "p p > t t~"}
REQ_DEF = "g u c d s u~ c~ d~ s~"  # mg_basic_003 p and j definitions as requested
REQ_SET = {"mg_basic_001": {"ebeam1": 6500, "ebeam2": 6500}, "mg_basic_002": {"ebeam1": 6500, "ebeam2": 6500},
           "mg_basic_003": {"ebeam1": 6500, "ebeam2": 6500},
           "mg_runcard_004": {"nevents": 10000, "iseed": 42, "ebeam1": 6500, "ebeam2": 6500, "ptl": 20, "etal": 2.5},
           "mg_workflow_005": {"nevents": 10000, "iseed": 42, "ebeam1": 6500, "ebeam2": 6500}}
RC_LINE = re.compile(r"^\s*(?P<value>[^=!#]*?)\s*=\s*(?P<name>[^=!#\s]+)\s*(?:[!#].*)?$")
COLS = ["model", "task", "run", "attempt", "class", "detail", "basis", "card_source", "tolerant_passed",
        "official_passed", "tolerant_failed_pass_critical"]


def parse_card(text: str) -> dict:
    if "<MGRunCard>" in text:
        text = text.split("<MGRunCard>", 1)[1].split("</MGRunCard>", 1)[0]
    out = {}
    for ln in text.splitlines():
        if ln.lstrip().startswith("#"):
            continue
        m = RC_LINE.match(ln)
        if m and m.group("name").lower() not in out:
            out[m.group("name").lower()] = m.group("value").strip()
    return out


def lab(root: Path) -> str:
    return "card capture re-execution" if "A6_cards" in str(root) else "kept from the A6 execution"


def card_for(task: str, a: Path, kept_root: Path | None) -> tuple[dict, str]:
    if task == "mg_runcard_004" and (a / "mg/run_card_used.dat").exists():
        return parse_card((a / "mg/run_card_used.dat").read_text()), "run_card_used.dat (harness)"
    for root in [p for p in (a / "mg/kept_cards", kept_root) if p is not None]:
        if not root.exists():
            continue
        banners = sorted(root.glob("**/Events/*/*banner.txt"))
        if banners:
            return parse_card(banners[-1].read_text(errors="replace")), f"banner ({lab(root)})"
        cards = sorted(root.glob("**/Cards/run_card.dat"))
        if cards:
            return parse_card(cards[0].read_text(errors="replace")), f"run_card.dat ({lab(root)})"
    return {}, "none"


def num(v):
    try:
        return float(str(v).replace("d", "e").replace("D", "e"))
    except ValueError:
        return None


def norm(s: str) -> str:
    return " ".join(s.split())


def cmd_lines(art: str, log: str) -> list[str]:
    rejected = {m.group(1).strip() for m in re.finditer(r'Command "(.*)" not recognized', log)}
    out = []
    for ln in art.splitlines():
        s = ln.split("#")[0].strip()
        if s and c.MG_CMD.match(s) and s not in rejected:
            out.append(s)
    return out


def proc_category(gen: str, req: str) -> str:
    if "," in gen:
        return "decay chain added"
    if "/" in gen or "$" in gen:
        return "particles excluded"
    if re.search(r"\b(QCD|QED)\s*(<=|=|==|\^2)", gen):
        return "coupling-order tag"
    if "[" in gen:
        return "other (NLO tag)"
    return "different final state"


def classify(task: str, row: dict, a: Path, kept_root: Path | None) -> tuple[str, str, str, list[str]]:
    ev = []
    res = json.loads((a / "mg/result.json").read_text()) if (a / "mg/result.json").exists() else {}
    log = c.ANSI.sub("", (a / "mg/mg_log.txt").read_text(errors="replace")) if (a / "mg/mg_log.txt").exists() else ""
    art = (a / "artifact.txt").read_text() if (a / "artifact.txt").exists() else ""
    files = (a / "mg/produced_files.tsv").read_text() if (a / "mg/produced_files.tsv").exists() else ""
    card, src = card_for(task, a, kept_root)
    cmds = cmd_lines(art, log)
    ev += ["executed command lines:"] + [f"  {x}" for x in cmds]
    ev += ["not-recognized lines:"] + [f"  {ln.strip()[:200]}" for ln in log.splitlines() if c.NOT_RECOGNIZED.search(ln)]
    ev += ["process summary lines:"] + [f"  {ln.strip()[:200]}" for ln in log.splitlines()
                                        if re.search(r"processes with|Generated \d+ subprocesses|No amplitudes", ln)]
    ev += ["modify lines:"] + [f"  {ln.strip()[:200]}" for ln in log.splitlines() if "modify parameter" in ln]
    ev += [f"card source: {src}", "card values: " + json.dumps({k: card.get(k) for k in
                                                                ("lpp1", "lpp2", "ebeam1", "ebeam2", "nevents",
                                                                 "iseed", "ptl", "etal")})]
    if not res.get("mg_success"):
        return "e", f"MG error category {res.get('mg_error_category', 'not_run')}", src, ev
    gens = [x for x in cmds if x.startswith("generate") or x.startswith("add process")]
    launched = bool(res.get("events_file_exists"))  # an MG success with `launch` always has events (frozen rule)
    if task != "mg_runcard_004" and not gens:
        return "d", "no process generated", src, ev
    if task != "mg_runcard_004" and not launched:
        return "d", "process generated, no run launched", src, ev
    if task != "mg_runcard_004":
        models = [x.split()[2] for x in cmds if x.startswith("import model") and len(x.split()) > 2]
        if any(not m.lower().startswith("sm") for m in models):
            return "c", f"other (model {models[-1]})", src, ev
        g = norm(re.sub(r"^(generate|add process)\s+", "", gens[0]).split("@")[0])
        if g != REQ_PROC[task]:
            return "c", proc_category(g, REQ_PROC[task]), src, ev
        if task == "mg_basic_003":
            defs = {x.split()[1]: norm(" ".join(x.split("=", 1)[1].split())) for x in cmds
                    if x.startswith("define") and "=" in x and len(x.split()) > 1}
            for p in ("p", "j"):
                if p in defs and set(defs[p].split()) != set(REQ_DEF.split()):
                    return "c", f"other (multiparticle {p} differs)", src, ev
    diffs = []
    if not card:
        src = "default card + logged changes (no card file)"
        card = {"ebeam1": "6500", "ebeam2": "6500"}
        for m_ in re.finditer(r"modify parameter (\w+) of the run_card\.dat to (\S+)", log):
            card[m_.group(1).lower()] = m_.group(2)
    for k, want in REQ_SET[task].items():
        got = num(card.get(k))
        if got is None or abs(got - want) > 1e-9:
            diffs.append(f"{k} requested {want:g}, used {card.get(k, 'absent')}")
    if task == "mg_workflow_005":
        if not re.search(r"pythia8_events|_pythia8_", files):
            diffs.append("shower requested Pythia8, used none")
        if not re.search(r"delphes_events|_delphes_", files):
            diffs.append("detector requested Delphes, used none")
        if re.search(r"_decayed_", files):
            diffs.append("madspin requested OFF, used ON")
    if diffs:
        return "b", "; ".join(diffs), src, ev
    return "a", "failing checks: " + (row.get("tolerant_failed_pass_critical") or "none listed"), src, ev


def main() -> None:
    DOSSIER.mkdir(parents=True, exist_ok=True)
    out_rows = []
    for run, path in (("original", I / "iterative_records.csv"), ("S2", I / "iterative_records_S2.csv")):
        if not path.exists():
            continue
        for r in csv.DictReader(open(path)):
            if r["is_final_attempt"] != "True" or r["tolerant_passed"] == "True":
                continue
            m, t, k = r["model"], r["task"], int(r["attempt"])
            kf = int(c.original_final(m, t)["final_attempt"])
            a = c.attempt_dir(m, t, k, kf)
            kept = CARDS / c.safe(m) / t / f"attempt_{k}" / "mg/kept_cards" if k <= kf else None
            cl, detail, src, ev = classify(t, r, a, kept)
            out_rows.append({"model": m, "task": t, "run": run, "attempt": k, "class": cl, "detail": detail,
                             "basis": "auto", "card_source": src, "tolerant_passed": r["tolerant_passed"],
                             "official_passed": r["official_passed"],
                             "tolerant_failed_pass_critical": r["tolerant_failed_pass_critical"]})
            art = (a / "artifact.txt").read_text() if (a / "artifact.txt").exists() else ""
            (DOSSIER / f"{run}__{c.safe(m)}__{t}.txt").write_text(
                "\n".join([f"{run} {m} {t} attempt {k}", f"auto class {cl}: {detail}",
                           f"tolerant failed pass-critical: {r['tolerant_failed_pass_critical']}",
                           f"MG: success={r['mg_success']} category={r['mg_error_category']}", "--- artifact",
                           art, "--- evidence"] + ev) + "\n")
    out = Path("<DATA_VOLUME>/htb_iterative/top/final_artifact_classes_auto.csv")
    tmp = out.with_name(out.name + ".tmp")
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(out_rows)
    os.replace(tmp, out)
    from collections import Counter
    print("A6.4 auto:", {run: dict(Counter(x["class"] for x in out_rows if x["run"] == run))
                         for run in ("original", "S2")}, "->", out)


if __name__ == "__main__":
    main()
