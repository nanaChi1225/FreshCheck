"""Combine human review logs. Never infer a study label from a query."""
from collections import Counter, defaultdict
from urllib.parse import urlsplit

from .labels import LABELS
from .manifest import FIELDS, validate_manifest


def merge(reviews, paths):
    votes = defaultdict(dict)
    for r in reviews:
        uid, reviewer = r["image_id"], r["reviewer"].strip()
        if r["status"] == "pending":
            continue
        if not reviewer or reviewer.lower()=="unknown" or "|" in reviewer:
            raise ValueError("Invalid reviewer ID")
        if uid not in paths:
            raise ValueError(f"Missing original: {uid}")
        if r["status"] not in ("confirmed","ambiguous","excluded"):
            raise ValueError(f"Invalid status: {uid}")
        if r["status"]=="confirmed" and r["label"] not in LABELS:
            raise ValueError(f"Missing label: {uid}")
        if reviewer.casefold() in votes[uid]:
            raise ValueError(f"Repeated reviewer for {uid}. Keep one export per reviewer.")
        votes[uid][reviewer.casefold()] = r
    for uid, entries in sorted(votes.items()):
        records = list(entries.values())
        if len({r["source_type"] for r in records})!=1:
            raise ValueError(f"Conflicting source type: {uid}")
        first = records[0]
        row = {key:first.get(key) or "unknown" for key in FIELDS}
        confirmed = [r for r in records if r["status"]=="confirmed"]
        counts = Counter(r["label"] for r in confirmed)
        winner = next((k for k,v in counts.items() if v>len(records)/2), "")
        reasons = {r["status"] for r in records} - {"confirmed"}
        agreement = ("single" if len(records)==1 else
                     "unanimous" if len(counts)==1 and not reasons else "disputed")
        for field in ("background","lighting","license"):
            known={r.get(field) for r in records}-{None,"","unknown"}
            row[field]=next(iter(known)) if len(known)==1 else "unknown"
        row.update(sha256=uid,relative_path=paths[uid],split="test",status="pending",
                   group_id=uid, label=winner,agreement=agreement,
                   exclusion_reason="|".join(sorted(reasons)),
                   annotator_ids="|".join(r["reviewer"] for r in confirmed),
                   annotator_labels="|".join(r["label"] for r in confirmed),
                   review_log="|".join(r["reviewer"]+"="+(r["label"] or r["status"]) for r in records),
                   include="", provenance_verified="", rights_reviewed="", pair_reviewed="")
        yield row


def select(rows):
    selected=[]
    instances={}
    pages={}
    for r in rows:
        if r["include"]!="yes":
            if r["include"]!="no" or not r["exclusion_reason"].strip():
                raise ValueError("Decide yes/no and record reasons for exclusions")
            continue
        uid=r["image_id"]
        if (r["provenance_verified"]!="yes" or r["rights_reviewed"]!="yes" or
                r["label"] not in LABELS or r["exclusion_reason"].strip()):
            raise ValueError(f"Unresolved inclusion: {uid}")
        if r["source_type"]=="web":
            for key in ("source_page_url","image_url"):
                u=urlsplit(r[key])
                if u.scheme not in ("http","https") or not u.hostname:
                    raise ValueError(f"Missing web provenance: {uid}")
            if pages.setdefault(r["source_page_url"],r["group_id"])!=r["group_id"]:
                raise ValueError("Group shared sources together")
        elif r["source_type"]!="self":
            raise ValueError("Only reviewed web or self-captured images allowed")
        instance=r["fruit_instance_id"]
        if instance not in ("","unknown") and instances.setdefault(instance,r["group_id"])!=r["group_id"]:
            raise ValueError("Group repeated fruit together")
        state,fruit=r["label"].split("_")
        selected.append(dict(r,status="confirmed",fruit_type=fruit,freshness=state))
    validate_manifest(selected)
    return selected
