"""Validate checkpoint deployment on validation images or evaluate a frozen test."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from uuid import uuid4

import joblib
import numpy as np
import torch
from torch.utils.data import DataLoader

from prepare_test import DATA, LOCK, POLICY, ROOT, frozen
from freshcheck.config import directory
from freshcheck.device import select_device
from freshcheck.evaluate import prediction_rows
from freshcheck.features import features
from freshcheck.labels import LABELS
from freshcheck.manifest import PROBS, validate_manifest
from freshcheck.reporting import MODELS, digest, read_csv, report, table, write_json
from freshcheck.resnet import Photos, build
from freshcheck.splits import load


def infer(rows, root, models, device):
    expected=validate_manifest(rows)
    batch=DataLoader(Photos(rows,root,"M3",{},False),batch_size=32,shuffle=False)
    x=np.stack([np.concatenate(features(root/r["relative_path"])) for r in rows])
    output={}
    for name in MODELS:
        spec=models[name]
        path=directory("results_dir") / spec["run"] / spec["filename"]
        if digest(path)!=spec["sha256"]:
            raise ValueError(f"Unrecognized {name} checkpoint")
        if name in ("M1","M2"):
            clf=joblib.load(path)
            if list(clf.classes_)!=list(range(6)):
                raise ValueError("SVM class order changed")
            probs=clf.predict_proba(x[:,:1024] if name=="M1" else x)
        else:
            net=build(name,None)
            net.load_state_dict(torch.load(path,map_location="cpu",weights_only=True))
            net.to(device).eval()
            with torch.inference_mode():
                probs=torch.cat([net(inputs.to(device)).softmax(1).cpu() for inputs,_ in batch]).numpy()
        output[name]=prediction_rows(expected,probs)
    return output


def main(final,device):
    policy=json.loads(POLICY.read_text())
    models=policy["models"]
    validation=POLICY.parent/"summary.csv"
    if tuple(policy["labels"])!=LABELS or digest(validation)!=policy["validation_summary_sha256"]:
        raise ValueError("Validation policy mismatch")
    split=load("train",0)+load("val",0)
    if hashlib.sha256(json.dumps(split,sort_keys=True).encode()).hexdigest()!=policy["rows_sha256"]:
        raise ValueError("Training split changed")
    if not final:
        rows=load("val",2)
        root=Path(os.getenv("FRESHCHECK_KAGGLE_DIR",ROOT/"dataset"))
        for name,preds in infer(rows,root,models,device).items():
            saved=directory("results_dir")/models[name]["run"]
            refs=read_csv(saved/(name+".csv" if name in ("M1","M2") else "val.csv"))
            by_id={r["image_id"]:r for r in refs}
            for r in preds:
                old=by_id[r["image_id"]]
                np.testing.assert_allclose([r[k] for k in PROBS],[float(old[k]) for k in PROBS],atol=1e-4)
            print(name,len(preds),"validation predictions reproduced")
        return
    rows=frozen()
    preds=infer(rows,DATA,models,device)
    out=directory("results_dir")/("independent-"+uuid4().hex)
    out.mkdir(parents=True)
    for name,values in preds.items():
        table(out/(name+".csv"),values)
    report(out,rows,preds,locked=models)
    val={r["model"]:r for r in read_csv(validation)}
    gaps=[]
    for row in read_csv(out/"summary.csv"):
        name=row["model"]
        gaps.append(dict(model=name,**{k:float(val[name][k])-float(row[k])
                                      for k in ("accuracy","macro_f1","spoiled_recall")}))
    table(out/"validation_minus_test.csv",gaps)
    write_json(out/"policy.json",policy)
    write_json(out/"input.json",dict(lock=json.loads(LOCK.read_text()),device=str(device)))
    print(out)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--final",action="store_true",help="Requires an explicitly frozen independent set")
    parser.add_argument("--device",default="cpu")
    args=parser.parse_args()
    main(args.final,select_device(args.device))
