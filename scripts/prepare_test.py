"""Draft, audit and freeze reviewed data in separate explicit steps."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.fft import dctn

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from freshcheck.config import ROOT, directory
from freshcheck.curation import merge, select
from freshcheck.manifest import validate_manifest
from freshcheck.reporting import digest, read_csv, table, write_json
from freshcheck.splits import load
from freshcheck.review_summary import describe

DATA=directory("data_dir")
META=DATA/"metadata"
POLICY=ROOT/"reports/validation/policy.json"
DRAFT=META/"adjudication.csv"
TEST=META/"test.csv"
LOCK=META/"test.lock.json"


def draft(exports):
    if DRAFT.exists():
        raise FileExistsError("Preserve the current adjudication sheet before drafting another")
    paths={}
    for folder in ("candidates","raw"):
        for p in (DATA/folder).rglob("*"):
            if p.is_file() and p.suffix.lower() in (".jpg",".jpeg",".png",".webp"):
                paths[digest(p)]=p.relative_to(DATA).as_posix()
    reviews=[r for export in exports for r in read_csv(export)]
    for review in reviews:
        uid=review["image_id"]
        if len(uid)!=64 or any(c not in "0123456789abcdef" for c in uid):
            raise ValueError("Invalid image ID")
        sidecar=DATA/"candidates"/(uid+".json")
        if sidecar.is_file():
            meta=json.loads(sidecar.read_text())
            for field in ("source_type","query","source_page_url","image_url","retrieved_at"):
                review[field]=meta[field]
    rows=list(merge(reviews,paths))
    table(DRAFT,rows)
    print(DRAFT, len(rows),Counter(r["agreement"] for r in rows))


def verify_files(rows):
    validate_manifest(load("train",0)+load("val",0)+rows)
    for r in rows:
        path=(DATA/r["relative_path"]).resolve()
        if not any(path.is_relative_to((DATA/d).resolve()) for d in ("raw","candidates")):
            raise ValueError(f"Outside reviewed folders: {path}")
        if digest(path)!=r["sha256"] or r["sha256"]!=r["image_id"]:
            raise ValueError(f"Image mismatch: {path}")


def audit(rows):
    verify_files(rows)
    inventory=read_csv(META/"kaggle_inventory.csv")
    hashes={r["sha256"]:int(r["phash"],16) for r in inventory if r["phash"]}
    groups={}
    flags=[]
    unresolved=False
    for r in rows:
        uid=r["image_id"]
        if uid in hashes:
            raise ValueError(f"Exact duplicate: {uid}")
        with Image.open(DATA/r["relative_path"]) as im:
            px=im.convert("L").resize((32,32),Image.Resampling.LANCZOS)
            low=dctn(np.asarray(px),type=2)[:8,:8]
            h=int(np.packbits(low>np.median(low)).tobytes().hex(),16)
        for other,previous in hashes.items():
            dist=(h^previous).bit_count()
            if dist>4:
                continue
            shared=groups.get(other)==r["group_id"]
            reviewed=r["pair_reviewed"]=="distinct"
            if not (shared or reviewed):
                unresolved=True
            flags.append(dict(image_id=uid,other=other,hamming=dist,
                              other_split="test" if other in groups else "kaggle",
                              shared_group=shared,declared_distinct=reviewed))
        hashes[uid]=h
        groups[uid]=r["group_id"]
    write_json(META/"test_pair_review.json",flags)
    print(len(rows),Counter(r["label"] for r in rows),Counter(r["source_type"] for r in rows))
    if unresolved:
        raise ValueError("Inspect test_pair_review.json and resolve flagged pairs before freeze")


def freeze():
    if LOCK.exists() or TEST.exists():
        raise FileExistsError("Existing test artifacts protected")
    reviews=read_csv(DRAFT)
    rows=select(reviews)
    audit(rows)
    write_json(META/"review_summary.json",describe(reviews))
    table(TEST,rows)
    write_json(LOCK,dict(manifest=digest(TEST),policy=digest(POLICY),review=digest(DRAFT),n=len(rows)))


def frozen():
    lock=json.loads(LOCK.read_text())
    if lock["manifest"]!=digest(TEST) or lock["policy"]!=digest(POLICY):
        raise ValueError("Manifest or prediction policy changed")
    rows=read_csv(TEST)
    if any(r["split"]!="test" for r in rows) or len(rows)!=lock["n"]:
        raise ValueError("Invalid frozen test split")
    verify_files(rows)
    return rows


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["draft","audit","freeze"])
    parser.add_argument("exports",type=Path,nargs="*")
    args=parser.parse_args()
    if args.action=="draft":
        draft(args.exports or sorted((DATA/"reviews").glob("*.csv")))
    elif args.action=="audit":
        audit(select(read_csv(DRAFT)))
    else:
        freeze()
