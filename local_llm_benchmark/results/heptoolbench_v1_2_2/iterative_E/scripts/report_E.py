#!/usr/bin/env python3
"""Run E, step E4: REPORT_E.md and FINAL_SUMMARY_E.md from records_E.csv, classes_E.csv and the canonical
v1.2.2 data (RULES_E section 6 and Addendum 1). Plain numbers, no claims. No response text, no private address, no home path.
Tests: exact_wilcoxon / deptest / famtest / fam loaded from the package stats/family_tests.py without running it.
Released copy: inputs are the package files (../data, ../symmetric, ../stats, ../iterative) and this folder's
records_E.csv, classes_E.csv, infra_calls_E.csv and DECISIONS.md; no raw/ is needed.
Usage: python3 -B scripts/report_E.py [OUT_DIR]   (default OUT_DIR: iterative_E/regenerated/)
"""
from __future__ import annotations

import ast
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e_common as ec  # noqa: E402

# Package inputs (byte-identical to the frozen analysis inputs of FREEZE_E.txt)
A3 = ec.PKG / "iterative"
FAMILY_TESTS = ec.PKG / "stats/family_tests.py"
FAMILY_TESTS_OUTPUT = ec.PKG / "stats/family_tests_output.txt"
MAIN_CSV = ec.PKG / "data/HEPToolBench_v1_2_2_42deployments_31tasks.csv"
SYM_CSV = ec.PKG / "symmetric/symmetric_records.csv"
INFRA_CALLS = ec.E / "infra_calls_E.csv"
STRUCT = {"mg_basic_001": "mg_structured_001", "mg_basic_002": "mg_structured_002", "mg_basic_003": "mg_structured_003",
          "mg_runcard_004": "mg_runcard_structured_004", "mg_workflow_005": "mg_workflow_structured_005"}
ECOND = ["D", "S1cap3", "S2cap3", "S2cap5"]
ALLC = ["C1", "D", "S1cap3", "S2cap3", "S2cap5", "C4"]
TESTS = [("D", "C1"), ("S2cap5", "D"), ("S2cap5", "S2cap3"), ("C4", "S2cap5")]  # (alternative larger, baseline)
EXCL = {"infra_fail", "not_loaded", "digest_mismatch", "incomplete"}
PRIVATE = re.compile(r"(?<![\d.])10\.\d{1,3}\.\d{1,3}\.\d{1,3}|/home/|/media/")  # output guard


def T(v) -> bool:
    return str(v).strip().lower() in ("true", "1", "1.0")


# ---------------------------------------------------------------- family_tests.py functions, not executed as a script
def load_family_tests() -> dict:
    src = FAMILY_TESTS.read_text()
    tree = ast.parse(src)
    keep = []
    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            keep.append(node)
        elif isinstance(node, ast.FunctionDef) and node.name in ("fam", "exact_wilcoxon", "famtest", "deptest", "agg"):
            keep.append(node)
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in ("FAM", "T", "NAT", "STR")
                                                    for t in node.targets):
            keep.append(node)
    ns: dict = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "family_tests.py", "exec"), ns)
    return ns


def fmt_test(ns, a: dict, b: dict) -> tuple[str, dict]:
    n, (w, p, c) = ns["deptest"](a, b)
    nf, (wf, pf, cf) = ns["famtest"](a, b)
    s = (f"dep n={n} W+={w} p={float(p):.3g} {c} | fam n={nf} W+={wf} p={float(pf):.3g} ({pf}) {cf}")
    return s, {"dep_n": n, "dep_W": w, "dep_p": float(p), "dep_counts": c, "fam_n": nf, "fam_W": wf,
               "fam_p": float(pf), "fam_p_exact": str(pf), "fam_counts": cf}


