"""Verify saved validation predictions and summarize explicitly selected runs."""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import directory
from freshcheck.evaluate import evaluate
from freshcheck.labels import LABELS
from freshcheck.manifest import validate_manifest
from freshcheck.splits import load


def summarize(paths):
    train, val = load("train", 0), load("val", 0)
    validate_manifest(train + val)
    expected = validate_manifest(val)
    digest = hashlib.sha256(json.dumps(train + val, sort_keys=True).encode()).hexdigest()
    reports = {}
    for path in paths:
        cfg = json.loads((path / "config.json").read_text())
        if cfg["rows_sha256"] != digest or tuple(cfg["classes"]) != LABELS:
            raise ValueError(f"Split or class mismatch in {path}")
        cnn = "model" in cfg
        for model in ([cfg["model"]] if cnn else ["M1", "M2"]):
            if model in reports:
                raise ValueError(f"Duplicate model {model}")
            with (path / ("val.csv" if cnn else model+".csv")).open(newline="") as f:
                metrics = evaluate(csv.DictReader(f), expected, [i/100 for i in range(20,101)])
            stored = json.loads((path / ("metrics.json" if cnn else model+".json")).read_text())
            best = stored.pop("best_epoch", None)
            if stored != metrics:
                raise ValueError(f"Prediction and metric mismatch for {model}")
            history = []
            if cnn:
                history = [json.loads(s) for s in (path/"history.jsonl").read_text().splitlines()]
                peak = max(history,key=lambda h:h["val_macro_f1"])
                if (best != peak["epoch"] or abs(peak["val_macro_f1"]-metrics["macro_f1"])>1e-8
                        or not (path/"best.pt").stat().st_size):
                    raise ValueError(f"Best epoch mismatch for {model}")
            reports[model] = dict(model=model,run=path.name,epochs=len(history) or None,
                                  best_epoch=best,epoch_seconds=sum(h["epoch_seconds"] for h in history) or None,
                                  **{k:v for k,v in metrics.items() if k not in ("by_class","confusion","selective")},
                                  false_fresh=metrics["selective"][0]["false_fresh"])
    return list(reports.values())


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", nargs="+",type=Path)
    args = parser.parse_args()
    rows = summarize(args.runs)
    dest = directory("results_dir") / ("validation-"+uuid4().hex+".csv")
    with dest.open("x",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(dest)
    print(dest.read_text())
