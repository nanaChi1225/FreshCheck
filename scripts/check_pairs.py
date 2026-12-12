"""Flag similar hashes from different source families in Kaggle training only."""
import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import directory


def pairs(rows, threshold=4):
    hashes = np.array([int(row["phash"],16) for row in rows], dtype=np.uint64)
    for i, value in enumerate(hashes):
        distances = np.bitwise_count(value ^ hashes[:i])
        for j in np.flatnonzero(distances <= threshold):
            if rows[i]["source"] != rows[j]["source"]:
                yield rows[j]["relative_path"], rows[i]["relative_path"], int(distances[j])


if __name__ == "__main__":
    base = directory("data_dir") / "metadata"
    with (base / "kaggle_inventory.csv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["subset"]=="train" and not r["error"]]
    flagged = list(pairs(rows))
    with (base / "kaggle_review.csv").open("x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["left","right","hamming"])
        writer.writerows(flagged)
    print(len(flagged), "candidate pairs")
