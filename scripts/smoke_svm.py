"""Exercise M1/M2 on a few groups per class without reporting study metrics."""
import csv
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import ROOT, directory
from freshcheck.features import features
from freshcheck.manifest import validate_manifest

base = directory("data_dir") / "metadata"
root = Path(os.getenv("FRESHCHECK_KAGGLE_DIR", ROOT / "dataset"))


def read(name):
    with (base / (name+".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


rows = read("train")+read("val")
ids = validate_manifest(rows)
side = {r["relative_path"]:r["split"] for r in rows}
sources = {}
for row in read("kaggle_inventory"):
    if row["subset"]=="train" and not row["error"]:
        split = side[row["relative_path"]]
        assert sources.setdefault(row["source"],split)==split
links = read("kaggle_review")
assert all(side[p["left"]]==side[p["right"]] for p in links)
print("Verified source families and candidate pairs:",len(sources),len(links))


def sample(name, limit):
    groups, counts, x, y = set(), Counter(), [], []
    for r in rows:
        label = ids[r["image_id"]]
        if r["split"]!=name or counts[label]>=limit or r["group_id"] in groups:
            continue
        groups.add(r["group_id"])
        counts[label]+=1
        color,texture = features(root / r["relative_path"])
        assert np.allclose([color.sum(),texture.sum()],1)
        x.append(np.r_[color,texture])
        y.append(label)
    assert len(x)==6*limit
    return np.array(x),y


train,y = sample("train",5)
val,_ = sample("val",2)
for size in (1024,1034):
    model = make_pipeline(StandardScaler(),SVC(C=1,kernel="linear"))
    model.fit(train[:,:size],y)
    pred = model.predict(val[:,:size])
    assert pred.shape==(12,) and set(pred)<=set(range(6))
    print("Smoke passed",size,train.shape[0],len(pred))
