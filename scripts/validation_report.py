"""Recompute seed-441 validation evidence and lock checkpoints before test."""
import argparse
import json
from pathlib import Path

from compare_validation import summarize
from freshcheck.config import ROOT, directory
from freshcheck.labels import LABELS
from freshcheck.reporting import MODELS, digest, read_csv, report, write_json
from freshcheck.splits import load

PRIMARY = ["svm-full-db67007ee4dd45a79c707940df4c1d16",
           "M3-full-4c449e77a8a740b4a09e26d84e1ebe04",
           "M4-full-4101cad5f43e4833a254fc30883f9cd9",
           "M5-full-b2f723b681a144bb94d6f41c8e89cd21"]


def main(out):
    paths = [directory("results_dir")/name for name in PRIMARY]
    checked = summarize(paths)
    out.mkdir(exist_ok=True,parents=True)
    predictions, models, histories = {}, {}, {}
    for name,path,info in zip(MODELS,[paths[0],*paths],checked,strict=True):
        cfg=json.loads((path/"config.json").read_text())
        if info["model"]!=name or cfg["seed"]!=441:
            raise ValueError(name)
        svm = name in ("M1","M2")
        predictions[name]=read_csv(path/(name+".csv" if svm else "val.csv"))
        checkpoint = path/(name+".joblib" if svm else "best.pt")
        models[name]=dict(run=path.name,filename=checkpoint.name,sha256=digest(checkpoint),
                          best_epoch=info["best_epoch"],epochs=info["epochs"])
        if not svm:
            histories[name]=[json.loads(s) for s in (path/"history.jsonl").read_text().splitlines()]
    write_json(out/"histories.json",histories)
    decisions=report(out,load("val",0),predictions)
    for name in MODELS:
        models[name]["threshold"]=decisions[name]["threshold"]
    policy=dict(seed=441,labels=LABELS,minimum_coverage=.9,models=models,
                rows_sha256=cfg["rows_sha256"],validation_summary_sha256=digest(out/"summary.csv"))
    lock=out/"policy.json"
    if lock.exists() and json.loads(lock.read_text())!=json.loads(json.dumps(policy)):
        raise ValueError("Refusing to change existing policy")
    write_json(lock,policy)
    print((out/"summary.csv").read_text())


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=ROOT/"reports/validation")
    main(parser.parse_args().out)
