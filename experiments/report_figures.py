"""Figures for the final report. Run from the repository root: python -m experiments.report_figures

Needs matplotlib (pip install matplotlib). Writes report/fig1_quality.png, fig2_runtime.png and fig3_budget.png.
The expected optimum uses the Held-Karp ratio fit of Johnson and McGeoch (1997) plus 0.7%, for a square of area 90 x 90.
"""
import os
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
OUT="report/"
os.makedirs(OUT, exist_ok=True)
A=["Steepest HC","First-choice HC","Random-restart HC","Simulated Annealing"]
C={"Steepest HC":"#0a9e85","First-choice HC":"#2563c9","Random-restart HC":"#9b8cf0","Simulated Annealing":"#e8590c"}
M={"Steepest HC":"o","First-choice HC":"s","Random-restart HC":"D","Simulated Annealing":"^"}
LS={"Steepest HC":"-","First-choice HC":"-","Random-restart HC":"--","Simulated Annealing":"-"}
INK="#1f2a28"; MUT="#5b6e6a"; GRID="#e6ecea"
plt.rcParams.update({"font.family":"serif","font.serif":["Times New Roman","Liberation Serif","DejaVu Serif"],"font.size":9,
 "axes.edgecolor":"#9aa8a5","axes.labelcolor":INK,"xtick.color":MUT,"ytick.color":MUT,"axes.spines.top":False,"axes.spines.right":False})
d=pd.read_csv("data/benchmark.csv")
best=d.groupby("map_id").final_distance.transform("min")
d["above_best"]=(d.final_distance/best-1)*100
sizes=[10,25,50,100,200]
def style(ax,ylab):
    ax.set_xscale("log"); ax.set_xticks(sizes); ax.set_xticklabels(sizes); ax.minorticks_off()
    ax.set_xlabel("Locations (including depot)"); ax.set_ylabel(ylab); ax.grid(axis="y",color=GRID,lw=.6); ax.set_axisbelow(True)
# Fig 1
g=d.groupby(["map_size","algorithm"]).above_best.mean().unstack()
fig,ax=plt.subplots(figsize=(6.2,2.9),dpi=300)
for a in A:
    y=g[a].where(g[a]>0)
    ax.plot(sizes,y,LS[a],color=C[a],lw=1.6,marker=M[a],ms=5,mec="white",mew=.8,label=a,zorder=3 if a!="Random-restart HC" else 4)
ax.set_yscale("log"); ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:g}%"))
ax.set_ylim(0.02,2000)
ax.annotate("SA: 0% at 10 locations\n(optimal in all 60 runs)",xy=(10,0.022),xytext=(13,0.03),fontsize=7.5,color=MUT,va="bottom")
ax.annotate("Steepest and Random-restart\nidentical from 50 locations",xy=(140,700),xytext=(150,40),fontsize=7.5,color=MUT,ha="center",va="center",
  arrowprops=dict(arrowstyle="-",color=MUT,lw=.6))
style(ax,"Mean % above best tour found (log)")
ax.legend(frameon=False,ncol=4,fontsize=8,loc="upper center",bbox_to_anchor=(.5,1.16),handlelength=2.6)
fig.tight_layout(); fig.savefig(OUT+"fig1_quality.png"); plt.close(fig)
# Fig 2 runtime
r=d.groupby(["map_size","algorithm"]).runtime_ms.mean().unstack()
fig,ax=plt.subplots(figsize=(6.2,2.6),dpi=300)
for a in A:
    ax.plot(sizes,r[a],LS[a],color=C[a],lw=1.6,marker=M[a],ms=5,mec="white",mew=.8,label=a)
ax.set_yscale("log"); ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:g}"))
style(ax,"Mean runtime (ms, log scale)")
ax.legend(frameon=False,ncol=4,fontsize=8,loc="upper center",bbox_to_anchor=(.5,1.18),handlelength=2.6)
fig.tight_layout(); fig.savefig(OUT+"fig2_runtime.png"); plt.close(fig)
# Fig 3 budget sweep
s=pd.read_csv("data/budget_sweep/budget_sweep.csv")
fig,axes=plt.subplots(1,2,figsize=(6.4,2.8),dpi=300,sharey=True)
B=[80000,320000,1000000]
for ax,n in zip(axes,[100,200]):
    c=.70805+.52229/np.sqrt(n)+1.31572/n-3.07474/n**1.5; opt=c*np.sqrt(n*8100)*1.007
    t=s[s.map_size==n].groupby(["budget","algorithm"]).final_distance.mean().unstack()
    t=(t/opt-1)*100
    for a in A:
        ax.plot(B,t[a],LS[a],color=C[a],lw=1.6,marker=M[a],ms=5,mec="white",mew=.8,label=a)
    ax.set_xscale("log"); ax.set_xticks(B); ax.set_xticklabels(["80k","320k","1M"]); ax.minorticks_off()
    ax.set_yscale("log"); ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:g}%"))
    ax.set_title(f"{n} locations",fontsize=9,color=INK); ax.set_xlabel("Evaluation budget per run")
    ax.grid(axis="y",color=GRID,lw=.6); ax.set_axisbelow(True)
axes[0].set_ylabel("Mean % above expected optimum")
h,l=axes[0].get_legend_handles_labels()
fig.legend(h,l,frameon=False,ncol=4,fontsize=8,loc="upper center",bbox_to_anchor=(.5,1.0),handlelength=2.6)
fig.tight_layout(rect=(0,0,1,.9)); fig.savefig(OUT+"fig3_budget.png"); plt.close(fig)
