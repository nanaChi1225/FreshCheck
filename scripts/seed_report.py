"""Aggregate only completed full M4 and M5 repeats on the original split."""
import argparse
import json
from statistics import mean, stdev

from compare_validation import summarize
from freshcheck.config import ROOT, directory
from freshcheck.reporting import table

OUT=ROOT/"reports/validation"
SEEDS=(441,42,2026)


def collect():
    index={}
    for path in directory("results_dir").glob("M[45]-full-*"):
        if not (path/"metrics.json").exists():
            continue
        config=json.loads((path/"config.json").read_text())
        key=config["model"],config["seed"]
        if key[1] not in SEEDS or config["epochs"]!=15:
            continue
        if key in index:
            raise ValueError(f"Multiple runs for {key}. Specify the intended run before aggregation.")
        index[key]=path
    return index


def main(partial):
    paths=collect()
    rows=[]
    evidence=[]
    for model in ("M4","M5"):
        common=None
        for seed in SEEDS:
            path=paths.get((model,seed))
            if path is None:
                if partial:
                    continue
                raise ValueError(f"Missing {model} seed {seed}")
            config=json.loads((path/"config.json").read_text())
            del config["seed"]
            if common is not None and config!=common:
                raise ValueError(f"Settings changed across {model} seeds")
            common=config
            row=summarize([path])[0]
            rows.append(dict(seed=seed,**row))
            for epoch in (path/"history.jsonl").read_text().splitlines():
                evidence.append(dict(model=model,seed=seed,**json.loads(epoch)))
            print(model,seed,row["best_epoch"],row["accuracy"],row["macro_f1"])
    if partial:
        return
    table(OUT/"seeds.csv",rows)
    table(OUT/"seed_histories.csv",evidence)
    summary=[]
    for model in ("M4","M5"):
        for metric in ("accuracy","macro_f1","spoiled_recall","false_fresh"):
            values=[r[metric] for r in rows if r["model"]==model]
            summary.append(dict(model=model,metric=metric,n=len(values),
                                mean=mean(values),sample_sd=stdev(values)))
    table(OUT/"seed_summary.csv",summary)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--partial",action="store_true")
    main(parser.parse_args().partial)
