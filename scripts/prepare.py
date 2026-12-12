"""Build reproducible grouped train/val manifests with paths relative to dataset/."""
import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedGroupKFold

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import DEFAULTS, directory
from freshcheck.manifest import FIELDS, validate_manifest
from check_pairs import pairs


def split(rows, links):
    sources = {r["relative_path"]:r["source"] for r in rows}
    parents = {s:s for s in sources.values()}

    def root(s):
        while s != parents[s]:
            parents[s] = parents[parents[s]]
            s = parents[s]
        return s

    for a,b,_ in links:
        x,y = root(sources[a]),root(sources[b])
        parents[max(x,y)] = min(x,y)
    groups = [root(r["source"]) for r in rows]
    labels = np.array([r["label"] for r in rows])
    counts = Counter(labels)
    cv = StratifiedGroupKFold(5, shuffle=True, random_state=DEFAULTS["seed"])

    def imbalance(indices):
        actual = Counter(labels[indices])
        return sum((actual[k]/n - .2)**2 for k,n in counts.items())

    val = set(min((v for _,v in cv.split(labels,labels,groups)), key=imbalance))
    result = []
    for i,r in enumerate(rows):
        state,fruit = r["label"].split("_")
        result.append(dict(dict.fromkeys(FIELDS,"unknown"), image_id=r["sha256"],
            relative_path=r["relative_path"], split="val" if i in val else "train",
            fruit_type=fruit, freshness=state, label=r["label"], source_type="kaggle",
            source_page_url="https://www.kaggle.com/datasets/sriramr/fruits-fresh-and-rotten-for-classification",
            sha256=r["sha256"], group_id=hashlib.sha256(groups[i].encode()).hexdigest(),
            exclusion_reason=""))
    validate_manifest(result)
    return result


if __name__ == "__main__":
    base = directory("data_dir") / "metadata"
    with (base / "kaggle_inventory.csv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["subset"]=="train" and not r["error"]]
    if "--smoke" in sys.argv:
        unique = {}
        for r in rows:
            unique.setdefault(r["source"],r)
        rows = list(unique.values())[::10]
    result = split(rows, pairs(rows))
    for name in ("train","val"):
        part = [r for r in result if r["split"]==name]
        print(name,len(part),len({r["group_id"] for r in part}),Counter(r["label"] for r in part))
        if "--smoke" not in sys.argv:
            with (base / (name+".csv")).open("x", newline="",encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(part)
