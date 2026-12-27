#!/usr/bin/env python3
"""Step A5: write iterative/ITERATIVE_REPORT.md from iterative_records.csv (A4) and the symmetric records.

Counts, scores, hashes and short labels only; no response text. Works on partial data (reports what is there).
Conditions per (model, task):
  C1 native one-shot (symmetric_records_c8c9.csv, native side; tolerant headline, official secondary)
  C2 docs, first attempt (attempt 1)
  C3 docs + up to two MG-feedback corrections (the unit's final attempt; only finished units)
  C4 structured, official (symmetric_records_c8c9.csv, paired structured task)
Tests: exact one-sided sign-flip Wilcoxon over models (same method as the symmetric and ablation analyses).
Usage: /usr/bin/python3 -I -B report_iterative.py
"""
from __future__ import annotations

import csv
import json
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from pathlib import Path

I = Path("<HTB_RESTORE>/iterative")
R = Path("<HTB_RESTORE>")
MODELS = ["gemma3:4b", "gemma4:26b", "granite4:32b-a9b-h", "llama3.3:70b", "phi4:14b", "qwen2.5-coder:14b",
          "qwen2.5-coder:7b", "qwen3-coder-next:Q4_K_M", "qwen3.5:27b", "qwen3:8b"]
TASKS5 = ["mg_basic_001", "mg_basic_002", "mg_basic_003", "mg_runcard_004", "mg_workflow_005"]
TASKS4 = [t for t in TASKS5 if t != "mg_basic_003"]
PAIR = {"mg_basic_001": "mg_structured_001", "mg_basic_002": "mg_structured_002", "mg_basic_003": "mg_structured_003",
        "mg_runcard_004": "mg_runcard_structured_004", "mg_workflow_005": "mg_workflow_structured_005"}
IST = timezone(timedelta(hours=5, minutes=30))
NUM_CTX = 16384
# optional overrides for test renders: report_iterative.py [records.csv] [out.md]
import sys  # noqa: E402
RECORDS = Path(sys.argv[1]) if len(sys.argv) > 1 else I / "iterative_records.csv"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else I / "ITERATIVE_REPORT.md"

CAT = {}
for k in ("ebeam1_6500", "ebeam2_6500", "wrong_or_missing_ebeam1", "wrong_or_missing_ebeam2"):
    CAT[k] = "beam energy"
for k in ("uses_invalid_beamenergies_command", "uses_invalid_beam1_beam2_commands"):
    CAT[k] = "beam-energy command syntax"
for k in ("correct_process", "missing_or_wrong_process"):
    CAT[k] = "process"
for k in ("missing_generate_keyword", "uses_arrow_instead_of_madgraph_gt", "uses_process_keyword",
          "uses_tbar_instead_of_t_tilde", "uses_words_instead_of_madgraph_antiparticle", "uses_jet_word_instead_of_j",
          "invalid_initial_state_pp_compact", "uses_non_madgraph_process_assignment", "uses_standalone_process_keyword"):
    CAT[k] = "process syntax"
for k in ("has_output_dy_ee", "has_valid_output_directory", "has_output_hj", "has_output"):
    CAT[k] = "output directory"
for k in ("correct_proton_definition", "correct_jet_definition"):
    CAT[k] = "multiparticle definition"
CAT.update({"nevents_10000": "number of events", "iseed_42": "random seed", "ptl_20": "lepton pT cut",
            "etal_2p5": "lepton eta cut", "imports_sm": "model import", "has_launch": "launch",
            "shower_pythia8": "shower", "wrong_or_missing_shower": "shower", "detector_delphes": "detector",
            "wrong_or_missing_detector": "detector", "madspin_off": "MadSpin", "wrong_or_missing_madspin": "MadSpin"})
for k in ("includes_markdown_fence", "includes_explanation_not_file_only", "includes_reasoning_or_chat_tags",
          "echoes_prompt", "uses_interactive_madgraph_prompt", "punctuation_after_launch", "uses_semicolon_syntax"):
    CAT[k] = "output format"
for k in ("uses_set_commands_instead_of_run_card_assignments", "includes_process_card_commands",
          "no_parseable_run_card_assignments"):
    CAT[k] = "run-card format"

MG_CMD = re.compile(r"^\s*(import|define|generate|add|output|launch|set|shower|detector|madspin|analysis|done|0)\b")


def b(x) -> bool:
    return str(x) == "True"


