"""Check candidate integrity and flag potential overlap without assigning labels."""
import csv
import json
from collections import Counter

import hashlib
import numpy as np
from PIL import Image
from scipy.fft import dctn
from audit_kaggle import directory


def scan():
    root = directory("data_dir")
    with (root/"metadata/kaggle_inventory.csv").open(encoding="utf-8") as f:
        hashes = {r["sha256"]:int(r["phash"],16) for r in csv.DictReader(f) if r["phash"]}
    benchmark=set(hashes)
    matches=[]
    counts = Counter()
    for p in sorted((root/"candidates").glob("*.json")):
        row = json.loads(p.read_text())
        path = p.with_suffix(row.get("suffix", ".jpg"))
        uid = hashlib.sha256(path.read_bytes()).hexdigest()
        if uid != row["sha256"] or uid != row["image_id"]:
            raise ValueError(path)
        with Image.open(path) as im:
            low = dctn(np.asarray(im.convert("L").resize((32,32),Image.Resampling.LANCZOS)),type=2)[:8,:8]
            value = int(np.packbits(low>np.median(low)).tobytes().hex(),16)
        counts[row["suggested_label"]] += 1
        for other,h in hashes.items():
            if uid==other or (value^h).bit_count()<=4:
                matches.append([uid,other,"kaggle" if other in benchmark else "candidate",(value^h).bit_count()])
        hashes[uid]=value
    with (root/"metadata/candidate_pairs.csv").open("w",newline="",encoding="utf-8") as out:
        writer=csv.writer(out)
        writer.writerow(["candidate","other","other_set","hamming"])
        writer.writerows(matches)
    print(counts, "pairs", len(matches))


if __name__=="__main__":
    scan()
