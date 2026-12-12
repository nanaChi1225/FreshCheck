"""Private review queue from built-in image search. Rights require review."""
import hashlib
import io
import json
import sys
import time
from datetime import datetime, timezone
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import requests
from PIL import Image
from pilot import OUT, ROOT, UA

HOSTS = ["d55v7rs15ikf5.cloudfront.net","www.ringodaigaku.com","caretobedifferent.co.uk","beta.iriisphytoprotection.qc.ca","bestellen.vankekemfruit.nl","mgl.gogo.mn","forum.kvinneguiden.no","cff2.earth.com","www.supermart.ng","freshtodommot.com","oekoreich-test.s3.eu-central-1.amazonaws.com","everythingisnotblackandwhite.com"]


HOSTS += ["multimedia.okwave.jp","image-cdn.tabechoku.com","www.radioformula.com.mx","vcdn.polarismedia.no","prod.senasica.gob.mx","infoagronomo.net","img.interempresas.net","www.funghiitaliani.it"]

HOSTS += ["poliklinika-galekovic.hr","arturtopolski.pl"]
def download(row):
    url = row["image_url"]
    host = urlsplit(url).hostname
    if host not in HOSTS or not url.startswith("https://"):
        raise ValueError("Unapproved host")
    options = dict(headers={"User-Agent":UA},timeout=10,allow_redirects=False)
    robot = requests.get("https://"+host+"/robots.txt",**options)
    if robot.status_code==200:
        rules = RobotFileParser()
        rules.parse(robot.text.splitlines())
        if not rules.can_fetch(UA,url):
            raise ValueError("Disallowed")
    elif robot.status_code not in (404,410):
        raise ValueError(f"Robots status {robot.status_code}")
    time.sleep(1.5)
    with requests.get(url,stream=True,**options) as response:
        if response.status_code!=200 or not response.headers.get("Content-Type","").startswith("image/"):
            raise ValueError(f"Image status {response.status_code}")
        data=bytearray()
        for block in response.iter_content(65536):
            data.extend(block)
            if len(data)>8000000:
                raise ValueError("Size limit")
    with Image.open(io.BytesIO(data)) as im:
        if im.format!="JPEG" or min(im.size)<224 or im.width*im.height>24000000:
            raise ValueError(f"Rejected {im.format} {im.size}")
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im.load()
    uid=hashlib.sha256(data).hexdigest()
    path=OUT/(uid+".jpg")
    if path.exists():
        return
    meta=dict(row,sha256=uid,image_id=uid,source_type="web",provider="builtin_image_search",
              retrieved_at=datetime.now(timezone.utc).isoformat(),license="unknown",status="pending")
    with path.open("xb") as f:
        f.write(data)
    with path.with_suffix(".json").open("x") as f:
        json.dump(meta,f,indent=2)
    print(row["suggested_label"],host,uid[:10],flush=True)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    rows=json.loads((ROOT/"configs/image_search.json").read_text())
    if "--fallback" in sys.argv:
        rows=json.loads((ROOT/"configs/image_fallback.json").read_text())
    for row in rows[:1] if "--one" in sys.argv else rows:
        existing=[json.loads(p.read_text()) for p in OUT.glob("*.json")]
        if len(existing)>=12 or sum(r["suggested_label"]==row["suggested_label"] for r in existing)>=2:
            continue
        if any(r["image_url"]==row["image_url"] for r in existing):
            continue
        try:
            download(row)
        except (ValueError,OSError,requests.RequestException) as exc:
            print(row["suggested_label"],str(exc)[:120],flush=True)
