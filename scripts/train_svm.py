"""Train M1/M2 on train only, export validation predictions for selection."""
import argparse
import csv
import hashlib
import json
import os
import platform
import sys
from pathlib import Path
from uuid import uuid4

import joblib
import numpy as np
import sklearn
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import ROOT, DEFAULTS, directory
from freshcheck.evaluate import prediction_rows, evaluate
from freshcheck.features import features
from freshcheck.splits import load
from freshcheck.labels import LABELS
from freshcheck.manifest import PREDICTION_FIELDS, validate_manifest

SEED = DEFAULTS["seed"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--full",action="store_true")
    parser.add_argument("--kernel",choices=["linear","rbf"],default="linear")
    parser.add_argument("--C",type=float,default=1.)
    parser.add_argument("--gamma",default="scale")
    args = parser.parse_args()
    train = load("train",0 if args.full else 12)
    val = load("val",0 if args.full else 3)
    rows = train + val
    validate_manifest(rows)
    y = np.array(list(validate_manifest(train).values()))
    expected = validate_manifest(val)
    root = Path(os.getenv("FRESHCHECK_KAGGLE_DIR",ROOT / "dataset"))
    x = np.stack([np.concatenate(features(root/r["relative_path"])) for r in rows])
    folds = list(StratifiedGroupKFold(3,shuffle=True,random_state=SEED).split(
        x[:len(y)],y,[r["group_id"] for r in train]))
    for a,b in folds:
        if min(len(set(y[a])),len(set(y[b]))) != 6:
            raise ValueError("Missing calibration class")
    mode = "full" if args.full else "smoke"
    out = directory("results_dir") / f"svm-{mode}-{uuid4().hex}"
    out.mkdir(parents=True)
    print(out,flush=True)
    config = dict(vars(args),seed=SEED,classes=LABELS,device="cpu",python=platform.python_version(),
                  numpy=np.__version__,sklearn=sklearn.__version__,calibration="3-fold grouped sigmoid ensemble",
                  train_n=len(y),val_n=len(val),rows_sha256=hashlib.sha256(
                      json.dumps(rows,sort_keys=True).encode()).hexdigest())
    (out/"config.json").write_text(json.dumps(config,indent=2))
    for name,width in (("M1",1024),("M2",1034)):
        gamma = args.gamma if args.gamma=="scale" else float(args.gamma)
        base = make_pipeline(StandardScaler(),SVC(kernel=args.kernel,C=args.C,gamma=gamma,random_state=SEED))
        clf = CalibratedClassifierCV(base,cv=folds,method="sigmoid",ensemble=True)
        clf.fit(x[:len(y),:width],y)
        if list(clf.classes_) != list(range(6)):
            raise ValueError("Probability order mismatch")
        predictions = prediction_rows(expected,clf.predict_proba(x[len(y):,:width]))
        with (out/f"{name}.csv").open("x",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=PREDICTION_FIELDS)
            writer.writeheader()
            writer.writerows(predictions)
        metrics = evaluate(predictions,expected,[i/100 for i in range(20,101)])
        (out/f"{name}.json").write_text(json.dumps(metrics,indent=2,allow_nan=False))
        joblib.dump(clf,out/f"{name}.joblib")
        print(name,mode,"validation rows",len(predictions),flush=True)


if __name__ == "__main__":
    main()
