"""Re-derive the native error taxonomy for v1.2.2 from the released v1.2.1 record-level file.
Changes: (1) qwen3.5:27b mg_debug_003 fails under v1.2.2 (stated define p / define j lines absent);
(2) an absent item counts as missing content only if the prompt or input states it: the
mg_basic_002 prompt states no proton definition, so that omission is dropped;
(3) the output-format family (I3) is reported as its own exclusive category."""
import csv, sys, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent
src = HERE.parents[1] / "heptoolbench_v1_2_1_correction" / "taxonomy" / "record_level_classification_42x31.csv"
out = HERE / "cohort_v122.csv"
R=list(csv.DictReader(open(src)))
MATCHED={"mg_basic_001","mg_basic_002","mg_basic_003","mg_runcard_004","mg_workflow_005"}
rows=[]
for r in R:
    key=(r["deployment_label"],r["task_id"])
    passed=r["corrected_pass_status"]=="True"
    fam=set(f for f in r["detailed_nonexclusive_families"].split(";") if f)
    miss=[e for e in r["missing_prompt_stated_task_content_evidence"].split(" | ") if e]
    aff=bool(r["affirmatively_wrong_physics_evidence"].strip())
    note=""
    if key==("qwen3.5:27b","mg_debug_003"):
        passed=False; miss=["required proton definition absent","required jet definition absent"]; fam={"P4_MISSING_REQUIRED_PHYSICS_CONTENT"}; note="fails under v1.2.2 rule C2"
    if r["task_id"]=="mg_basic_002" and "required proton definition absent" in miss:
        miss=[e for e in miss if e!="required proton definition absent"]; note="proton definition not stated in prompt; omission dropped"
        if not miss: fam.discard("P4_MISSING_REQUIRED_PHYSICS_CONTENT")
    phys_aff = bool(fam & {"P1_WRONG_PARTICLE_OR_PROCESS","P2_WRONG_NUMERICAL_RUN_SETUP","P3_WRONG_PHYSICS_STAGE_OR_WORKFLOW"})
    phys_prim = phys_aff or bool(miss)
    fmt = "I3_OUTPUT_FORMAT_VIOLATION" in fam
    iface = bool(fam & {"I1_INVALID_MADGRAPH_COMMAND_OR_KEYWORD","I2_INVALID_PROCESS_EXPRESSION_SYNTAX","I4_OUTPUT_DIRECTORY_OR_NAMING","I5_NONPHYSICS_BOOKKEEPING","I6_PARSER_OR_EXTRACTION_FAILURE"})
    def cat(phys, cons=False):
        if passed: return "PASSED"
        if not phys and not iface and not fmt:
            return "UNRESOLVED" if cons else "UNRESOLVED"
        if not phys and not iface: return "FORMAT_ONLY"
        if not phys: return "SYNTAX_CONVENTION"
        if not iface and not fmt: return "PHYSICS_ONLY"
        return "PHYSICS_AND_INTERFACE"
    rows.append(dict(deployment=r["deployment_label"],route=r["route"],task_id=r["task_id"],matched=r["task_id"] in MATCHED,
        passed_v122=passed,primary=cat(phys_prim),conservative=cat(phys_aff,True),
        format=fmt,syntax_convention=iface,physics_affirmative=phys_aff,physics_primary=phys_prim,
        families=";".join(sorted(fam)),note=note))
w=csv.DictWriter(open(out,"w",newline=""),fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for sub,name in ((rows,"all 336"),([x for x in rows if x["matched"]],"matched 210")):
    F=[x for x in sub if not x["passed_v122"]]
    print(name,"fail",len(F),"pass",len(sub)-len(F))
    for m in ("primary","conservative"): print("  ",m,dict(collections.Counter(x[m] for x in F)))
    print("   format present",sum(x["format"] for x in F),"syntax/conv present",sum(x["syntax_convention"] for x in F),
          "any interface",sum(x["format"] or x["syntax_convention"] for x in F),
          "phys primary",sum(x["physics_primary"] for x in F),"phys aff",sum(x["physics_affirmative"] for x in F))