def F(x) -> Fraction:
    return Fraction(str(x)) if str(x) not in ("", "None") else None


def safe(name: str) -> str:
    return "".join(c if c.isalnum() or c in "._-" else "_" for c in name)


# ---------------------------------------------------------------- exact sign-flip Wilcoxon (symmetric_stats.py)
def midranks(vals):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [Fraction(0)] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = Fraction(i + j + 2, 2)
        i = j + 1
    return ranks


def signflip_exact(nz):
    r2 = [int(2 * r) for r in midranks([abs(d) for d in nz])]
    obs2 = sum(v for v, d in zip(r2, nz) if d > 0)
    counts = [1] + [0] * sum(r2)
    for v in r2:
        counts = [counts[s] + (counts[s - v] if s >= v else 0) for s in range(len(counts))]
    return Fraction(obs2, 2), Fraction(sum(counts[obs2:]), 2 ** len(nz))


def wtest(a, b_):
    """One-sided: a > b. Returns W+, p, improve/equal/worse."""
    d = [x - y for x, y in zip(a, b_)]
    nz = [x for x in d if x != 0]
    out = {"n": len(d), "improve": sum(x > 0 for x in d), "equal": sum(x == 0 for x in d),
           "worse": sum(x < 0 for x in d)}
    if nz:
        w, p = signflip_exact(nz)
        out.update(W=float(w), p=float(p), p_frac=str(p))
    else:
        out.update(W=0.0, p=1.0, p_frac="1")
    return out


# ---------------------------------------------------------------- data
def load():
    recs = list(csv.DictReader(open(RECORDS))) if RECORDS.exists() else []
    sym = list(csv.DictReader(open(R / "symmetric/symmetric_records_c8c9.csv")))
    cond = {v: defaultdict(dict) for v in ("tol", "off")}  # cond[view][(m,t)][C] = (score, passed)
    for r in sym:
        if r["model"] not in MODELS:
            continue
        if r["side"] == "native" and r["task_id"] in TASKS5 and b(r["available"]):
            cond["tol"][(r["model"], r["task_id"])]["C1"] = (F(r["tolerant_score"]), b(r["tolerant_passed"]))
            cond["off"][(r["model"], r["task_id"])]["C1"] = (F(r["official_score"]), b(r["official_passed"]))
        for t, s in PAIR.items():
            if r["task_id"] == s and r["side"] == "structured" and b(r["available"]):
                for v in ("tol", "off"):
                    cond[v][(r["model"], t)]["C4"] = (F(r["official_score"]), b(r["official_passed"]))
    for r in recs:
        if r["attempt"] in ("", "0"):
            continue
        key = (r["model"], r["task"])
        for v, pre in (("tol", "tolerant"), ("off", "official")):
            val = (F(r[f"{pre}_score"]), b(r[f"{pre}_passed"]))
            if r["attempt"] == "1":
                cond[v][key]["C2"] = val
            if b(r["is_final_attempt"]) and r["unit_outcome"] in ("mg_success", "attempts_exhausted"):
                cond[v][key]["C3"] = val
    return recs, sym, cond


def agg(cond_v, C, tasks, models=MODELS):
    vals = [cond_v[(m, t)][C] for m in models for t in tasks if C in cond_v[(m, t)]]
    n = len(vals)
    return {"n": n, "passes": sum(p for _, p in vals),
            "mean": float(sum(s for s, _ in vals) / n) if n else float("nan")}


def per_model(cond_v, C, tasks, m):
    vals = [cond_v[(m, t)][C] for t in tasks if C in cond_v[(m, t)]]
    return vals


def model_metrics(cond_v, Ca, Cb, tasks):
    """Per model, on the tasks available in both conditions: pass fraction and mean score."""
    a_pf, b_pf, a_ms, b_ms, used = [], [], [], [], []
    for m in MODELS:
        ts = [t for t in tasks if Ca in cond_v[(m, t)] and Cb in cond_v[(m, t)]]
        if not ts:
            continue
        used.append((m, len(ts)))
        A = [cond_v[(m, t)][Ca] for t in ts]
        B = [cond_v[(m, t)][Cb] for t in ts]
        a_pf.append(Fraction(sum(p for _, p in A), len(ts)))
        b_pf.append(Fraction(sum(p for _, p in B), len(ts)))
        a_ms.append(sum(s for s, _ in A) / len(ts))
        b_ms.append(sum(s for s, _ in B) / len(ts))
    return used, (a_pf, b_pf), (a_ms, b_ms)


