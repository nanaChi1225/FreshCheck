"""Build an offline review sheet with no automatic ground truth."""
import argparse
import csv
import base64
import io
import json
import sys
from pathlib import Path

from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import ROOT, directory
from freshcheck.labels import LABELS


def build(root, output, per_class=False):
    cards = []
    flags = {}
    pairs=root.parent/"metadata/candidate_pairs.csv"
    if pairs.exists():
        with pairs.open(encoding="utf-8") as f:
            for i,pair in enumerate(csv.DictReader(f),start=1):
                for key in ["candidate","other"]:
                    flags[pair[key]]=f"Review pair {i} ({pair['other_set']})"
    for path in sorted(root.glob("*.json")):
        row = json.loads(path.read_text(encoding="utf-8"))
        if row["suggested_label"] not in LABELS:
            raise ValueError(path)
        with Image.open(path.with_suffix(row.get("suffix", ".jpg"))) as im:
            preview = ImageOps.exif_transpose(im).convert("RGB")
            preview.thumbnail((800, 800))
            buf = io.BytesIO()
            preview.save(buf, "JPEG", quality=90)
        cards.append(dict(row, flag=flags.get(row["image_id"],""), preview="data:image/jpeg;base64," +
                          base64.b64encode(buf.getvalue()).decode()))
    seeds = json.loads((ROOT / "configs/google_queries.json").read_text())
    cards.sort(key=lambda c: (LABELS.index(c["suggested_label"]),not c["flag"],c["flag"]))
    template = (ROOT / "scripts/review.html").read_text(encoding="utf-8")
    def write_sheet(dest, records):
        payload = json.dumps([LABELS, records, seeds]).replace("<", r"\u003c")
        dest.write_text(template.replace("/*PAYLOAD*/", payload), encoding="utf-8")
    write_sheet(output, cards)
    if per_class:
        sheets=root.parent / "review"
        sheets.mkdir(exist_ok=True)
        for label in LABELS:
            write_sheet(sheets/(label+".html"),[c for c in cards if c["suggested_label"]==label])


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--per-class",action="store_true")
    build(directory("data_dir") / "candidates", ROOT / "review.html",parser.parse_args().per_class)
