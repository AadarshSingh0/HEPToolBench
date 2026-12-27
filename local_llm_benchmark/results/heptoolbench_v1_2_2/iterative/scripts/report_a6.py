#!/usr/bin/env python3
"""Section 7 of ITERATIVE_REPORT.md (addendum A6): the stricter success rule S2, defined after the Part A results.

Called by report_iterative.py, whose aggregation and exact Wilcoxon code it reuses (same method). Counts, scores
and labels only. Inputs: iterative_records_S2.csv (A6.3), runs/A6/*/*/unit_final_s2.json (A6.2),
final_artifact_classes.csv (A6.4 reviewed; falls back to final_artifact_classes_auto.csv, marked as such),
runs/A6_cards/capture_summary.json, work/a6_mg5_configuration_guard.jsonl.
Test overrides: environment A6_S2_RECORDS, A6_CLASSES.
"""
from __future__ import annotations

import csv
import json
import os
from collections import Counter
from pathlib import Path

CLASS_NAMES = {"a": "requested physics executed", "b": "setting differs", "c": "process differs",
               "d": "nothing executed", "e": "MG failed"}


def section7(R, cond) -> list[str]:
    I = R.I
    L = ["## 7. Sensitivity: a stricter MG success rule (S2, addendum A6)", "",
         "**S2 was defined after the Part A results were seen.** Section 3 found two blind spots in the frozen success "
         "rule. MG prints `Command ... not recognized`, skips the line and exits normally. And degenerate artifacts "
         "(no MadGraph command, or no applied run-card line) count as successes. In both cases the loop stopped without "
         "feedback. S2 is the frozen rule plus two conditions:",
         "- no log line matches `Command .+ not recognized`;",
         "- the artifact is not degenerate.",
         "",
         "Rule text: RULES_A6.md. Frozen in FREEZE_A6.txt before any A6 model call. This is a sensitivity analysis; the "
         "frozen protocol (sections 1-6) stays the primary result.",
         "",
         "**Replay.** The 50 units were replayed under S2 from the stored logs, with no re-execution. A unit whose "
         "frozen-rule success fails S2 with fewer than 3 attempts used continues the same conversation: the frozen "
         "feedback template is filled with that attempt's MG output, and the loop runs up to the 3-attempt cap. Digests, "
         "generation settings, num_ctx 16384, extraction and the harness are unchanged from A3.", ""]
    p = Path(os.environ.get("A6_S2_RECORDS", I / "iterative_records_S2.csv"))
    if not p.exists():
        return L + ["A6 has not run yet: it is queued after B2 (DECISIONS D11).", ""]
    s2 = list(csv.DictReader(open(p)))
    for v, pre in (("tol", "tolerant"), ("off", "official")):
        for r in s2:
            if R.b(r["is_final_attempt"]) and r["unit_outcome"] in ("mg_success", "attempts_exhausted"):
                cond[v][(r["model"], r["task"])]["C3S2"] = (R.F(r[f"{pre}_score"]), R.b(r[f"{pre}_passed"]))

    # ---- units extended
    finals = {}
    for m in R.MODELS:
        for t in R.TASKS5:
            fp = Path(os.environ.get("A6_RUNS_ROOT", I / "runs/A6")) / R.safe(m) / t / "unit_final_s2.json"
            if fp.exists():
                finals[(m, t)] = json.loads(fp.read_text())
    ext = {k: f for k, f in finals.items() if f.get("extended")}
    cap = [k for k, f in finals.items() if not f.get("extended") and f.get("original_outcome") == "mg_success"
           and f.get("original_final_s2_reason") != "none"]
    other = Counter(f["s2_outcome"] for f in finals.values() if f["s2_outcome"] not in ("mg_success", "attempts_exhausted"))
    added = sum(int(f.get("attempts_added") or 0) for f in ext.values())
    fb = [x for f in ext.values() for x in f.get("feedback_turns", [])]
    fb_nr = [x for x in fb if x["s2_reason"] == "not_recognized"]
    fb_nr_in = sum(1 for x in fb_nr if x["feedback_has_not_recognized_line"])
    L += ["### Units extended", "",
          f"Units with a final S2 record: {len(finals)}/50. Of the 30 frozen-rule MG successes, "
          f"{sum(1 for f in finals.values() if f['original_outcome'] == 'mg_success' and f['original_final_s2_reason'] == 'none')}"
          f" also pass S2. {len(ext)} units were extended, adding {added} attempts. {len(cap)} unit(s) already at the "
          f"3-attempt cap were not extended ({'; '.join(f'{m} {t}' for m, t in cap) or 'none'})."
          + (f" Other outcomes: {dict(other)}." if other else ""),
          f"Feedback turns sent in the extensions: {len(fb)}. For the {len(fb_nr)} turns that followed a "
          f"`not_recognized` S2 failure, {fb_nr_in} contained the not-recognized line itself. The frozen feedback is the "
          "last 60 log lines, so in the others the model saw only the end of a run that looked normal. After a "
          "`degenerate` failure, the feedback shows a run with nothing in it.", "",
          "| model | task | extended from attempt (S2 reason) | attempts added | S2 outcome | final tolerant passed C3 -> C3-S2 | "
          "final tolerant score C3 -> C3-S2 |", "|---|---|---|---:|---|---|---|"]
    for (m, t), f in sorted(ext.items(), key=lambda kv: (R.MODELS.index(kv[0][0]), kv[0][1])):
        c3, c3s = cond["tol"][(m, t)].get("C3"), cond["tol"][(m, t)].get("C3S2")
        L.append(f"| {m} | {t} | {f['extended_from_attempt']} ({f['original_final_s2_reason']}) | {f['attempts_added']} | "
                 f"{f['s2_outcome']} | {c3[1] if c3 else '-'} -> {c3s[1] if c3s else '-'} | "
                 f"{float(c3[0]) if c3 else '-'} -> {float(c3s[0]) if c3s else '-'} |")
    new = [r for r in s2 if r.get("extended_from_attempt") and int(r["attempt"]) > int(r["extended_from_attempt"])]
    ls_new = [r for r in new if R.b(r.get("length_stop"))]
    L += ["", f"New attempts: {len(new)}. Of these, MG success under the frozen rule: "
          f"{sum(R.b(r['mg_success']) for r in new)}; S2 success: {sum(R.b(r['s2_success']) for r in new)}; S2 failure "
          f"reasons: {dict(Counter(r['s2_reason'] for r in new if not R.b(r['s2_success']) and R.b(r['mg_success'])))}; "
          f"`length` stops: {len(ls_new)}"
          + (" (" + "; ".join(f"{r['model']} {r['task']} attempt {r['attempt']}" for r in ls_new) + ")" if ls_new else "")
          + ". Two gemma4:26b units continue from a `length`-stopped attempt, so their message history contains the "
          "empty assistant turn, as A3 would have sent it.", ""]

    # ---- pass counts
    L += ["### Pass counts with C3-S2", "",
          "| condition | view | passes /50 (n) | passes /40 w/o 003 (n) | mean score (5 tasks) | mean score (4 tasks) |",
          "|---|---|---:|---:|---:|---:|"]
    for v, vname in (("tol", "tolerant"), ("off", "official")):
        for C in ("C1", "C2", "C3", "C3S2", "C4"):
            if v == "off" and C == "C4":
                continue
            a5, a4 = R.agg(cond[v], C, R.TASKS5), R.agg(cond[v], C, R.TASKS4)
            L.append(f"| {C.replace('C3S2', 'C3-S2')} | {vname if C != 'C4' else 'official'} | {a5['passes']} ({a5['n']}) | "
                     f"{a4['passes']} ({a4['n']}) | {a5['mean']:.3f} | {a4['mean']:.3f} |")
    L += ["", "Per task (passes out of 10 models; mean score; tolerant, with official in brackets):", "",
          "| task | C3 passes | C3-S2 passes | C3 mean | C3-S2 mean |", "|---|---:|---:|---:|---:|"]
    for t in R.TASKS5:
        a, o = R.agg(cond["tol"], "C3", [t]), R.agg(cond["off"], "C3", [t])
        a2, o2 = R.agg(cond["tol"], "C3S2", [t]), R.agg(cond["off"], "C3S2", [t])
        L.append(f"| {t} | {a['passes']}/{a['n']} [{o['passes']}] | {a2['passes']}/{a2['n']} [{o2['passes']}] | "
                 f"{a['mean']:.3f} [{o['mean']:.3f}] | {a2['mean']:.3f} [{o2['mean']:.3f}] |")
    L += ["", "Per model (passes out of 5 tasks; mean score; tolerant, with official in brackets):", "",
          "| model | C3 passes | C3-S2 passes | C3 mean | C3-S2 mean |", "|---|---:|---:|---:|---:|"]
    for m in R.MODELS:
        a, o = R.agg(cond["tol"], "C3", R.TASKS5, [m]), R.agg(cond["off"], "C3", R.TASKS5, [m])
        a2, o2 = R.agg(cond["tol"], "C3S2", R.TASKS5, [m]), R.agg(cond["off"], "C3S2", R.TASKS5, [m])
        L.append(f"| {m} | {a['passes']}/{a['n']} [{o['passes']}] | {a2['passes']}/{a2['n']} [{o2['passes']}] | "
                 f"{a['mean']:.3f} [{o['mean']:.3f}] | {a2['mean']:.3f} [{o2['mean']:.3f}] |")
    flips = [(m, t) for m in R.MODELS for t in R.TASKS5 if "C3" in cond["tol"][(m, t)] and "C3S2" in cond["tol"][(m, t)]
             and cond["tol"][(m, t)]["C3"][1] != cond["tol"][(m, t)]["C3S2"][1]]
    gains = [x for x in flips if cond["tol"][x]["C3S2"][1]]
    L += ["", f"From C3 to C3-S2 (tolerant), {len(gains)} units gained a pass "
          f"({'; '.join(f'{m} {t}' for m, t in gains) or 'none'}) and {len(flips) - len(gains)} lost one "
          f"({'; '.join(f'{m} {t}' for m, t in flips if (m, t) not in gains) or 'none'}).", ""]

    # ---- tests
    L += ["### Exact one-sided Wilcoxon tests (same method as section 2)", ""]
    for tasks, tl in ((R.TASKS5, "5 tasks"), (R.TASKS4, "4 tasks, without mg_basic_003")):
        for v, vname in (("tol", "tolerant C1-C3"), ("off", "official C1-C3")):
            L += [f"**{tl}, {vname}:**", "", "| comparison | models | pass fraction | mean score |", "|---|---:|---|---|"]
            for Ca, Cb in (("C3S2", "C2"), ("C3S2", "C1"), ("C4", "C3S2"), ("C3S2", "C3")):
                used, pf, ms = R.model_metrics(cond[v], Ca, Cb, tasks)
                lab = f"{Ca} > {Cb}".replace("C3S2", "C3-S2")
                if not used:
                    L.append(f"| {lab} | 0 | n/a | n/a |")
                    continue
                L.append(f"| {lab} | {len(used)} | {R.fmt_p(R.wtest(*pf))} | {R.fmt_p(R.wtest(*ms))} |")
            L.append("")
    L += ["The C3-S2 > C3 row is extra. It isolates the effect of the stricter rule on the same units.", ""]

    # ---- classes
    cp = Path(os.environ.get("A6_CLASSES", I / "final_artifact_classes.csv"))
    basis_note = ""
    if not cp.exists():
        cp = I / "final_artifact_classes_auto.csv"
        basis_note = (" **These are the automatic draft classes (basis `auto`), not yet reviewed by reading each "
                      "response, MG log and card.**")
    L += ["### Classes of final failing artifacts (A6.4)", "",
          "Every final artifact that fails the scorer in the tolerant view gets exactly one class, decided in the order "
          "e > d > c > b > a (RULES_A6.md section 5). (d) follows the addendum literally (no process generated, or "
          "no run launched), so a process card that generates the right process but never launches a run is (d). Its "
          "detail says so, so it can be counted separately. Classes (a) and (b) therefore describe launched runs only:",
          "- (a) requested physics executed;",
          "- (b) a setting differs from the request;",
          "- (c) a different process;",
          "- (d) nothing executed;",
          "- (e) MG failed.",
          "",
          "For original attempts, settings are confirmed from the run card that a card-capture re-execution of the "
          "stored artifact produced, since the original run directories were deleted. For A6 attempts they come from "
          "the card kept from the execution itself." + basis_note, ""]
    if not cp.exists():
        return L + ["The classification has not been run yet.", ""]
    cls = list(csv.DictReader(open(cp)))
    ap = I / "final_artifact_classes_auto.csv"
    if not basis_note and ap.exists() and all(r.get("basis") == "reviewed" for r in cls):
        key = lambda r: (r["model"], r["task"], r["run"], r["attempt"])  # noqa: E731
        auto = {key(r): r["class"] for r in csv.DictReader(open(ap))}
        changed = sum(1 for r in cls if auto.get(key(r)) != r["class"])
        L += [f"All {len(cls)} classes were reviewed by hand (basis `reviewed`) from each artifact's local evidence file: the extracted artifact, the executed MG commands, the not-recognized and process-summary lines of the MG log, and the card values. "
              f"The review changed {changed} of the automatic draft classes"
              + ("." if not changed else "; the reason is given in `detail`."), ""]
    L += ["| run | failing finals | (a) | (b) | (c) | (d) | (e) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for run in ("original", "S2"):
        cc = Counter(r["class"] for r in cls if r["run"] == run)
        L.append(f"| {run} | {sum(cc.values())} | " + " | ".join(str(cc.get(k, 0)) for k in "abcde") + " |")
    L += ["", "Details for (b), (c) and (d), per run (one count per artifact):", "",
          "| run | class | detail | artifacts |", "|---|---|---|---:|"]
    for run in ("original", "S2"):
        for k in "bcd":
            for d, n in sorted(Counter(r["detail"] for r in cls if r["run"] == run and r["class"] == k).items()):
                L.append(f"| {run} | ({k}) {CLASS_NAMES[k]} | {d} | {n} |")
    cs = I / "runs/A6_cards/capture_summary.json"
    if cs.exists():
        s = json.loads(cs.read_text())
        same = sum(1 for x in s.values() if x["mg_success_capture"] == x["mg_success_original"])
        L += ["", f"Card capture: {len(s)} original final artifacts (MG success with a launched run, failing the "
              "scorer) were re-executed, MG only, for the run card that MG uses. "
              f"{same}/{len(s)} reproduced the original MG success flag; "
              f"{sum(1 for x in s.values() if x['n_cards'])} produced card files."]
    g = I / "work/a6_mg5_configuration_guard.jsonl"
    n_g = sum(1 for _ in open(g)) if g.exists() else 0
    L += ["", f"MG configuration guard: {n_g} change(s) to the install configuration were detected after A6 "
          "executions and restored (DECISIONS D11).", ""]
    return L
