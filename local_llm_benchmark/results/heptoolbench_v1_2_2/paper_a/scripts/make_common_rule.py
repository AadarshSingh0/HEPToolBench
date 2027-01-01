#!/usr/bin/env python3
"""Fig. 5 and Tables 5, 6 and 11 of the paper, with both forms cleaned in the same way.

Reads only released records:
  ../../symmetric/symmetric_records.csv   (208 matched units, tolerant view)
  ../../ablation/ablation_records.csv     (163 units with a saved native response)
Prints the table rows and writes figures/fig2_interface_effect_common_rule.png.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
V122 = HERE.parents[1]
OUT = HERE.parent / "figures"


def yes(s):
    return s.astype(str).eq("True")


def line(label, n_pass, n, mean):
    return f"{label}: {n_pass}/{n} ({mean:.3f})"


S = pd.read_csv(V122 / "symmetric" / "symmetric_records.csv")
S = S[yes(S.in_matched_208)].copy()
S["score"] = S.tolerant_score.astype(float)
S["ok"] = yes(S.tolerant_passed)
assert len(S) == 416


def both(d):
    out = []
    for side in ("native", "structured"):
        g = d[d.side == side]
        out.append(line(side, int(g.ok.sum()), len(g), g.score.mean()))
    return "  ".join(out)


print("Table 5")
for pair, d in S.groupby("pair"):
    print(" ", pair, both(d))
print("  All five", both(S))

print("Table 11")
for c in ("small", "large", "undisclosed"):
    d = S[S.size_class == c]
    print(" ", c, d.model.nunique(), both(d))

A = pd.read_csv(V122 / "ablation" / "ablation_records.csv")
A = A[yes(A.native_response_available) & A.fieldlist_tolerant_score.notna()]
COLS = [("native", "native_tolerant"), ("field list", "fieldlist_tolerant"), ("structured", "structured_official")]
print("Table 6")
for task, d in list(A.groupby("task_id")) + [("All five", A)]:
    print(" ", task, "  ".join(
        line(n, int(yes(d[c + "_passed"]).sum()), len(d), d[c + "_score"].astype(float).mean()) for n, c in COLS))

# Fig. 5
rows = []
for model, g in S.groupby("model"):
    f, s = g[g.side == "native"], g[g.side == "structured"]
    name = f.display.iloc[0] + ("*" if len(f) < 5 else "")
    rows.append((name, f.size_class.iloc[0], f.score.mean(), s.score.mean(), int(f.ok.sum()), int(s.ok.sum())))
P = pd.DataFrame(rows, columns="name size native structured np sp".split())
P = P.sort_values("native").reset_index(drop=True)
plt.rcParams.update({"font.size": 8, "axes.labelsize": 8.6, "legend.fontsize": 7.2,
                     "axes.spines.top": False, "axes.spines.right": False})
FACE = {"small": "#1f4e79", "large": "#0f8a7a", "undisclosed": "#b5651d"}
MARK = {"small": "o", "large": "D", "undisclosed": "s"}
fig, (a, b) = plt.subplots(2, 1, figsize=(7.1, 8.6), gridspec_kw=dict(height_ratios=[1, 1.45], hspace=0.24))
a.plot([0, 1], [0, 1], color="0.5", ls="--", lw=1)
a.text(0.54, 0.465, "no effect", rotation=20, fontsize=7, color="0.5", ha="center")
for r in P.itertuples():
    a.scatter(r.native, r.structured, marker=MARK[r.size], s=42, facecolor=FACE[r.size], edgecolor="black", lw=0.4, zorder=4)
a.set(xlim=(-0.02, 1.02), ylim=(-0.05, 1.07), xlabel="Mean score, native interface", ylabel="Mean score, structured interface")
a.grid(alpha=0.2, lw=0.6)
a.set_title("(a)  Same physics request, two interfaces", loc="left", fontsize=9.4, fontweight="bold")
a.legend(handles=[Line2D([], [], marker=MARK[k], ls="none", ms=5, mfc=FACE[k], mec="black", label=t)
                  for k, t in (("small", "$<50$B"), ("large", r"$\geq50$B"), ("undisclosed", "undisclosed"))],
         frameon=False, loc="lower right")
y = np.arange(len(P))
for i, r in enumerate(P.itertuples()):
    b.annotate("", xy=(r.structured, i), xytext=(r.native, i),
               arrowprops=dict(arrowstyle="-|>", color="#2f6f4e", lw=1.15, shrinkA=1, shrinkB=1))
b.scatter(P.native, y, s=26, facecolor="#8c8fc4", edgecolor="black", lw=0.4, zorder=4, label="native")
b.scatter(P.structured, y, s=27, marker="s", facecolor="#2f6f4e", edgecolor="black", lw=0.4, zorder=5, label="structured")
b.set_yticks(y)
b.set_yticklabels([f"{r.name}   {r.np}$\\rightarrow${r.sp}" for r in P.itertuples(index=False)], fontsize=5.6)
b.set(ylim=(-0.8, len(P) - 0.2), xlim=(-0.03, 1.05), xlabel="Mean score on the five matched pairs (labels: task passes out of 5)")
b.grid(axis="x", alpha=0.2, lw=0.6)
b.tick_params(axis="y", length=0)
b.spines["left"].set_visible(False)
b.set_title("(b)  Ordered by native baseline", loc="left", fontsize=9.4, fontweight="bold")
b.legend(frameon=False, loc="upper left")
OUT.mkdir(exist_ok=True)
fig.savefig(OUT / "fig2_interface_effect_common_rule.png", dpi=300, bbox_inches="tight")
