import csv, collections, sys
from fractions import Fraction
from pathlib import Path
PKG = Path(__file__).resolve().parents[1]
FAM={'Codestral':'Mistral','Devstral 2512':'Mistral','GPT-4.1':'GPT-4.1','GPT-4.1 mini':'GPT-4.1','GPT-4.1 nano':'GPT-4.1',
'Gemini 3.1 Flash-Lite':'Gemini','Gemini 3.5 Flash':'Gemini','Llama-3.3-70B-Instruct (GitHub Models)':'Llama','Magistral Medium 2509':'Mistral',
'Mistral Large 2512':'Mistral','Mistral Medium 2508':'Mistral','Sarvam-105B':'Sarvam','deepseek-r1:70b':'DeepSeek','devstral:24b':'Mistral',
'falcon3:10b':'Falcon','granite4:32b-a9b-h':'Granite','ministral-3:14b':'Mistral','mistral-small3.2:24b':'Mistral'}
def fam(m):
    if m in FAM: return FAM[m]
    for p,f in (('gemma','Gemma'),('gpt-oss','gpt-oss'),('llama','Llama'),('phi4','Phi'),('qwen','Qwen')):
        if m.startswith(p): return f
    raise KeyError(m)
def exact_wilcoxon(d):
    """one-sided (greater) exact signed-rank; zeros dropped, midranks; returns W+, p, (impr,eq,worse)"""
    nz=[x for x in d if abs(x)>1e-12]; eq=len(d)-len(nz)
    a=sorted(abs(x) for x in nz); rank={}
    i=0
    while i<len(a):
        j=i
        while j+1<len(a) and abs(a[j+1]-a[i])<1e-12: j+=1
        for k in range(i,j+1): rank[k]=(i+j+2)/2
        i=j+1
    r2=[]  # doubled ranks as ints
    for x in nz:
        k=min(k for k in range(len(a)) if abs(a[k]-abs(x))<1e-12); r2.append(int(round(2*rank[k])))
    wobs=sum(r for r,x in zip(r2,nz) if x>0)
    dist=collections.Counter({0:1})
    for r in r2:
        nd=collections.Counter()
        for s,c in dist.items(): nd[s]+=c; nd[s+r]+=c
        dist=nd
    tot=2**len(r2); ge=sum(c for s,c in dist.items() if s>=wobs)
    return wobs/2, Fraction(ge,tot), (sum(x>0 for x in d),eq,sum(x<0 for x in d))
def famtest(per_dep_a, per_dep_b):
    """per_dep: {deployment: value}; aggregate to family mean, test b>a"""
    fa=collections.defaultdict(list); fb=collections.defaultdict(list)
    for m in per_dep_a: fa[fam(m)].append(per_dep_a[m]); fb[fam(m)].append(per_dep_b[m])
    d=[sum(fb[f])/len(fb[f])-sum(fa[f])/len(fa[f]) for f in fa]
    return len(d),exact_wilcoxon(d)
def deptest(a,b): return len(a),exact_wilcoxon([b[m]-a[m] for m in a])
def show(name,a,b):
    n,(w,p,c)=deptest(a,b); nf,(wf,pf,cf)=famtest(a,b)
    print(f"{name:45s} dep n={n} W+={w} p={float(p):.2e} {c} | fam n={nf} W+={wf} p={float(pf):.3g} ({p if False else pf}) {cf}")
T=lambda v: str(v).strip().lower() in ('true','1','1.0')
main=list(csv.DictReader(open(PKG/'data'/'HEPToolBench_v1_2_2_42deployments_31tasks.csv')))
NAT=['mg_basic_001','mg_basic_002','mg_basic_003','mg_runcard_004','mg_workflow_005']
STR=['mg_structured_001','mg_structured_002','mg_structured_003','mg_runcard_structured_004','mg_workflow_structured_005']
def agg(rows,tasks,key):
    o=collections.defaultdict(list)
    for r in rows:
        if any(r['task_id'].startswith(t) for t in tasks): o[r['model']].append(float(r['score']) if key=='score' else T(r['passed']))
    return {m:sum(v)/len(v) for m,v in o.items()}
print("== matched pairs (main)")
show("mean score",agg(main,NAT,'score'),agg(main,STR,'score'))
show("pass fraction",agg(main,NAT,'pass'),agg(main,STR,'pass'))
print("== symmetric (208 units)")
S=list(csv.DictReader(open(PKG/'symmetric'/'symmetric_records.csv')))
print([c for c in S[0]])
U=[r for r in S if r['in_matched_208']=='True']
def per(side,f):
    o=collections.defaultdict(list)
    for r in U:
        if r['side']==side: o[r['model']].append(f(r))
    return {m:sum(v)/len(v) for m,v in o.items()}
nat_off_p=per('native',lambda r:T(r['official_passed'])); nat_tol_p=per('native',lambda r:T(r['tolerant_passed']))
str_off_p=per('structured',lambda r:T(r['official_passed'])); str_strict_p=per('structured',lambda r:T(r['official_passed']) and T(r['strict_passed']))
nat_off_s=per('native',lambda r:float(r['official_score'])); nat_tol_s=per('native',lambda r:float(r['tolerant_score'])); str_off_s=per('structured',lambda r:float(r['official_score']))
print(collections.Counter(r['side'] for r in U), sum(T(r['official_passed']) for r in U if r['side']=='structured'), sum(T(r['official_passed']) and T(r['strict_passed']) for r in U if r['side']=='structured'))
show("official pass",nat_off_p,str_off_p); show("strict pass",nat_off_p,str_strict_p); show("tolerant pass",nat_tol_p,str_off_p)
show("official/strict mean",nat_off_s,str_off_s); show("tolerant mean",nat_tol_s,str_off_s)
print("== ablation")
A=list(csv.DictReader(open(PKG/'ablation'/'ablation_records.csv')))
print(len(A), collections.Counter(r['step0_action'] for r in A).most_common(5))
print(collections.Counter(r['fieldlist_status'] for r in A))
AS=[r for r in A if r['fieldlist_status']=='scored']
deps=collections.Counter(r['deployment'] for r in AS); print(len(deps), set(deps.values()))
def pa(f):
    o=collections.defaultdict(list)
    for r in AS: o[r['deployment']].append(f(r))
    return {m:sum(v)/len(v) for m,v in o.items()}
nat_s=pa(lambda r: float(r['native_official_score'])); fl_s=pa(lambda r: float(r['fieldlist_official_score'])); st_s=pa(lambda r: float(r['structured_official_score']))
nat_p=pa(lambda r: T(r['native_official_passed'])); fl_p=pa(lambda r: T(r['fieldlist_official_passed'])); st_p=pa(lambda r: T(r['structured_official_passed']))
print(sum(T(r['fieldlist_official_passed']) for r in AS), sum(T(r['structured_official_passed']) for r in AS), sum(T(r['native_official_passed']) for r in AS))
show("abl FL>native mean",nat_s,fl_s); show("abl FL>native pass",nat_p,fl_p)
show("abl struct>FL mean",fl_s,st_s); show("abl struct>FL pass",fl_p,st_p)
