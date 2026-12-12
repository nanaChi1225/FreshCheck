"""Fetch Commons display JPEGs from curated public search results."""
import json
import sys
import requests
from pilot import collect, ROOT, OUT
from freshcheck.labels import LABELS

if __name__ == "__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    done = {json.loads(p.read_text()).get("source_page_url") for p in OUT.glob("*.json")}
    records = json.loads((ROOT/"configs/search_pilot.json").read_text())
    for label,record in zip(LABELS,records,strict=True):
        for name in record["names"][:2]:
            if "https://commons.wikimedia.org/wiki/File:"+name in done:
                continue
            try:
                collect(record["query"],name,label)
            except (ValueError, OSError, requests.RequestException) as exc:
                print(name,exc,flush=True)
            if "--one" in sys.argv:
                sys.exit()
