"""Small anonymous Openverse pilot. Preserve source attribution for review."""
import hashlib
import io
import json
import sys
import time
from datetime import datetime, timezone
from urllib.parse import urlsplit

import requests
from PIL import Image

from pilot import OUT, UA, fetch
from freshcheck.labels import LABELS


def search(query):
    time.sleep(2)
    r = requests.get("https://api.openverse.org/v1/images/",
                     params=dict(q=query,source="flickr",license="by,cc0",page_size=15),
                     headers={"User-Agent":UA}, timeout=20)
    if r.status_code == 429:
        raise SystemExit("Openverse rate limit reached")
    r.raise_for_status()
    for item in r.json()["results"]:
        terms = " ".join([item.get("title") or ""]+[x["name"] for x in item.get("tags") or []]).lower()
        if any(t in terms for t in ("dataset","machine learning","computer","kaggle","iphone","juice","recipe","cake","bread","smoothie","clipart","illustration")):
            continue
        if item["license"] not in ("by","cc0") or not item.get("license_url") or not item.get("creator"):
            continue
        if not (item.get("foreign_landing_url") or "").startswith("https://www.flickr.com/photos/"):
            continue
        if urlsplit(item["url"]).hostname=="live.staticflickr.com":
            yield item


def save(item, query, label):
    data = fetch(item["url"],"image/jpeg",8000000,retry=False)
    with Image.open(io.BytesIO(data)) as im:
        if im.format!="JPEG" or min(im.size)<224 or im.width*im.height>24000000:
            raise ValueError("Unsupported size or type")
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im.load()
    uid = hashlib.sha256(data).hexdigest()
    path = OUT/(uid+".jpg")
    if path.exists():
        return False
    row = dict(image_id=uid,sha256=uid,source_type="web",provider="openverse",
               source_page_url=item["foreign_landing_url"],image_url=item["url"],
               license=item["license_url"],creator=item["creator"],title=item.get("title"),
               openverse_id=item["id"],query=query,suggested_label=label,
               retrieved_at=datetime.now(timezone.utc).isoformat())
    with path.open("xb") as f:
        f.write(data)
    with path.with_suffix(".json").open("x") as f:
        json.dump(row,f,indent=2)
    print(label,uid[:10],row["title"],flush=True)
    return True


if __name__=="__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    records = [json.loads(p.read_text()) for p in OUT.glob("*.json")]
    for label in LABELS:
        remaining = 2-sum(r.get("provider")=="openverse" and r["suggested_label"]==label for r in records)
        if remaining<=0:
            continue
        query = label.replace("spoiled","rotten").replace("_"," ")
        for i,item in enumerate(search(query)):
            if i>=4 or remaining<=0:
                break
            try:
                if save(item,query,label):
                    remaining-=1
            except (requests.RequestException,OSError,ValueError) as exc:
                print(label,exc,flush=True)
            if "--one" in sys.argv:
                sys.exit()