# ---------------------------------------------------------------- artifact parsing (local, counts only)
def artifact_text(m, t, k):
    p = I / "runs/A" / safe(m) / t / f"attempt_{k}" / "artifact.txt"
    return p.read_text() if p.exists() else ""


def values(text, name):
    out = []
    for ln in text.splitlines():
        s = ln.split("#")[0].split("!")[0]
        mm = re.match(rf"\s*set\s+(?:run_card\s+)?{name}\s*=?\s*(\S+)", s, re.I)
        if mm:
            out.append(mm.group(1))
            continue
        mm = re.match(rf"\s*(\S+)\s*=\s*{name}\s*$", s, re.I)
        if mm:
            out.append(mm.group(1))
    return out


def imported_models(text):
    return [ln.split()[2] for ln in text.splitlines()
            if len(ln.split()) >= 3 and ln.split()[0] == "import" and ln.split()[1] == "model"]


def RECHECK_TEXT():
    p = Path("<DATA_VOLUME>/htb_iterative/recheck_timeout.log")
    lines = [ln.split() for ln in p.read_text().splitlines() if ln[:1].isdigit()]
    if not lines:
        return "still running when this report was generated."
    k, ok, cat, rt = lines[-1][:4]
    if ok == "True":
        return (f"it finished in {rt} s with MG success. So the original \"did not finish within 45 minutes\" "
                "came from the drift and disk conditions, not from the answer. See DECISIONS for how the unit was handled.")
    return (f"it again ended as `{cat}` after {rt} s. So the timeout is a property of the answer (an NLO integration), "
            "not of the drift.")


def mglog(r):
    p = I / "runs/A" / safe(r["model"]) / r["task"] / f"attempt_{r['attempt']}" / "mg" / "mg_log.txt"
    return p.read_text(errors="replace") if p.exists() else ""


def degenerate(r, text):
    if r["task"] == "mg_runcard_004":
        return str(r.get("mg_rc_lines_applied")) == "0"
    return not any(MG_CMD.match(ln) for ln in text.splitlines())


# ---------------------------------------------------------------- report
def fmt_p(t):
    return f"W+ = {t['W']:g}, p = {t['p']:.4g} (exact {t['p_frac']}); improve/equal/worse {t['improve']}/{t['equal']}/{t['worse']}"


