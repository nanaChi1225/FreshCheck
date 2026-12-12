"""Draw report figures from saved evaluation metrics."""
import argparse
import json
import os
from pathlib import Path

os.environ.setdefault("MPLBACKEND","Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

COLORS = ["#526277","#3176af","#28866d","#ce7730","#793f98"]
NAMES = ["Fresh apple","Spoiled apple","Fresh banana","Spoiled banana","Fresh orange","Spoiled orange"]
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,
                     "axes.titleweight":"bold","axes.titlelocation":"left","axes.titlepad":10})


def save(fig, folder, name):
    fig.savefig(folder/(name+".png"),dpi=180,bbox_inches="tight",facecolor="white")
    plt.close(fig)


def confusion(folder, scores, split):
    fig, axes = plt.subplots(2,3,figsize=(14,9),layout="constrained")
    for ax,(model,m) in zip(axes.flat,scores.items()):
        cm=np.asarray(m["confusion"])
        norm=cm/np.maximum(1,cm.sum(1,keepdims=True))
        ax.imshow(norm,cmap="Blues",vmin=0,vmax=1)
        for (i,j),value in np.ndenumerate(cm):
            ax.text(j,i,str(value),ha="center",va="center",
                    color="white" if norm[i,j]>.55 else "#153551")
        ax.set_xticks(range(6),["FA","SA","FB","SB","FO","SO"])
        ax.set_yticks(range(6),NAMES)
        ax.set_title(f"{model}    {m['accuracy']:.2%} accuracy")
    legend=axes.flat[-1]
    legend.axis("off")
    legend.text(.08,.84,"Reading the matrices",fontsize=15,weight="bold")
    legend.text(.08,.73,"Rows show true classes. Columns show predictions.\nCells show counts. Shading shows the fraction\nof each true class.",va="top",linespacing=1.6)
    legend.text(.08,.4,"FA / SA    Fresh / spoiled apple\nFB / SB    Fresh / spoiled banana\nFO / SO    Fresh / spoiled orange",linespacing=1.8,va="top")
    fig.suptitle(f"{split}   •   Six-class confusion matrices   /   n = {scores['M1']['n']:,}",fontsize=17)
    save(fig,folder,"confusion")


def trends(folder, histories):
    fig,axes=plt.subplots(1,2,figsize=(12,4),layout="constrained")
    for ax,metric,title in zip(axes,["train_loss","val_macro_f1"],["Training cross-entropy","Validation Macro-F1"]):
        for color,(model,rows) in zip(COLORS[2:],histories.items()):
            x=[r["epoch"] for r in rows]
            y=[r[metric] for r in rows]
            ax.plot(x,y,"o-",label=model,color=color,ms=4)
            if metric=="val_macro_f1":
                i=int(np.argmax(y))
                ax.scatter(x[i],y[i],s=130,edgecolors=color,facecolors="none")
        if metric=="train_loss":
            ax.set_yscale("log")
        ax.set_title(title+("   ·   log scale" if metric=="train_loss" else "   ·   best epoch circled"))
        ax.set_xlabel("Epoch")
        ax.set_xticks(range(1,max(map(len,histories.values()))+1))
        ax.grid(alpha=.2)
        ax.legend(frameon=False)
    save(fig,folder,"learning")


def coverage(folder, scores):
    fig,axes=plt.subplots(1,2,figsize=(12,4.6),layout="constrained")
    for color,(model,m) in zip(COLORS,scores.items()):
        points=[p for p in m["selective"] if p["accepted_accuracy"] is not None]
        t=[p["threshold"] for p in points]
        c=[p["coverage"] for p in points]
        a=[p["accepted_accuracy"] for p in points]
        axes[0].plot(t,c,label=model,color=color)
        axes[1].plot(c,a,label=model,color=color)
        choice=json.loads((folder/"policy.json").read_text())["models"][model]["threshold"]
        i=t.index(choice)
        for ax,x,y in zip(axes,[t,c],[c,a]):
            ax.scatter(x[i],y[i],color=color,edgecolors="white",s=57,zorder=4)
    for ax,title,xlabel in zip(axes,["Coverage","Accuracy among accepted predictions"],
                               ["Maximum probability threshold","Coverage"]):
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.grid(alpha=.2)
        ax.yaxis.set_major_formatter(PercentFormatter(1))
    axes[1].xaxis.set_major_formatter(PercentFormatter(1))
    axes[0].axhline(.9,color="#667788",ls="--",lw=1)
    axes[1].axvline(.9,color="#667788",ls="--",lw=1)
    fig.legend(*axes[0].get_legend_handles_labels(),loc="outside lower center",ncol=5,frameon=False)
    fig.suptitle("Validation   •   Dots mark selected thresholds at ≥90% coverage",fontsize=14)
    save(fig,folder,"coverage")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("folder",type=Path)
    folder=parser.parse_args().folder
    scores=json.loads((folder/"metrics.json").read_text())
    history=folder/"histories.json"
    confusion(folder,scores,"Validation" if history.exists() else "Independent test")
    if history.exists():
        trends(folder,json.loads(history.read_text()))
        coverage(folder,scores)