def reproduce_check(ns) -> str:
    main = list(csv.DictReader(open(MAIN_CSV)))
    a = ns["agg"](main, ns["NAT"], "score")
    b = ns["agg"](main, ns["STR"], "score")
    n, (w, p, c) = ns["deptest"](a, b)
    nf, (wf, pf, cf) = ns["famtest"](a, b)
    line = (f"{'mean score':45s} dep n={n} W+={w} p={float(p):.2e} {c} | fam n={nf} W+={wf} p={float(pf):.3g} "
            f"({pf}) {cf}")
    ref = [ln for ln in FAMILY_TESTS_OUTPUT.read_text().splitlines()
           if ln.startswith("mean score")][0]
    assert line == ref, f"family_tests reproduction differs:\n{line}\n{ref}"
    return line




# ---------------------------------------------------------------- data (RULES_E section 6 + Addendum 1)
_INFRA_ROWS: list | None = None
_INFRA_CALLS: list | None = None


def infra_info(model: str, task: str) -> dict | None:
    """infra_fail answer of a unit: answer k, reason, and every failed call try with its wall time.
    Released copy: k and reason from the infra_fail row of records_E.csv; the tries from infra_calls_E.csv, which
    holds the same values as the local call logs (numbers kept as their JSON text, so they print the same)."""
    global _INFRA_ROWS, _INFRA_CALLS
    if _INFRA_ROWS is None:
        _INFRA_ROWS = [r for r in csv.DictReader(open(ec.E / "records_E.csv")) if r["infra_fail"] == "1"]
        _INFRA_CALLS = list(csv.DictReader(open(INFRA_CALLS)))
    rows = [r for r in _INFRA_ROWS if r["model"] == model and r["task"] == task]
    if not rows:
        return None
    k = int(rows[0]["answer"])
    J = lambda s: json.loads(s) if s else None
    tries = [{"call": c["call"], "failure_mode": c["failure_mode"] or None, "http_status": J(c["http_status"]),
              "wall_s": J(c["wall_time_seconds"]), "num_ctx": J(c["num_ctx"]), "cpu": J(c["cpu"]), "utc": c["utc"] or None}
             for c in _INFRA_CALLS if c["model"] == model and c["task"] == task and int(c["answer"]) == k]
    return {"k": k, "reason": rows[0]["infra_reason"], "tries": tries,
            "total_s": round(sum(x["wall_s"] or 0 for x in tries), 1)}


def load():
    models = ec.load_models()
    recs = list(csv.DictReader(open(ec.E / "records_E.csv")))
    by_unit = defaultdict(dict)
    outcome = {}
    for r in recs:
        u = (r["model"], r["task"])
        outcome[u] = r["unit_outcome"]
        if int(r["answer"]) > 0:
            by_unit[u][int(r["answer"])] = r
    main = {(r["model"], r["task_id"]): r for r in csv.DictReader(open(MAIN_CSV))}
    sym = {(r["model"], r["task_id"]): r for r in csv.DictReader(open(SYM_CSV))
           if r["side"] == "native"}
    vals, infra = {}, {}  # vals: (model, task) -> {cond: {"tol": (score, pass), "off": (score, pass), "k": answer}}
    for m in models:
        for t in ec.TASKS5:
            u = (m["deployment"], t)
            mr, sr, cr = main[u], sym[u], main[(m["deployment"], STRUCT[t])]
            v = {"C1": {"off": (float(mr["score"]), T(mr["passed"])),
                        "tol": (float(sr["tolerant_score"]), T(sr["tolerant_passed"]))},
                 "C4": {"off": (float(cr["score"]), T(cr["passed"])), "tol": (float(cr["score"]), T(cr["passed"]))}}
            assert abs(float(sr["official_score"]) - float(mr["score"])) < 1e-9 and T(sr["official_passed"]) == T(mr["passed"])
            inf = infra_info(*u)
            if outcome.get(u) != "digest_mismatch" and (outcome.get(u) != "incomplete" or inf):
                for c in ECOND:  # final_<c> == True only where the condition is decided on existing answers
                    rows = [r for r in by_unit[u].values() if r[f"final_{c}"] == "True"]
                    if rows:
                        r = rows[0]
                        v[c] = {"tol": (float(r["tolerant_score"]), T(r["tolerant_passed"])),
                                "off": (float(r["official_score"]), T(r["official_passed"])), "k": int(r["answer"])}
            vals[u] = v
            if inf or outcome.get(u) == "not_loaded":
                infra[u] = inf or {"k": 1, "reason": "not_loaded", "tries": [], "total_s": 0.0}
    return models, recs, by_unit, outcome, vals, infra


