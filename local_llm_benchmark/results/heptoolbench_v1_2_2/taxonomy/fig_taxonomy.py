import csv, collections, matplotlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
matplotlib.use("Agg")
import matplotlib.pyplot as plt
C=list(csv.DictReader(open(HERE/"cohort_v122.csv"))); P=list(csv.DictReader(open(HERE/"probe_classification.csv")))
order=[("PASSED","passed","#1b7a5a"),("FORMAT_ONLY","format only","#e0a030"),("SYNTAX_CONVENTION","syntax or convention","#1f8290"),
       ("PHYSICS_AND_INTERFACE","physics and interface","#8b6db0"),("PHYSICS_ONLY","physics only","#d43a2b"),("UNRESOLVED","unresolved","#b0b0b0")]
pmap={"BOTH":"PHYSICS_AND_INTERFACE","INTERFACE_ONLY":"SYNTAX_CONVENTION","FORMAT_ONLY":"FORMAT_ONLY","PHYSICS_ONLY":"PHYSICS_ONLY","NO_ERROR":"PASSED"}
def counts(rows,col,probe=False):
    c=collections.Counter((pmap[r[col]] if probe else r[col]) for r in rows); return c
groups=[("All native tasks, 42 deployments $\\times$ 8 tasks ($n=336$)",C,False),
        ("Matched native tasks, 42 deployments $\\times$ 5 tasks ($n=210$)",[r for r in C if r["matched"]=="True"],False),
        ("Probe, Qwen2.5-Coder 7B, one request $\\times$ 100 generations ($n=100$)",P,True)]
fig,ax=plt.subplots(figsize=(9.6,5.0)); y=0; yt=[]; yl=[]; gl=[]
for name,rows,probe in groups:
    ax.text(0,y+0.62,name,ha="left",va="bottom",fontsize=9.5,fontweight="bold"); ys=[]
    for col in ("primary","conservative"):
        c=counts(rows,col,probe); n=len(rows); left=0
        for k,lab,colr in order:
            v=c.get(k,0)
            if v:
                w=100*v/n; ax.barh(y,w,left=left,color=colr,edgecolor="white",height=0.78)
                if w>3.2: ax.text(left+w/2,y,str(v),ha="center",va="center",color="white",fontsize=9,fontweight="bold")
                left+=w
        yt.append(y); yl.append(col); ys.append(y); y-=1
    y-=1.0
ax.set_yticks(yt); ax.set_yticklabels(yl,fontsize=9)
ax.set_xlim(0,100); ax.set_xlabel("Percentage of native-syntax outputs",fontsize=10)
for s in ("top","right","left"): ax.spines[s].set_visible(False)
ax.tick_params(axis="y",length=0); ax.grid(axis="x",color="#dddddd"); ax.set_axisbelow(True)
h=[plt.Rectangle((0,0),1,1,color=c) for _,_,c in order]
ax.legend(h,[l for _,l,_ in order],ncol=6,loc="lower center",bbox_to_anchor=(0.45,1.04),frameon=False,fontsize=8.5,handlelength=1.4,columnspacing=1.0)
plt.subplots_adjust(left=0.12,right=0.98,top=0.88,bottom=0.11)
plt.savefig(HERE/"fig_native_error_taxonomy.png",dpi=250); plt.savefig(HERE/"fig_native_error_taxonomy.pdf")
