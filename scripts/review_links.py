"""Export bare source links and blank review fields. Never export image bytes."""
import json
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from freshcheck.config import ROOT, directory
from freshcheck.reporting import table


def safe_url(url):
    u=urlsplit(url)
    if u.scheme not in ("http","https") or not u.hostname or u.username:
        raise ValueError("Unexpected source")
    if any(k.lower() in {"auth","token","sig","signature","exp","itok","e","st","key","fingerprint"}
           for k,_ in parse_qsl(u.query)):
        return ""
    return url


if __name__=="__main__":
    dest=ROOT/"docs/review"
    dest.mkdir(exist_ok=True)
    groups={}
    for path in sorted((directory("data_dir")/"candidates").glob("*.json")):
        row=json.loads(path.read_text())
        fruit=row["suggested_label"].split("_")[1]
        source=safe_url(row["source_page_url"])
        if "srsltid=" in source:
            source=source.split("srsltid=")[0].rstrip("?&")
        groups.setdefault(fruit,[]).append(dict(image_id=row["image_id"],source_page_url=source,
              image_url=safe_url(row["image_url"]),source_type="web",reviewer="",status="pending",
              label="",license="unknown",background="unknown",lighting="unknown",severity="unknown"))
    for fruit,rows in groups.items():
        table(dest/(fruit+".csv"),rows)
        print(fruit,len(rows),"without direct link",sum(not r["image_url"] for r in rows))