def avail_sets(vals) -> dict:
    return {c: {u for u, v in vals.items() if c in v} for c in ALLC}


def sensitivity_vals(vals, infra) -> dict:
    """Addendum 1.4: every infra_fail counted as a failure (score 0, not passed) where it occurs."""
    out = {}
    for u, v in vals.items():
        w = dict(v)
        if u in infra:
            for c in ECOND:
                if c not in w:
                    w[c] = {"tol": (0.0, False), "off": (0.0, False), "k": infra[u]["k"], "infra": True}
        out[u] = w
    return out


def table_counts(vals, units, cond, view):
    xs = [vals[u][cond][view] for u in units]
    return sum(p for _, p in xs), (sum(s for s, _ in xs) / len(xs) if xs else float("nan")), len(xs)


def per_dep(vals, units, cond, view, metric):
    d = defaultdict(list)
    for (m, t) in units:
        s, p = vals[(m, t)][cond][view]
        d[m].append(s if metric == "score" else float(p))
    return {m: sum(x) / len(x) for m, x in d.items()}


def main_table(vals, av, all_units, view, title) -> tuple[list[str], list]:
    L = [f"### {title}", "",
         "| condition | n | passes | mean score | C1 on the same units: passes, mean | C4 on the same units: passes, mean | "
         "n without 003 | passes | mean score | C1 same units | C4 same units |",
         "|---|---:|---:|---:|---|---|---:|---:|---:|---|---|"]
    S = []
    for c in ECOND:
        us = [u for u in all_units if u in av[c]]
        us2 = [u for u in us if u[1] != "mg_basic_003"]
        p, s, n = table_counts(vals, us, c, view)
        p2, s2, n2 = table_counts(vals, us2, c, view)
        c1 = table_counts(vals, us, "C1", view)
        c4 = table_counts(vals, us, "C4", "off")
        c1b = table_counts(vals, us2, "C1", view)
        c4b = table_counts(vals, us2, "C4", "off")
        L.append(f"| {c} | {n} | {p} | {s:.3f} | {c1[0]}, {c1[1]:.3f} | {c4[0]}, {c4[1]:.3f} | {n2} | {p2} | {s2:.3f} | "
                 f"{c1b[0]}, {c1b[1]:.3f} | {c4b[0]}, {c4b[1]:.3f} |")
        S.append((c, n, p, s, c1, c4, n2, p2, s2))
    for c in ("C1", "C4"):
        vv = view if c == "C1" else "off"
        p, s, n = table_counts(vals, all_units, c, vv)
        us2 = [u for u in all_units if u[1] != "mg_basic_003"]
        p2, s2, n2 = table_counts(vals, us2, c, vv)
        L.append(f"| {c} (all units{', official' if c == 'C4' else ''}) | {n} | {p} | {s:.3f} | | | {n2} | {p2} | {s2:.3f} | | |")
        S.append((c, n, p, s, None, None, n2, p2, s2))
    return L + [""], S


def tests_block(ns, vals, av, view) -> tuple[list[str], list]:
    L = ["| test | metric | units | result |", "|---|---|---:|---|"]
    out = []
    for alt, base in TESTS:
        us = sorted(av[alt] & av[base])
        for metric, mn in (("score", "mean score"), ("pass", "pass fraction")):
            va = "off" if base == "C4" else view
            vb = "off" if alt == "C4" else view
            a = {m: x for m, x in per_dep_view(vals, us, base, va, metric).items()}
            b = {m: x for m, x in per_dep_view(vals, us, alt, vb, metric).items()}
            s, info = fmt_test(ns, a, b)
            info["units"] = len(us)
            L.append(f"| {alt} > {base} | {mn} | {len(us)} | {s} |")
            out.append((view, f"{alt} > {base}", mn, info))
    return L + [""], out


