"""Download at most two candidate JPEGs per reviewed Commons query."""
import hashlib
import io
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import ROOT, directory

OUT = directory("data_dir") / "candidates"
UA = "FreshCheck/0.1 (CS441 student research pilot; Python requests)"
rules = {}


def fetch(url, kind, limit, retry=True):
    host = urlsplit(url).hostname
    if host not in ("commons.wikimedia.org", "upload.wikimedia.org", "live.staticflickr.com") or not url.startswith("https://"):
        raise ValueError("Unexpected host "+url[:100])
    if host not in rules:
        robot = RobotFileParser()
        r = requests.get(f"https://{host}/robots.txt", timeout=15, headers={"User-Agent": UA})
        if r.status_code == 429:
            raise SystemExit(f"429 on {host} robots. Stopped.")
        r.raise_for_status()
        robot.parse(r.content.decode("utf-8-sig").splitlines())
        rules[host] = robot
    if not rules[host].can_fetch(UA, url):
        raise ValueError("Blocked by robots")
    time.sleep(1.5)
    with requests.get(url, headers={"User-Agent": UA}, stream=True,
                      allow_redirects=False, timeout=20) as r:
        if r.status_code == 429:
            delay = r.headers.get("Retry-After", "")
            if retry and delay.isdigit() and int(delay) <= 30:
                r.close()
                time.sleep(int(delay) + 1)
                return fetch(url, kind, limit, retry=False)
            raise SystemExit(f"429 on {host}, Retry-After={r.headers.get('Retry-After')}. Stopped.")
        r.raise_for_status()
        if r.status_code != 200 or not r.headers.get("Content-Type","").startswith(kind):
            raise ValueError(f"Unexpected response {r.status_code}")
        data = bytearray()
        for chunk in r.iter_content(65536):
            data.extend(chunk)
            if len(data) > limit:
                raise ValueError("Size limit")
        return bytes(data)


def collect(query, name, label=None):
    page = "https://commons.wikimedia.org/wiki/File:" + name
    doc = BeautifulSoup(fetch(page, "text/html", 4000000), "html.parser")
    link = doc.select_one(".fullImageLink a")
    license_tag = doc.select_one(".licensetpl_short")
    if not link or not license_tag:
        raise ValueError("Missing source or license")
    preview = link.select_one("img")
    url = preview["src"] if label and preview and preview.get("src","").startswith(("https://upload.wikimedia.org/","//upload.wikimedia.org/")) else link["href"]
    if url.startswith("//"):
        url = "https:" + url
    author = doc.select_one("#fileinfotpl_aut + td")
    license_name = license_tag.get_text(strip=True)
    if not license_name:
        raise ValueError("Missing license")
    data = fetch(url, "image/jpeg", 12000000)
    with Image.open(io.BytesIO(data)) as im:
        if im.format != "JPEG" or im.width * im.height > 40000000:
            raise ValueError("Format or resolution")
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im.load()
    uid = hashlib.sha256(data).hexdigest()
    image = OUT / (uid + ".jpg")
    if image.exists():
        print("Duplicate", name)
        return
    row = dict(image_id=uid, sha256=uid, source_type="web", source_page_url=page,
               image_url=url, license=license_name, provider="commons", creator=author.get_text(" ",strip=True) if author else "unknown",
               title=name, original_url=link["href"], query=query if label else f"site:commons.wikimedia.org/wiki/File: {query} fruit jpg",
               retrieved_at=datetime.now(timezone.utc).isoformat(),
               suggested_label=label or query.replace("rotten", "spoiled").replace(" ", "_"))
    with image.open("xb") as f:
        f.write(data)
    with image.with_suffix(".json").open("x") as f:
        json.dump(row, f, indent=2)
    print(name, license_name, uid[:12], flush=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    done = {json.loads(p.read_text()).get("source_page_url") for p in OUT.glob("*.json")}
    for query, names in json.loads((ROOT / "configs/pilot.json").read_text()).items():
        for name in names[:2]:
            if "https://commons.wikimedia.org/wiki/File:" + name in done:
                continue
            try:
                collect(query, name)
            except (requests.RequestException, ValueError, OSError) as exc:
                print(name, exc, flush=True)
            if "--one" in sys.argv:
                sys.exit()
