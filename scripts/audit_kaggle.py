"""Inspect local Kaggle copies without touching independent test data."""
import argparse
import csv
import hashlib
import io
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.fft import dctn

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import ROOT, directory
from freshcheck.labels import CLASS_ID

FOLDERS = dict(zip(("freshapples","rottenapples","freshbanana","rottenbanana",
                    "freshoranges","rottenoranges"), sorted(CLASS_ID, key=CLASS_ID.get), strict=True))


def inspect(path, root):
    data = path.read_bytes()
    prefix, sep, tail = path.name.partition("Screen Shot ")
    source = path.parent.name + "/" + (sep + tail if sep else path.name)
    row = dict(relative_path=path.relative_to(root).as_posix(), subset=path.parent.parent.name,
               label=FOLDERS[path.parent.name], source=source, transform=prefix if sep else "unknown",
               sha256=hashlib.sha256(data).hexdigest(), phash="", error="")
    try:
        with Image.open(io.BytesIO(data)) as im:
            im.load()
            pixels = im.convert("L").resize((32,32), Image.Resampling.LANCZOS)
            low = dctn(np.asarray(pixels), type=2)[:8,:8]
            row["phash"] = np.packbits(low > np.median(low)).tobytes().hex()
    except (OSError, ValueError) as exc:
        row["error"] = str(exc)
    return row


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT / "dataset")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    root = args.root
    rows = []
    for split in ("train","test"):
        for folder in FOLDERS:
            files = sorted((root / split / folder).glob("*.png"))
            if not files:
                raise ValueError(folder)
            for path in (files[:2] if args.smoke else files):
                rows.append(inspect(path, root))
        subset = [r for r in rows if r["subset"] == split]
        print(split, Counter(r["label"] for r in subset), len(set(r["source"] for r in subset)), flush=True)
    print("errors", sum(bool(r["error"]) for r in rows), "unique hashes",len({r["sha256"] for r in rows}))
    nested = root / "dataset"
    if nested.exists():
        expected = {r["relative_path"]:r["sha256"] for r in rows}
        matches = sum((nested / name).is_file() and hashlib.sha256((nested / name).read_bytes()).hexdigest()==value
                      for name,value in expected.items())
        print("Matching nested files", matches, "of", len(rows), "nested PNG count", len(list(nested.rglob("*.png"))))
    if not args.smoke:
        out = directory("data_dir") / "metadata"
        out.mkdir(parents=True, exist_ok=True)
        with (out / "kaggle_inventory.csv").open("x",newline="",encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
