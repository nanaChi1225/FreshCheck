"""Shared Kaggle training and validation split reader."""
import csv
from collections import Counter

from .config import directory
from .manifest import validate_manifest


def load(split, limit):
    if split not in ("train", "val"):
        raise ValueError("Training and validation only")
    path = directory("data_dir") / "metadata" / (split+".csv")
    with path.open(encoding="utf-8",newline="") as f:
        rows = list(csv.DictReader(f))
    if any(r["split"] != split or r["source_type"] != "kaggle" or
           not r["relative_path"].startswith("train/") for r in rows):
        raise ValueError("Only Kaggle training-tree rows allowed")
    validate_manifest(rows)
    if not limit:
        return rows
    counts, seen, selected = Counter(), set(), []
    for r in rows:
        if r["group_id"] not in seen and counts[r["label"]] < limit:
            selected.append(r)
            seen.add(r["group_id"])
            counts[r["label"]] += 1
    return selected
