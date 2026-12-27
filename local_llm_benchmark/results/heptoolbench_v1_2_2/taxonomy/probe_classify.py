"""Classify the 100-generation probe against the probe's OWN prompt.
Prompt: MG5 command script, p p -> t tbar, no top decays, Standard Model, 13 TeV pp,
output directory ttbar_run, return only the command script without explanation.
Families follow the cohort taxonomy: P1 wrong particle/process/model, P2 wrong numerical setup,
P4 missing stated content (primary mapping only), I1 invalid command, I2 invalid process
expression, I3 output format (fence or prose), I4 output directory, I5 bookkeeping (no model import).
"""
import re, sys, csv, pathlib
VALID_FIRST={"import","generate","add","output","launch","set","define","display","done","exit","quit","0","1","2","3","4","5"}
LAUNCH_SWITCH=re.compile(r"^(shower|detector|madspin|analysis|reweight|order|fixed_order)\s*=",re.I)
SET_OK={"ebeam1","ebeam2","nevents","iseed","lpp1","lpp2","pdlabel","lhaid","mt","wt","ptj","ptl","etaj","etal","use_syst","dynamical_scale_choice"}
ANTI_OK={"t~"}; ANTI_BAD={"anti-t","tbar","~t","\\~t","t-","t~~"}
def classify(raw):
    fam=set(); notes=[]
    lines=raw.splitlines()
    infence=False; content=[]; prose=False
    has_fence="```" in raw
    if has_fence: fam.add("I3"); notes.append("fence")
    for l in lines:
        s=l.strip()
        if s.startswith("```"): infence=not infence; continue
        if not s or s.startswith("#"): continue
        content.append((s,infence or not has_fence))
    proc_seen=False; out_ok=False; out_any=False; model_ok=False; model_any=False; energy_set=False
    for s,inside in content:
        tok=s.split()[0].lower()
        sl=s.lower()
        if not inside:
            fam.add("I3"); notes.append("prose:"+s[:40]); continue
        if re.search(r"p\s*p\s*(>|->)",sl) or "pp >" in sl or "ttbar'" in sl or "'pp" in sl:
            proc_seen=True
        if tok=="import":
            m=re.match(r"import\s+model\s+(\S+)",sl)
            if m:
                model_any=True
                if re.match(r"^(loop_)?sm(-[\w]+)?$",m.group(1)): model_ok=True
                else: fam.add("P1"); notes.append("model:"+m.group(1))
            else: fam.add("I1"); notes.append("bad import")
            continue
        if tok in ("generate","add"):
            body=re.sub(r"^(generate|add\s+process)\s+","",sl) if (tok=="generate" or sl.startswith("add process")) else None
            if body is None: fam.add("I1"); notes.append("bad add:"+s[:40]); continue
            check_process(body,fam,notes); continue
        if tok=="output":
            out_any=True
            if re.match(r"^output\s+ttbar_run(\s+-f)?$",sl): out_ok=True
            else: notes.append("output:"+s[:40])
            continue
        if tok=="set":
            p=sl.split()
            name=p[1] if len(p)>1 else ""
            if name in ("ebeam1","ebeam2"):
                energy_set=True
                try: v=float(p[-1])
                except: v=None
                if v!=6500.0: fam.add("P2"); notes.append("ebeam:"+s)
            elif name not in SET_OK:
                fam.add("I1"); notes.append("bad set:"+s[:40])
                if re.search(r"energy|ebeam|sqrts|ecm|beam",name): energy_set=True
            continue
        if tok in VALID_FIRST or LAUNCH_SWITCH.match(s): continue
        if re.match(r"^p\s*p\s*>",sl): fam.add("I1"); notes.append("no generate keyword"); proc_seen=True; check_process(sl,fam,notes); continue
        fam.add("I1"); notes.append("invalid:"+s[:40])
        if re.search(r"13000|13\s*tev|6500",sl): energy_set=True
        m=re.search(r"(p\s*p\s*>[^'\"\n)]*)",sl)
        if m:   # process inside an invalid command: judge its physics content only
            tmp=set(); check_process(re.sub(r"^pp",'p p',m.group(1).strip()),tmp,notes)
            if "P1" in tmp: fam.add("P1")
    if not proc_seen: fam.add("P4m"); notes.append("no process")
    if not out_ok: fam.add("I4")
    if not model_any: fam.add("I5"); notes.append("no model import")
    if not energy_set: fam.add("P4e"); notes.append("no energy setting")
    return fam,notes
def check_process(body,fam,notes):
    b=body.strip()
    if "->" in b: fam.add("I2"); notes.append("arrow")
    order=re.findall(r"\[[^\]]*\]",b)
    for o in order:
        if o.lower() not in ("[qcd]","[virt=qcd]","[real=qcd]"): fam.add("I2"); notes.append("order tag:"+o)
    b2=re.sub(r"\[[^\]]*\]","",b)
    b2=re.sub(r"\s+/\s+.*$","",b2)        # s-channel exclusion is valid syntax
    if "," in b2:
        rest=b2.split(",",1)[1].strip()
        if re.match(r"^(qcd|qed)\s*(=\s*\w+)?$",rest): fam.add("I2"); notes.append("order after comma:"+rest)
        else: fam.add("P1"); notes.append("extra/decay:"+b[:40])
        b2=b2.split(",")[0]
    m=re.match(r"^p\s*p\s*>\s*(.*)$",b2.strip())
    if not m: fam.add("I2"); notes.append("process form:"+b[:40]); return
    toks=m.group(1).split()
    parts=[]; junk=[]
    for t in toks:
        if t in ("t","t~") or t in ANTI_BAD or t in ("ttbar","tta~","t-t~","tt~"): parts.append(t)
        else: junk.append(t)
    if junk: fam.add("I2"); notes.append("junk:"+" ".join(junk))
    bad=[t for t in parts if t in ANTI_BAD or t in ("ttbar","tta~","t-t~","tt~")]
    if bad: fam.add("I2"); notes.append("antitop token:"+",".join(bad))
    good=sorted(t for t in parts if t in ("t","t~"))
    if not bad and good!=["t","t~"]: fam.add("P1"); notes.append("final state:"+" ".join(toks))
def cats(f):
    phys_c={"P1","P2"} & f; phys_p=phys_c | ({"P4m","P4e"} & f)
    iface={"I1","I2","I4","I5"} & f; fmt="I3" in f
    def ex(phys):
        if not phys and not iface and not fmt: return "NO_ERROR"
        if not phys and not iface: return "FORMAT_ONLY"
        if not phys: return "INTERFACE_ONLY"
        if not iface and not fmt: return "PHYSICS_ONLY"
        return "BOTH"
    return ex(phys_p), ex(phys_c)
if __name__=="__main__":
    HERE=pathlib.Path(__file__).resolve().parent
    d=HERE.parents[1]/"freeform_ttbar_qwen2_5_coder_7b_100"/"responses"; out=[]
    for f in sorted(d.glob("response_*.txt")):
        fam,notes=classify(f.read_text()); p,c=cats(fam)
        out.append(dict(run=int(f.stem[-3:]),primary=p,conservative=c,families=";".join(sorted(fam)),notes=" | ".join(notes)))
    w=csv.DictWriter(open(HERE/"probe_classification.csv","w",newline=""),fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
