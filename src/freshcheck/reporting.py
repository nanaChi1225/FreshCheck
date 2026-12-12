"""Shared summaries for validation and locked evaluation."""
import csv
import hashlib
import json

from .evaluate import evaluate
from .manifest import PROBS, validate_manifest
from .statistics import comparisons

GRID = [i/100 for i in range(20,101)]
MODELS = ("M1", "M2", "M3", "M4", "M5")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))


def table(path, rows):
    if not rows:
        raise ValueError(f"Empty table {path}")
    with path.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n",encoding="utf-8")


def choose(curve):
    eligible = [r for r in curve if r["coverage"] >= .9]
    return max(eligible,key=lambda r:(r["accepted_accuracy"],r["coverage"],-r["threshold"]))


def report(out, manifest, predictions, *, locked=None):
    """Use a validation grid only when a test lock is absent."""
    split = "val" if locked is None else "test"
    if any(r["split"] != split for r in manifest):
        raise ValueError("Split and threshold policy disagree")
    expected = validate_manifest(manifest)
    summary, curves, per_class, errors, subgroups = [], [], [], [], []
    all_metrics, aligned, decisions = {}, {}, {}
    for model in MODELS:
        rows = predictions[model]
        thresholds = GRID if locked is None else [locked[model]["threshold"]]
        m = evaluate(rows, expected, thresholds)
        all_metrics[model] = m
        selected = (choose(m["selective"]) if locked is None else m["selective"][-1])
        decisions[model] = selected
        summary.append(dict(model=model, **{k:v for k,v in m.items()
                            if k not in ("selective","confusion","by_class")},
                            false_fresh=m["selective"][0]["false_fresh"],
                            threshold=selected["threshold"], coverage=selected["coverage"],
                            accepted_accuracy=selected["accepted_accuracy"],
                            rejected=selected["rejected"], accepted_false_fresh=selected["false_fresh"]))
        curves.extend(dict(model=model,**s) for s in m["selective"])
        per_class.extend(dict(model=model,label=k,**v) for k,v in m["by_class"].items())
        by_id = {r["image_id"]:r for r in rows}
        aligned[model] = [int(by_id[k]["y_pred"]) for k in expected]
        for uid, truth in expected.items():
            r=by_id[uid]
            spoiled = sum(float(r[k]) for k in PROBS[1::2])>=.5
            if int(r["y_pred"])!=truth or spoiled!=bool(truth%2):
                errors.append(dict(model=model, image_id=uid, truth=truth, prediction=r["y_pred"],
                                   confidence=float(r["confidence"]), false_fresh=bool(truth%2 and not spoiled),
                                   accepted=float(r["confidence"])>=selected["threshold"]))
        if split=="test":
            for field in ("source_type","background","lighting","severity","fruit_type"):
                for value in sorted({r[field] for r in manifest}):
                    subset = {r["image_id"]:expected[r["image_id"]] for r in manifest if r[field]==value}
                    group = evaluate([by_id[k] for k in subset], subset)
                    subgroups.append(dict(model=model,field=field,value=value,n=len(subset),
                                          accuracy=group["accuracy"],spoiled_recall=group["spoiled_recall"]))
    table(out/"summary.csv",summary)
    table(out/"coverage.csv",curves)
    table(out/"classes.csv",per_class)
    write_json(out/"metrics.json",all_metrics)
    if subgroups:
        table(out/"subgroups.csv",subgroups)
    if errors:
        table(out/"errors.csv",sorted(errors,key=lambda r:-r["confidence"]))
    groups = [r["group_id"] for r in manifest]
    table(out/"paired.csv",comparisons(list(expected.values()),aligned,groups))
    return decisions
