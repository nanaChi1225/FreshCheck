"""Verify local or transferred training files without starting training."""
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import ROOT, directory
from freshcheck.manifest import validate_manifest
from freshcheck.splits import load


def verify():
    train, val = load("train", 0), load("val", 0)
    rows = train + val
    validate_manifest(rows)
    fingerprint = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    if fingerprint != "3f24d8d34d75977bad7388800ef7484b1f28f98038c8b7979d73e9837f73d748":
        raise ValueError("Split differs from the baseline SVM run")
    weights = directory("checkpoint_dir") / "resnet18-f37072fd.pth"
    if hashlib.sha256(weights.read_bytes()).hexdigest() != "f37072fd47e89c5e827621c5baffa7500819f7896bbacec160b1a16c560e07ec":
        raise ValueError("ImageNet weights differ from the verified local copy")
    root = Path(os.getenv("FRESHCHECK_KAGGLE_DIR", ROOT/"dataset"))
    for row in rows:
        path = root / row["relative_path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Image hash mismatch: {path}")
    print(f"Verified {len(train)} train, {len(val)} validation, ImageNet weights and SVM split")
    print(f"Project volume free: {shutil.disk_usage(ROOT).free / 2**30:.1f} GiB")


if __name__ == "__main__":
    verify()