def main():
    recs, sym, cond = load()
    L = []
    now = datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")
    units = {(r["model"], r["task"]): r["unit_outcome"] for r in recs}
    outcomes = Counter(units.values())
    finished = sum(v in ("mg_success", "attempts_exhausted") for v in units.values())
    L += ["# ITERATIVE_REPORT: native baseline with MadGraph documentation and execution feedback (R1 M2)", "",
          f"Generated {now} by scripts/report_iterative.py from iterative_records.csv (A4) and "
          "symmetric/symmetric_records_c8c9.csv. Counts, scores, hashes and labels only; responses and MG logs stay local "
          "under runs/.", "",
          f"**Status:** {finished}/50 units finished. Unit outcomes: "
          + ", ".join(f"{k} {v}" for k, v in sorted(outcomes.items())) + ".", ""]
    if finished < 50:
        L += ["**This report is partial.** The tables below use the units that are finished. Every test uses, per model, "
              "only the tasks available in both conditions.", ""]

    # ---- A0 / A1 / A2
    L += ["## A0. Environment", "",
          "| item | value |", "|---|---|",
          "| MadGraph5_aMC@NLO | 3.5.12 (2025-10-30), /opt/MG5_aMC |",
          "| Pythia8 | 8.316 (HEPTools, MG interface) |", "| Delphes | 3.5.1 |",
          "| Python for MG | /opt/Mad_env/bin/python3, 3.12.3 |",
          "| CPU / RAM | Intel i7-10700 (8 cores, 16 threads), 62 GB |",
          "| Ollama | 0.32.13 at host B (canonical runs: host A), shared with another job during the run (DECISIONS D4) |",
          "| Model digests | all 10 equal to the canonical July digests (runs/A/model_status.json) |",
          "| Scorers | v1.2.2 working copy with C1-C9 (patch <PATCH_DIR>/v122_scorers.patch) |", ""]
    sm = I / "work/smoke_results.json"
    if sm.exists():
        L += ["## A1. Harness smoke test (reference answers)", "",
              "| task | MG success | category | runtime (s) | events file | error lines |", "|---|---|---|---:|---|---:|"]
        for t, res in sorted(json.loads(sm.read_text()).items()):
            L.append(f"| {t} | {res['mg_success']} | {res['mg_error_category']} | {res['runtime_s']} | "
                     f"{res['events_file_exists']} | {res['n_error_hits']} |")
        L += ["", "mg_basic_003 fails as expected: `generate p p > h j` with `import model sm` gives "
              "`NoDiagramException : No amplitudes generated` (MG exit code 0, caught by the log patterns). The other four "
              "references succeed after the A1 harness fix in DECISIONS D2. The workflow reference ran Pythia8 and Delphes.", ""]
        sp = I / "work/smoke_post2_results.json"
        if sp.exists():
            post = json.loads(sp.read_text())
            a1 = json.loads(sm.read_text())
            same = all(post[t]["mg_success"] == a1[t]["mg_success"] and
                       post[t]["mg_error_category"] == a1[t]["mg_error_category"] for t in post)
            L += ["**Post-run check of the MG install (DECISIONS D9).** The run_all.sh check (runs/smoke_post, 04:39) was "
                  "inconclusive: four references failed with \"No space left on device\". Two things combined. The main disk "
                  "had filled at 03:55 because of a system snap refresh (D7). And phi4:14b's workflow answers contained "
                  "`set cluster_temp_path /tmp/mg5_temp`, which MG saved into the shared install configuration "
                  "(00:05-00:43 IST), so every later launch staged its job files in /tmp. That option was reset to its "
                  "default, and the check was repeated (runs/smoke_post2): outcomes "
                  f"{'identical to A1' if same else 'DIFFERENT from A1'} ("
                  + ", ".join(f"{t} {post[t]['mg_success']} {post[t]['mg_error_category']} {post[t]['runtime_s']} s"
                              for t in sorted(post)) + "). No A3 MG log contains \"No space left\".", ""]
    fz = (I / "FREEZE.txt").read_text().splitlines()
    L += ["## A2. Frozen protocol", "",
          f"FREEZE.txt ({[x for x in fz if 'frozen_at_utc' in x][0].split()[-1]}) holds the sha256 of docs_block.txt, "
          "prompt_template.txt, feedback_template.txt, RULES.md and the ten rendered prompts. "
          + [x for x in fz if "docs_block.txt:" in x][0].lstrip("# ") + ".", ""]
    # docs tokens per model: first-turn prompt_eval minus canonical native prompt_eval (main suite)
    canon = {}
    ca = I / "context_audit.csv"
    for r in csv.DictReader(open(ca)):
        if r["dataset"] == "main" and r["task_id"] in TASKS5 and r["prompt_eval_count"]:
            canon[(r["deployment"], r["task_id"])] = int(float(r["prompt_eval_count"]))
    rows = []
    for m in MODELS:
        d = [int(float(r["prompt_eval_count"])) - canon[(m, r["task"])] for r in recs
             if r["model"] == m and r["attempt"] == "1" and r["prompt_eval_count"] and (m, r["task"]) in canon]
        if d:
            rows.append(f"| {m} | {statistics.median(d):g} | {min(d)}-{max(d)} |")
    if rows:
        L += ["Docs-block size in each model's tokens is the first-turn prompt_eval_count minus the canonical native "
              "prompt_eval_count for the same task. Both endpoints wrap the prompt in the model's chat template, so the "
              "difference is the docs block plus one blank line, up to a token or two at the boundary.", "", "| model | docs tokens (median of tasks) | range |", "|---|---:|---|"] + rows + [""]

    # ---- 1. pass counts
    L += ["## 1. Pass counts", "",
          "C1 is native one-shot (canonical main run). C2 is docs, first attempt. C3 is docs plus up to two corrections, "
          "using the final attempt. C4 is structured (official). The headline view is tolerant for C1-C3; C4 is always "
          "official, since its scorer already cleans the response.", "",
          "| condition | view | passes /50 (n) | passes /40 w/o 003 (n) | mean score (5 tasks) | mean score (4 tasks) |",
          "|---|---|---:|---:|---:|---:|"]
    for v, vname in (("tol", "tolerant"), ("off", "official")):
        for C in ("C1", "C2", "C3", "C4"):
            if v == "off" and C == "C4":
                continue
            a5, a4 = agg(cond[v], C, TASKS5), agg(cond[v], C, TASKS4)
            L.append(f"| {C} | {vname if C != 'C4' else 'official'} | {a5['passes']} ({a5['n']}) | {a4['passes']} ({a4['n']}) "
                     f"| {a5['mean']:.3f} | {a4['mean']:.3f} |")
    L += ["", "### Per task (passes out of 10 models; tolerant C1-C3, official C4; official C1-C3 in brackets)", "",
          "| task | C1 | C2 | C3 | C4 |", "|---|---:|---:|---:|---:|"]
    for t in TASKS5:
        cells = []
        for C in ("C1", "C2", "C3", "C4"):
            a = agg(cond["tol"], C, [t])
            o = agg(cond["off"], C, [t])
            cells.append(f"{a['passes']}/{a['n']}" + (f" [{o['passes']}]" if C != "C4" else ""))
        L.append(f"| {t} | " + " | ".join(cells) + " |")
    L += ["", "### Per model (passes out of 5 tasks; tolerant C1-C3, official C4; mean score C3 tolerant)", "",
          "| model | C1 | C2 | C3 | C4 | C3 mean score | attempts used (per task 001..005) |",
          "|---|---:|---:|---:|---:|---:|---|"]
    for m in MODELS:
        cells = []
        for C in ("C1", "C2", "C3", "C4"):
            a = agg(cond["tol"], C, TASKS5, [m])
            cells.append(f"{a['passes']}/{a['n']}")
        a3 = agg(cond["tol"], "C3", TASKS5, [m])
        au = []
        for t in TASKS5:
            rr = [r for r in recs if r["model"] == m and r["task"] == t and b(r["is_final_attempt"])]
            au.append(rr[0]["attempt"] if rr else "-")
        L.append(f"| {m} | " + " | ".join(cells) + f" | {a3['mean']:.3f} | {' '.join(au)} |")

    flips = [(m, t) for m in MODELS for t in TASKS5 if "C2" in cond["tol"][(m, t)] and "C3" in cond["tol"][(m, t)]
             and cond["tol"][(m, t)]["C2"][1] != cond["tol"][(m, t)]["C3"][1]]
    gains = [x for x in flips if cond["tol"][x]["C3"][1]]
    L += ["", f"**Corrections did not add passes.** From C2 to C3 (tolerant), {len(gains)} units gained a pass and "
          f"{len(flips) - len(gains)} lost one ({'; '.join(f'{m} {t}' for m, t in flips if (m, t) not in gains) or 'none'}). "
          "The loss is qwen3.5:27b mg_basic_002. Its first answer passes the scorer in both views, but MG crashed on its "
          "`edit run_card` line inside the launch dialog (`IndexError`, a genuine MG failure, not a harness or "
          "environment problem). The correction was a 14-character answer that MG ran as a degenerate success. This is "
          "the only record in Part A where the scorer passes an answer that MG rejects.", ""]

    # ---- 2. tests
    L += ["", "## 2. Exact one-sided Wilcoxon signed-rank tests over models", "",
          "This is the same exact sign-flip method as in the symmetric and ablation analyses: midranks of |d|, zeros dropped, "
          "and an exact enumeration of the sign flips (no normal approximation). The alternative is that the first "
          "condition is higher. The unit is the model, with per-model pass fraction and mean score over the tasks "
          "available in both conditions.", ""]
    for tasks, tl in ((TASKS5, "5 tasks"), (TASKS4, "4 tasks, without mg_basic_003")):
        for v, vname in (("tol", "tolerant C1-C3"), ("off", "official C1-C3")):
            L += [f"**{tl}, {vname}:**", "", "| comparison | models | pass fraction | mean score |", "|---|---:|---|---|"]
            for Ca, Cb in (("C3", "C1"), ("C3", "C2"), ("C4", "C3")):
                used, pf, ms = model_metrics(cond[v], Ca, Cb, tasks)
                if not used:
                    L.append(f"| {Ca} > {Cb} | 0 | n/a | n/a |")
                    continue
                L.append(f"| {Ca} > {Cb} | {len(used)} | {fmt_p(wtest(*pf))} | {fmt_p(wtest(*ms))} |")
            L.append("")

    # ---- 3. silent failures
    fin = [r for r in recs if b(r.get("is_final_attempt")) and r["unit_outcome"] in ("mg_success", "attempts_exhausted")]
    silent, degen = [], []
    for r in fin:
        if b(r["mg_success"]) and not b(r["tolerant_passed"]):
            txt = artifact_text(r["model"], r["task"], r["attempt"])
            (degen if degenerate(r, txt) else silent).append((r, txt))
    L += ["## 3. Silent failures", "",
          f"A silent failure is a final artifact that MadGraph ran successfully but that fails a pass-critical check "
          f"(tolerant view). There are {len(silent)} of them among {len(fin)} finished units. Another {len(degen)} "
          f"MG-successful final artifacts are degenerate: no MadGraph command for 001/002/003/005, or no applied run-card "
          f"line for 004. RULES.md describes these, and they are counted separately.", ""]
    if degen:
        L += ["Degenerate MG successes (final attempts), described by length only, not content:", "",
              "| model | task | final attempt | artifact chars | done_reason | kind |", "|---|---|---:|---:|---|---|"]
        for r, txt in degen:
            kind = ("no applied run-card line" if r["task"] == "mg_runcard_004" else
                    "empty artifact" if not txt.strip() else "no MadGraph command")
            L.append(f"| {r['model']} | {r['task']} | {r['attempt']} | {r['artifact_chars']} | {r['done_reason']} | {kind} |")
        L.append("")
    if silent:
        cat_art, chk = Counter(), Counter()
        for r, _ in silent:
            fails = [x for x in r["tolerant_failed_pass_critical"].split("|") if x]
            chk.update(fails)
            cat_art.update({CAT.get(x, x) for x in fails})
        bycount = lambda cn: sorted(cn.items(), key=lambda kv: (-kv[1], kv[0]))  # noqa: E731  deterministic ties
        L += ["| category | artifacts failing it |", "|---|---:|"] + \
             [f"| {c} | {n} |" for c, n in bycount(cat_art)] + ["",
             "| failing check | count |", "|---|---:|"] + [f"| `{c}` | {n} |" for c, n in bycount(chk)] + [""]
        beam = Counter()
        for r, txt in silent:
            if "ebeam" not in r["tolerant_failed_pass_critical"]:
                continue
            lines = [ln.split("#")[0].split("!")[0].strip() for ln in txt.splitlines()]
            eb = [ln for ln in lines if re.search(r"ebeam[12]", ln, re.I)]
            if not eb:
                beam["no beam-energy line at all"] += 1
            elif all(re.match(r"^\S+\s*=\s*ebeam[12]\s*$", ln, re.I) for ln in eb):
                if b(r["mg_events_file_exists"]):
                    beam["run-card assignment `<value> = ebeamN` in the MG script, run launched (MG prints `Command ... "
                         "not recognized`, no error line, and the run uses the default card's 6500 GeV beams)"] += 1
                else:
                    beam["run-card assignment `<value> = ebeamN` in the MG script, no launch (MG skips the line and only "
                         "generates the process and writes the default cards; no run takes place)"] += 1
            else:
                beam["`set ebeamN` with another value or syntax"] += 1
        if beam:
            L += ["How the beam-energy checks fail in the silent failures (one count per artifact):", "",
                  "| pattern | artifacts |", "|---|---:|"] + [f"| {k} | {n} |" for k, n in sorted(beam.items(), key=lambda kv: (-kv[1], kv[0]))] + [
                  "", "The run-card-assignment case is a blind spot of the frozen success rule: MG rejects the line with "
                  "\"not recognized\", which matches none of the error patterns. Where the script launches a run, the run "
                  "then proceeds with the default 6500 GeV beams. Where it has no `launch`, nothing is run at all; MG only "
                  "generates the process and writes the default cards. Either way MG 'succeeds' while the answer's own "
                  "beam setting was never applied, and the scorer correctly fails it.", ""]
        vals = Counter()
        TARGET = {"nevents": 10000.0, "iseed": 42.0, "ptl": 20.0, "etal": 2.5}
        for r, txt in silent:
            fails = r["tolerant_failed_pass_critical"]
            for name in TARGET:
                if name in fails:
                    for v in values(txt, name):
                        try:
                            ok = abs(float(v) - TARGET[name]) < 1e-9
                        except ValueError:
                            ok = False
                        vals[(f"{name} = {v}", "correct value, line not in an applied syntax" if ok else "wrong value")] += 1
        if vals:
            L += ["Values on the other failing parameter lines (one count per line):", "",
                  "| value | kind | count |", "|---|---|---:|"] + \
                 [f"| {k} | {kind} | {n} |" for (k, kind), n in vals.most_common()] + [""]
        nr = [r for r in fin if b(r["mg_success"]) and "not recognized" in mglog(r)]
        L += [f"**The \"not recognized\" blind spot is general.** {len(nr)} of the "
              f"{sum(b(r['mg_success']) for r in fin)} MG-successful final artifacts have at least one command that MG "
              f"answered with `Command ... not recognized` and skipped, without an error line. "
              f"{sum(not b(r['tolerant_passed']) for r in nr)} of them fail the scorer.", ""]
        by = Counter((r["model"], r["task"]) for r, _ in silent)
        L += ["Silent failures per task: " + ", ".join(f"{t} {sum(n for (m, tt), n in by.items() if tt == t)}"
                                                       for t in TASKS5) + ".", ""]

    # ---- 4. attempts and MG errors
    au = Counter(r["attempt"] for r in fin)
    oc = Counter(r["unit_outcome"] for r in fin)
    first = {(r["model"], r["task"]): r for r in recs if r["attempt"] == "1"}
    fixed = Counter()
    for r in fin:
        f1 = first.get((r["model"], r["task"]))
        if f1 and not b(f1["mg_success"]) and r["unit_outcome"] == "mg_success":
            fixed[f1["mg_error_category"]] += 1
    never = Counter(r["mg_error_category"] for r in fin if r["unit_outcome"] == "attempts_exhausted")
    never_first = Counter(first[(r["model"], r["task"])]["mg_error_category"] for r in fin
                          if r["unit_outcome"] == "attempts_exhausted" and (r["model"], r["task"]) in first)
    L += ["## 4. Attempts used and MG errors", "",
          f"Finished units: {len(fin)}. Attempts used: " + ", ".join(f"{k}: {au.get(k, 0)}" for k in ("1", "2", "3"))
          + f". Ended with an MG success: {oc.get('mg_success', 0)} ({oc.get('mg_success', 0) - len(degen)} "
          f"non-degenerate + {len(degen)} degenerate, section 3); three attempts without an MG success: "
          f"{oc.get('attempts_exhausted', 0)}.", "",
          "| MG error category | attempt-1 errors fixed later | never fixed (category at attempt 3) | never fixed (category at attempt 1) |",
          "|---|---:|---:|---:|"]
    for c in sorted(set(fixed) | set(never) | set(never_first)):
        L.append(f"| {c} | {fixed.get(c, 0)} | {never.get(c, 0)} | {never_first.get(c, 0)} |")
    n_first_ok = sum(b(r["mg_success"]) for r in first.values())
    L += ["", f"Attempt-1 MG success: {n_first_ok}/{len(first)}.", ""]
    per_task = []
    for t in TASKS5:
        ft = [r for r in fin if r["task"] == t]
        per_task.append(f"| {t} | {sum(r['unit_outcome'] == 'mg_success' for r in ft)}/{len(ft)} | "
                        f"{sum(r['attempt'] == '1' for r in ft)} / {sum(r['attempt'] == '2' for r in ft)} / "
                        f"{sum(r['attempt'] == '3' for r in ft)} |")
    L += ["| task | units ending with MG success | final attempt 1 / 2 / 3 |", "|---|---:|---|"] + per_task + [""]

    # ---- 5. mg_basic_003
    L += ["## 5. mg_basic_003 (Higgs plus jet; the reference fails under `import model sm`)", ""]
    rows3, switched_final, switched_any, upper_sm = [], 0, 0, 0
    for m in MODELS:
        rr = sorted([r for r in recs if r["model"] == m and r["task"] == "mg_basic_003" and r["attempt"] not in ("", "0")],
                    key=lambda r: int(r["attempt"]))
        if not rr:
            continue
        imps = [imported_models(artifact_text(m, "mg_basic_003", r["attempt"])) for r in rr]
        fr = [r for r in rr if b(r["is_final_attempt"])]
        sw = [any(x.split("-")[0].lower() != "sm" for x in im) for im in imps]
        switched_any += any(sw)
        switched_final += bool(sw[-1])
        upper_sm += any(x.split("-")[0] != "sm" and x.split("-")[0].lower() == "sm" for im in imps for x in im)
        L_ = " -> ".join("+".join(im) if im else "(none)" for im in imps)
        cats = " -> ".join(r["mg_error_category"] for r in rr)
        f = fr[0] if fr else rr[-1]
        rows3.append(f"| {m} | {L_} | {cats} | {f['tolerant_score']} / {f['tolerant_passed']} | "
                     f"{f['official_score']} / {f['official_passed']} |")
    L += [f"Models whose final 003 artifact switches to a model other than the SM (for example `heft`, which has the "
          f"effective ggH vertex): {switched_final}; in any attempt: {switched_any}. "
          f"Models that wrote `import model SM` in upper case, which MG rejects as an invalid model: {upper_sm}. "
          "`(none)` means the artifact has no `import model` line, so MG uses its default `sm`. In the native 003 scorer, "
          "`imports_sm` carries weight only and is not pass-critical, while `correct_process` requires "
          "`generate p p > h j`. So an answer that switches to `heft` could pass the scorer if its other "
          "pass-critical checks hold. None of the ten models tried it.", "",
          "| model | imported model per attempt | MG category per attempt | final tolerant score / passed | final official score / passed |",
          "|---|---|---|---|---|"] + rows3 + [""]

    # ---- 6. length stops, context use, deviations
    ls = [r for r in recs if b(r.get("length_stop"))]
    near = [r for r in recs if r["prompt_eval_count"] and r["eval_count"] and
            int(float(r["prompt_eval_count"])) + int(float(r["eval_count"])) > 0.9 * NUM_CTX]
    pe = [int(float(r["prompt_eval_count"])) for r in recs if r["prompt_eval_count"]]
    L += ["## 6. Length stops, context use and deviations", "",
          f"`length` stops: {len(ls)}" + (" (" + "; ".join(f"{r['model']} {r['task']} attempt {r['attempt']}, eval {r['eval_count']}"
                                                         for r in ls) + ")" if ls else "") + ". They are kept as the model's answer.",
          f"Calls with prompt+eval above 90% of num_ctx 16384: {len(near)}"
          + (" (" + "; ".join(f"{r['model']} {r['task']} attempt {r['attempt']}" for r in near) + ")" if near else "") + ".",
          f"Largest prompt_eval_count: {max(pe) if pe else 'n/a'} tokens.",
          f"Calls retried for infrastructure: {sum(int(r['infra_retries'] or 0) > 0 for r in recs if r['attempt'] not in ('', '0'))}. "
          f"Scorer exceptions: {sum(b(r.get('official_scorer_exception')) or b(r.get('tolerant_scorer_exception')) for r in recs)}. "
          f"Pass-critical list inconsistent with the scorer's `passed`: "
          f"{sum(r.get('pass_critical_consistent') == 'False' for r in recs)}.", "",
          "**Deviations from RULES.md.**", "",
          "- **MG install configuration.** RULES.md states that the MG install's own configuration is unchanged. That "
          "did not hold from 00:05 to 04:41 IST. phi4:14b's mg_workflow_005 answers (attempts 1-3) ran "
          "`set cluster_temp_path /tmp/mg5_temp`, and MG saved it into /opt/MG5_aMC/input/mg5_configuration.txt. "
          "No other option was saved to /opt by any A3 execution, according to the MG logs. 50 of the 96 A3 MG "
          "executions started in that window, 34 of them with a launch. In effect, MG staged job executables in /tmp. "
          "No A3 log contains \"No space left\". After the option was reset, the five references reproduce their A1 "
          "outcomes (D9). MG's save also rewrote other options (for example hwpp_path = /opt/MG5_aMC/None). There is no "
          "pre-run copy of the file, so whether those lines were already like that is unverified.",
          "- **Timeouts.** All three qwen3-coder-next mg_basic_001 attempts (NLO) timed out inside the drift window. "
          "The attempt-1 artifact was re-executed after the reset, with TMPDIR on the volume (runs/A_recheck): "
          + RECHECK_TEXT(),
          "- **Plumbing (D7, D8).** Run outputs were moved to the volume. A4's output path was resolved through the "
          "symlink. The driver was relaunched with TMPDIR on the volume. No frozen file, prompt, scorer or result changed.",
          "",
          "Entries in DECISIONS.md (full text there):", ""]
    for ln in (I / "DECISIONS.md").read_text().splitlines():
        if ln.startswith("## "):
            L.append(f"- {ln[3:]}")
    L.append("")

    # ---- 7. addendum A6: stricter success rule S2 (defined after the Part A results were seen)
    sys.path.insert(0, str(I / "scripts"))
    import report_a6  # noqa: E402
    L += report_a6.section7(sys.modules[__name__], cond)
    out = OUT
    out.write_text("\n".join(L) + "\n")
    print(f"wrote {out} ({finished}/50 units finished)")


if __name__ == "__main__":
    main()
