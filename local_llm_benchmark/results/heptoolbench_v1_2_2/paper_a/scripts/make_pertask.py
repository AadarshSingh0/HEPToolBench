import csv, re, sys
T=lambda v: str(v).strip().lower() in ("true","1","1.0")
rows=list(csv.DictReader(open(sys.argv[1])))
tl=open(sys.argv[2]).read()
desc={}
for l in tl.splitlines():
    m=re.match(r"\s*([a-z_\\]+\\_\d{3}) & ([^&]+) & ([^\\]+)\\\\", l)
    if m: desc[m.group(1).replace("\\_","_")]=(m.group(2).strip(), m.group(3).strip())
by={}
for r in rows: by.setdefault(r["task_id"],[]).append(r)
fams=[("Process generation (matched)",["mg_basic_001","mg_structured_001","mg_basic_002","mg_structured_002","mg_basic_003","mg_structured_003"]),
 ("Native-syntax card repair",["mg_debug_001","mg_debug_002","mg_debug_003"]),
 ("Run and workflow configuration (matched)",["mg_runcard_004","mg_runcard_structured_004","mg_workflow_005","mg_workflow_structured_005"]),
 ("Log and output parsing",["mg_parse_006","mg_parse_007","mg_parse_008","mg_parse_009"]),
 ("Configuration and analysis validation",["pythia_config_010","delphes_objects_011","lhe_sanity_012","cutflow_diagnosis_013"]),
 ("Scan planning and recovery",["scan_plan_014","param_card_patch_015","scan_results_016","scan_recovery_017"]),
 ("Downstream decisions",["benchmark_recommendation_018","plot_data_019","repro_audit_020"]),
 ("Structured debugging extension",["mg_debug_structured_001","mg_debug_structured_002","mg_debug_structured_003"])]
seen=set(); out=[]
out.append(r"""\begin{table}[t]
\centering\footnotesize
\renewcommand{\arraystretch}{0.92}
\caption{Results for each task over all 42 deployments, grouped by the task families of
Table~\ref{tab:task-families}. Form gives the required output: native tool syntax (N) or a
schema-described JSON object (S). Passes counts deployments that meet every pass-critical
requirement, and Mean is the mean scorer score.}
\label{tab:pertask}
\begin{tabular}{@{}llcrr@{}}
\toprule
Task & What is asked & Form & Passes & Mean \\
\midrule""")
for fi,(f,ts) in enumerate(fams):
    if fi: out.append(r"\addlinespace")
    out.append(r"\multicolumn{5}{@{}l}{\emph{"+f+r"}}\\")
    for t in ts:
        tid=next(k for k in by if k.startswith(t)); seen.add(tid)
        rs=by[tid]; p=sum(T(r["passed"]) for r in rs); m=sum(float(r["score"]) for r in rs)/len(rs)
        d,o=desc[t]; form="N" if ("native" in o or "repaired" in o) else "S"
        out.append(f"\\texttt{{{t.replace('_',chr(92)+'_')}}} & {d} & {form} & {p}/42 & {m:.3f} \\\\")
out.append(r"""\bottomrule
\end{tabular}
\end{table}""")
assert len(seen)==31, len(seen)
open(sys.argv[3],"w").write("\n".join(out)+"\n"); print("\n".join(out))