def per_dep_view(vals, units, cond, view, metric):
    return per_dep(vals, units, cond, view, metric)


# ---------------------------------------------------------------- report
def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ec.E / "regenerated"
    out_dir.mkdir(parents=True, exist_ok=True)
    ns = load_family_tests()
    repro = reproduce_check(ns)
    models, recs, by_unit, outcome, vals, infra = load()
    order = {m["deployment"]: m["order"] for m in models}
    all_units = sorted(vals, key=lambda u: (order[u[0]], ec.TASKS5.index(u[1])))
    av = avail_sets(vals)
    vals_s = sensitivity_vals(vals, infra)
    av_s = avail_sets(vals_s)
    L, F = [], []
    n_ans = sum(1 for r in recs if int(r["answer"]) > 0 and r["infra_fail"] != "1")
    L += ["# Run E: iterative native baseline on all 30 local deployments (up to 5 answers, S2 primary)", "",
          "Repeat-and-extend of A3/A6 under BRIEF_M2_extension_E. Rules: RULES_E.md with Addendum 1 (frozen, FREEZE_E.txt). "
          "Plain numbers; no claims. Responses, thinking, MG logs and dossiers are local only (raw/).", "",
          f"- Units: {len(all_units)} (30 deployments x 5 native tasks). Answers produced: {n_ans}. "
          f"Unit outcomes: {dict(Counter(outcome.values()))}.",
          f"- Units per condition (Addendum 1: an infra_fail at answer k removes a unit only from the conditions that need "
          f"answer k): " + ", ".join(f"{c} {len(av[c])}" for c in ECOND) + f"; C1 and C4 {len(all_units)}.",
          "- Conditions per unit (same conversation): D = answer 1 (docs only); S1cap3 = first S1 success within "
          "answers 1-3, else answer 3 (A3 protocol); S2cap3 = same with S2; S2cap5 = first S2 success within 1-5, "
          "else answer 5 (primary). C1 = native one-shot, C4 = structured (official), canonical v1.2.2.",
          "- Views: tolerant (extracted artifact, primary) and official (response as saved by the canonical runner). "
          "C4 is official in both views. C1 official from the package main CSV; C1 tolerant from the package symmetric records, whose official values equal the main CSV on 150/150 units.",
          "- Paired exclusion (Addendum 1.2): C1 and C4 are compared on the units of the E condition; each test uses the "
          "units both of its conditions have.",
          f"- Test code check: family_tests.py functions loaded without running the script; its first output line "
          f"is reproduced exactly: `{repro.strip()}`.", ""]
    # 1. main table
    L += ["## 1. Passes and mean score per condition (primary: infra_fail units excluded per condition)", ""]
    S_main = {}
    for view, vname in (("tol", "tolerant (primary)"), ("off", "official")):
        T_, S = main_table(vals, av, all_units, view, vname)
        L += T_
        S_main[view] = S
    # 2. per deployment
    L += ["## 2. Per deployment (tolerant passes / units in the condition; C1 and C4 over the deployment's 5 units, C4 official)", "",
          "| # | deployment | size | family | C1 | D | S1cap3 | S2cap3 | S2cap5 | C4 | S2cap5 mean score | "
          "answers produced (001..005) | ctx_retry answers | cpu_fallback answers | infra_fail (task:answer) |", "|" + "---|" * 15]
    for m in models:
        d = m["deployment"]
        us = [u for u in all_units if u[0] == d]
        cells = []
        for c in ALLC:
            vv = "off" if c == "C4" else "tol"
            uc = [u for u in us if u in av[c]]
            cells.append(f"{sum(vals[u][c][vv][1] for u in uc)}/{len(uc)}")
        u5 = [u for u in us if u in av["S2cap5"]]
        ms = f"{sum(vals[u]['S2cap5']['tol'][0] for u in u5) / len(u5):.3f}" if u5 else "-"
        used = " ".join(str(len([k for k, r in by_unit[(d, t)].items() if r["infra_fail"] != "1"])) for t in ec.TASKS5)
        rows = [r for t in ec.TASKS5 for r in by_unit[(d, t)].values()]
        ctx = sum(r["ctx_retry"] == "1" for r in rows)
        cpu = sum(r["cpu_fallback"] == "1" for r in rows)
        inf = [f"{t[-3:]}:{infra[(d, t)]['k']}" for t in ec.TASKS5 if (d, t) in infra]
        L.append(f"| {m['order']} | {d} | {m['parameter_size']} | {ns['fam'](d)} | " + " | ".join(cells)
                 + f" | {ms} | {used} | {ctx} | {cpu} | {', '.join(inf) or '-'} |")
    L.append("")
    # 3. tests
    L += ["## 3. Exact one-sided Wilcoxon signed-rank tests (primary)", "",
          "Same code and conventions as stats/family_tests.py (midranks, zero differences dropped, exact enumeration; "
          "one-sided, alternative = first condition larger). Units = units both conditions have (Addendum 1.2). "
          "Deployment level: per-deployment mean over those units. Family level: family means of deployment values "
          "(fam()). Counts are (first larger, equal, first smaller). C4 is always official.", ""]
    T_out = []
    for view, vname in (("tol", "tolerant (primary)"), ("off", "official")):
        blk, out = tests_block(ns, vals, av, view)
        L += [f"### {vname}", ""] + blk
        T_out += out
    # 3b. sensitivity
    L += ["## 3b. Sensitivity: every infra_fail counted as a failure (score 0, not passed) where it occurs (Addendum 1.4)", ""]
    S_sens = {}
    for view, vname in (("tol", "tolerant"), ("off", "official")):
        T_, S = main_table(vals_s, av_s, all_units, view, f"main table, {vname}")
        L += T_
        S_sens[view] = S
    T_sens = []
    for view, vname in (("tol", "tolerant"), ("off", "official")):
        blk, out = tests_block(ns, vals_s, av_s, view)
        L += [f"### tests, {vname}", ""] + blk
        T_sens += out
    # 4. gained / lost
    L += ["## 4. Passes gained and lost at answers 2-5", "",
          "(i) Answer k against answer k-1, over units that produced answer k (tolerant; official in brackets).", "",
          "| answer k | units with answer k | gained | lost | S2 successes at k |", "|---:|---:|---:|---:|---:|"]
    for k in range(2, 6):
        g = lo = go = loo = n = s2 = 0
        for u in all_units:
            a, b = by_unit[u].get(k - 1), by_unit[u].get(k)
            if not a or not b or b["infra_fail"] == "1" or a["infra_fail"] == "1":
                continue
            n += 1
            g += T(b["tolerant_passed"]) and not T(a["tolerant_passed"])
            lo += T(a["tolerant_passed"]) and not T(b["tolerant_passed"])
            go += T(b["official_passed"]) and not T(a["official_passed"])
            loo += T(a["official_passed"]) and not T(b["official_passed"])
            s2 += b["s2_success"] == "True"
        L.append(f"| {k} | {n} | {g} [{go}] | {lo} [{loo}] | {s2} |")
    u5d = sorted(av["S2cap5"] & av["D"], key=lambda u: (order[u[0]], u[1]))
    L += ["", f"(ii) S2cap5 final answer against D, by the index of the S2cap5 final answer, over the {len(u5d)} units "
          "that have both (tolerant; official in brackets).",
          "", "| final answer | units | pass in S2cap5, fail in D | pass in D, fail in S2cap5 |", "|---:|---:|---:|---:|"]
    for k in range(1, 6):
        us = [u for u in u5d if vals[u]["S2cap5"]["k"] == k]
        g = sum(vals[u]["S2cap5"]["tol"][1] and not vals[u]["D"]["tol"][1] for u in us)
        lo = sum(vals[u]["D"]["tol"][1] and not vals[u]["S2cap5"]["tol"][1] for u in us)
        go = sum(vals[u]["S2cap5"]["off"][1] and not vals[u]["D"]["off"][1] for u in us)
        loo = sum(vals[u]["D"]["off"][1] and not vals[u]["S2cap5"]["off"][1] for u in us)
        L.append(f"| {k} | {len(us)} | {g} [{go}] | {lo} [{loo}] |")
    L.append("")
    # 5. final answers under S2
    u5 = sorted(av["S2cap5"], key=lambda u: (order[u[0]], u[1]))
    fin = [by_unit[u][vals[u]["S2cap5"]["k"]] for u in u5]
    s2f = [r for r in fin if r["s2_success"] == "True"]
    cls = list(csv.DictReader(open(ec.E / "classes_E.csv"))) if (ec.E / "classes_E.csv").exists() else []
    L += ["## 5. S2cap5 final answers", "",
          f"- Final answers (units in S2cap5): {len(fin)}. S2 successes: {len(s2f)}; of these, scorer pass "
          f"{sum(T(r['tolerant_passed']) for r in s2f)} tolerant, {sum(T(r['official_passed']) for r in s2f)} official.",
          f"- S2 successes failing the scorer (tolerant): {len(s2f) - sum(T(r['tolerant_passed']) for r in s2f)}; "
          f"classes (classes_E.csv, reviewed): {dict(sorted(Counter(x['class'] for x in cls).items()))}"
          + (f"; changed by review: {sum(x['class'] != x['auto_class'] for x in cls)}" if cls else " (no rows)") + ".",
          f"- Detail of class (d): {dict(Counter(x['detail'] for x in cls if x['class'] == 'd'))}." if cls else "",
          f"- Final answers with at least one MG \"not recognized\" line: {sum(int(r['mg_not_recognized_lines'] or 0) > 0 for r in fin)}.",
          f"- Units that reached answer 5 without an S2 success: {sum(1 for u in all_units if outcome[u] == 'answers_exhausted')}.",
          f"- S2 failure reason of the final answers that are not S2 successes: "
          f"{dict(Counter(r['s2_failure_reason'] for r in fin if r['s2_success'] != 'True'))}.",
          f"- Per answer (all answers produced): S1 successes {sum(r['s1_success'] == 'True' for r in recs)}, "
          f"S2 successes {sum(r['s2_success'] == 'True' for r in recs)}; S2 failure reasons "
          f"{dict(Counter(r['s2_failure_reason'] for r in recs if r['s2_failure_reason'] not in ('', 'none')))}.", ""]
    # 6. A3 / A6 comparison
    a3 = list(csv.DictReader(open(A3 / "iterative_records.csv")))
    a6 = list(csv.DictReader(open(A3 / "iterative_records_S2.csv")))
    a3m = sorted({r["model"] for r in a3}, key=lambda d: order[d])
    L += ["## 6. The 10 A3 deployments: run E next to A3 and A6", "",
          "Run E is a repeat run (unseeded): same prompts, docs, feedback, harness and settings, new generations. "
          "Tolerant passes; E cells are passes/units in the condition.", "",
          "| deployment | A3 C2 (attempt 1) | E D | A3 C3 (S1, cap 3) | E S1cap3 | A6 C3-S2 (S2, cap 3) | E S2cap3 | E S2cap5 | "
          "E answer 1 identical to A3 attempt 1 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    tot = Counter()
    for d in a3m:
        c2 = sum(T(r["tolerant_passed"]) for r in a3 if r["model"] == d and r["attempt"] == "1")
        c3 = sum(T(r["tolerant_passed"]) for r in a3 if r["model"] == d and r["is_final_attempt"] == "True")
        c3s2 = sum(T(r["tolerant_passed"]) for r in a6 if r["model"] == d and r["is_final_attempt"] == "True")
        e = {}
        for c in ECOND:
            uc = [(d, t) for t in ec.TASKS5 if (d, t) in av[c]]
            e[c] = (sum(vals[u][c]["tol"][1] for u in uc), len(uc))
            tot.update({c: e[c][0], c + "_n": e[c][1]})
        same = sum(1 for t in ec.TASKS5 for r in a3 if r["model"] == d and r["task"] == t and r["attempt"] == "1"
                   and by_unit[(d, t)].get(1) and by_unit[(d, t)][1]["response_sha256"] == r["response_sha256"])
        tot.update({"c2": c2, "c3": c3, "c3s2": c3s2, "same": same})
        L.append(f"| {d} | {c2} | {e['D'][0]}/{e['D'][1]} | {c3} | {e['S1cap3'][0]}/{e['S1cap3'][1]} | {c3s2} | "
                 f"{e['S2cap3'][0]}/{e['S2cap3'][1]} | {e['S2cap5'][0]}/{e['S2cap5'][1]} | {same}/5 |")
    L += [f"| total | {tot['c2']}/50 | {tot['D']}/{tot['D_n']} | {tot['c3']}/50 | {tot['S1cap3']}/{tot['S1cap3_n']} | "
          f"{tot['c3s2']}/50 | {tot['S2cap3']}/{tot['S2cap3_n']} | {tot['S2cap5']}/{tot['S2cap5_n']} | {tot['same']}/50 |", ""]
    # 7. infra and decisions
    rows = [r for r in recs if int(r["answer"]) > 0]
    L += ["## 7. Units excluded or affected; deviations", "",
          "### infra_fail units (Addendum 1.5)", "",
          "| deployment | task | answer | reason | call tries: wall time (s) | total (s) | conditions without this unit |",
          "|---|---|---:|---|---|---:|---|"]
    for u in sorted(infra, key=lambda u: (order[u[0]], u[1])):
        i = infra[u]
        tries = "; ".join(f"{x['call']} {x['failure_mode']}{' ' + str(x['http_status']) if x['http_status'] else ''} "
                          f"{x['wall_s']}" for x in i["tries"]) or "-"
        miss = [c for c in ECOND if u not in av[c]]
        L.append(f"| {u[0]} | {u[1]} | {i['k']} | {i['reason']} | {tries} | {i['total_s']} | {', '.join(miss) or 'none'} |")
    if not infra:
        L.append("| none | | | | | | |")
    tw = [r for r in rows if r["infra_fail"] != "1" and int(r["n_timeouts"] or 0) > 0]
    L += ["", f"- Answers that completed after a timed-out try: {len(tw)} "
          f"{[(r['model'], r['task'], r['answer']) for r in tw] or ''}.",
          f"- Units excluded per condition: " + ", ".join(f"{c} {len(all_units) - len(av[c])}" for c in ECOND) + ".",
          f"- Other unit outcomes: not_loaded {sum(o == 'not_loaded' for o in outcome.values())}, digest_mismatch "
          f"{sum(o == 'digest_mismatch' for o in outcome.values())}, incomplete {sum(o == 'incomplete' for o in outcome.values())}.",
          f"- cpu_fallback answers: {sum(r['cpu_fallback'] == '1' for r in rows)} "
          f"({dict(Counter(r['model'] for r in rows if r['cpu_fallback'] == '1'))}).",
          f"- ctx_retry answers: {sum(r['ctx_retry'] == '1' for r in rows)} "
          f"({dict(Counter(r['model'] for r in rows if r['ctx_retry'] == '1'))}); reasons "
          f"{dict(Counter(x for r in rows if r['ctx_retry'] == '1' for x in r['ctx_retry_reason'].split('|')))}; "
          f"still hitting the limit after the retry: {sum(bool(r['ctx_still_hit']) for r in rows)}; "
          f"retry failed (16384 answer kept): {sum(bool(r['ctx_retry_failed']) for r in rows)}.",
          f"- HTTP 500 retries: {sum(int(r['n_http500'] or 0) for r in rows)}; transport retries: "
          f"{sum(int(r['n_transport_retries'] or 0) for r in rows)}.",
          f"- Answers whose model digest differed from canonical at call time: "
          f"{sum(r['digest_matches_canonical'] == 'False' for r in rows)}.",
          f"- MG configuration restored after an answer changed it: {sum(int(r['mg_conf_restored_after'] or 0) for r in rows)} times.",
          f"- Scorer exceptions: {sum(r['scorer_exception'] == 'True' for r in rows)}; pass-critical inconsistencies: "
          f"{sum(r['pass_critical_consistent'] == 'False' for r in rows)}.", "", "### DECISIONS.md entries", ""]
    dec = (ec.E / "DECISIONS.md").read_text()
    heads = re.findall(r"^## (.+)$", dec, flags=re.M)
    L += [f"- {h}" for h in heads] + [""]
    text = "\n".join(x for x in L if x is not None) + "\n"
    assert not PRIVATE.search(text), "private address or local path in the report"
    (out_dir / "REPORT_E.md").write_text(text)
    # FINAL_SUMMARY_E.md
    F = ["# Run E final summary", "",
         f"30 local deployments x 5 native tasks; up to 5 answers per unit; S2 primary. Answers produced: {n_ans}. "
         f"infra_fail units: {len(infra)}. Full report: REPORT_E.md; rules: RULES_E.md (with Addendum 1); freeze: FREEZE_E.txt.", "",
         "## Main table (tolerant view; C4 official; infra_fail units excluded per condition, C1/C4 on the same units)", "",
         "| condition | n | passes | mean score | C1 same units | C4 same units | n w/o 003 | passes w/o 003 | mean w/o 003 |",
         "|---|---:|---:|---:|---|---|---:|---:|---:|"]
    for c, n, p, s, c1, c4, n2, p2, s2 in S_main["tol"]:
        F.append(f"| {c} | {n} | {p} | {s:.3f} | " + (f"{c1[0]}, {c1[1]:.3f}" if c1 else "") + " | "
                 + (f"{c4[0]}, {c4[1]:.3f}" if c4 else "") + f" | {n2} | {p2} | {s2:.3f} |")
    F += ["", "Official view passes: " + "; ".join(f"{x[0]} {x[2]}/{x[1]}" for x in S_main["off"]) + ".",
          "Sensitivity (infra_fail = failure), tolerant passes: " + "; ".join(f"{x[0]} {x[2]}/{x[1]}" for x in S_sens["tol"]) + ".", "",
          "## Tests (exact one-sided Wilcoxon, family_tests.py conventions; tolerant view; paired units)", "",
          "| test | metric | units | deployment level | family level | sensitivity: deployment p, family p |", "|---|---|---:|---|---|---|"]
    sens = {(n, m): i for v, n, m, i in T_sens if v == "tol"}
    for view, name, mn, info in T_out:
        if view == "tol":
            si = sens[(name, mn)]
            F.append(f"| {name} | {mn} | {info['units']} | n={info['dep_n']} W+={info['dep_W']} p={info['dep_p']:.3g} "
                     f"{info['dep_counts']} | n={info['fam_n']} W+={info['fam_W']} p={info['fam_p']:.3g} {info['fam_counts']} | "
                     f"{si['dep_p']:.3g}, {si['fam_p']:.3g} |")
    F += ["", "## infra_fail units", ""]
    for u in sorted(infra, key=lambda u: (order[u[0]], u[1])):
        i = infra[u]
        F.append(f"- {u[0]} {u[1]} answer {i['k']}: {i['reason']}, {len(i['tries'])} tries, {i['total_s']} s in total")
    if not infra:
        F.append("- none")
    F += ["", "## Deviations and decisions (DECISIONS.md)", ""] + [f"- {h}" for h in heads] + [""]
    ftext = "\n".join(F) + "\n"
    assert not PRIVATE.search(ftext), "private address or local path in the summary"
    (out_dir / "FINAL_SUMMARY_E.md").write_text(ftext)
    json.dump({"primary": T_out, "sensitivity": T_sens}, open(out_dir / "tests_E.json", "w"), indent=1, default=str)
    print(f"REPORT_E.md and FINAL_SUMMARY_E.md written to {out_dir};", {c: len(av[c]) for c in ECOND}, "infra units", len(infra))


if __name__ == "__main__":
    main()
