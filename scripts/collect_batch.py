"""Collect up to 50 pending candidates per label from local search queues."""
import argparse
import hashlib
import io
import ipaddress
import json
import socket
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import requests
from PIL import Image
from pilot import OUT, UA
from freshcheck.labels import LABELS

BASE = OUT.parent / "metadata"
LOG = BASE / "candidate_attempts.jsonl"


def fetch(row):
    url = row["image_url"]
    parts = urlsplit(url)
    host = parts.hostname
    if parts.scheme != "https" or parts.port not in (None,443) or parts.username or not host:
        raise ValueError("URL")
    if any(not ipaddress.ip_address(addr[4][0]).is_global for addr in socket.getaddrinfo(host,443)):
        raise ValueError("Non-public host")
    opts = dict(headers={"User-Agent":UA},timeout=(4,7),allow_redirects=False,stream=True)
    with requests.get(f"https://{host}/robots.txt",**opts) as r:
        if r.status_code==200:
            rules=RobotFileParser()
            rules.parse(r.raw.read(512000,decode_content=True).decode("utf-8-sig","replace").splitlines())
            if not rules.can_fetch(UA,url):
                raise ValueError("robots disallow")
            delay=rules.crawl_delay(UA) or 0
            if delay>10:
                raise ValueError("crawl delay")
        elif r.status_code in (404,410):
            delay=0
        else:
            raise ValueError(f"robots {r.status_code}")
    time.sleep(max(2,delay))
    with requests.get(url,**opts) as r:
        if r.status_code!=200 or not r.headers.get("Content-Type","").lower().startswith("image/"):
            raise ValueError(f"image {r.status_code}")
        data=bytearray()
        for block in r.iter_content(65536):
            data.extend(block)
            if len(data)>8000000:
                raise ValueError("byte cap")
    with Image.open(io.BytesIO(data)) as im:
        suffix={"JPEG":".jpg","PNG":".png","WEBP":".webp"}.get(im.format)
        if not suffix or min(im.size)<224 or im.width*im.height>24000000 or getattr(im,"is_animated",False):
            raise ValueError("dimensions or format")
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im.load()
    return data,suffix


def attempt(row):
    try:
        return fetch(row)
    except (OSError,ValueError,Image.DecompressionBombError,requests.RequestException) as e:
        return None, str(e)[:80] if type(e)==ValueError else type(e).__name__


def main(workers,limit):
    existing=[json.loads(f.read_text()) for f in OUT.glob("*.json")]
    counts=Counter(r["suggested_label"] for r in existing)
    seen={r["sha256"] for r in existing}
    pages={r["source_page_url"] for r in existing}
    hosts={urlsplit(r["image_url"]).hostname for r in existing}
    urls={r["image_url"] for r in existing}
    used=Counter(urlsplit(r["image_url"]).hostname for r in existing)
    if LOG.exists():
        attempts=[json.loads(line) for line in LOG.read_text().splitlines()]
        hosts.update(entry["host"] for entry in attempts)
        if args.revisit:
            failed={e["host"] for e in attempts if e["status"]!="saved"}
            hosts={h for h in hosts if h in failed or used[h]>=3}
    pending=[]
    for path in sorted(BASE.glob("search_*.jsonl")):
        for line in path.read_text().splitlines():
            r=json.loads(line)
            host=urlsplit(r["image_url"]).hostname
            if counts[r["suggested_label"]] >= 50:
                continue
            if r["image_url"] in urls or any(x in (r["source_page_url"]+r["image_url"]).lower()
                for x in ("plantix","peat-cloud","slideshare","academia.edu","semanticscholar","ml-dataset","tensorflow","classification","researchgate","mdpi.com","detection","cnn-model","figshare","sciencedirect","ieee.org","corpus","plantvillage")):
                continue
            if host in hosts or r["source_page_url"] in pages or r["suggested_label"] not in LABELS:
                continue
            hosts.add(host)
            pages.add(r["source_page_url"])
            pending.append(r)
    print("Available new hosts",len(pending),flush=True)
    with ThreadPoolExecutor(max_workers=workers) as pool, LOG.open("a") as log:
        while pending and limit>0:
            reserved=counts.copy()
            batch=[]
            while pending and len(batch)<min(workers,limit):
                r=pending.pop(0)
                label=r["suggested_label"]
                if reserved[label]<50 and reserved.total()<300:
                    batch.append(r)
                    reserved[label]+=1
            limit-=len(batch)
            for row,(data,status) in zip(batch,pool.map(attempt,batch)):
                if data:
                    uid=hashlib.sha256(data).hexdigest()
                    if uid not in seen:
                        with (OUT/(uid+status)).open("xb") as f:
                            f.write(data)
                        meta=dict(row,sha256=uid,image_id=uid,source_type="web",provider="builtin_image_search",
                                  suffix=status,license="unknown",status="pending",retrieved_at=datetime.now(timezone.utc).isoformat())
                        with (OUT/(uid+".json")).open("x") as f:
                            json.dump(meta,f,indent=2)
                        counts[row["suggested_label"]]+=1
                        seen.add(uid)
                        status="saved"
                    else:
                        status="duplicate"
                print(json.dumps(dict(host=urlsplit(row["image_url"]).hostname,status=status)),file=log,flush=True)
            print(counts.total(),dict(counts),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--revisit",action="store_true")
    parser.add_argument("--limit",type=int,default=6)
    parser.add_argument("--workers",type=int,choices=range(1,9),default=6)
    args=parser.parse_args()
    main(args.workers,args.limit)
