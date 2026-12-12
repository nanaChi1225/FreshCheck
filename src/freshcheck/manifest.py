"""Validate reviewed records together across splits before model use."""
from math import fsum, isfinite
from pathlib import PureWindowsPath

from .labels import CLASS_ID, LABELS

FIELDS = tuple("""image_id relative_path split fruit_type freshness label source_type
source_page_url image_url license query retrieved_at background lighting severity
fruit_instance_id annotator_ids annotator_labels agreement exclusion_reason
sha256 group_id""".split())
SPLITS = {"train", "val", "development", "test"}
PROBS = tuple(f"p{i}" for i in range(len(LABELS)))
PREDICTION_FIELDS = ("image_id", "y_true", "y_pred", "confidence", *PROBS)


def validate_manifest(rows):
    seen = set()
    groups = {}
    indexed = {}
    for row in rows:
        missing = set(FIELDS) - row.keys()
        if missing:
            raise ValueError(f"Missing columns: {sorted(missing)}")
        split, uid = row["split"], row["image_id"]
        if split not in SPLITS or row["exclusion_reason"].strip():
            raise ValueError(f"Invalid split or excluded record: {uid}")
        label = row["label"]
        if label not in CLASS_ID or label != row["freshness"] + "_" + row["fruit_type"]:
            raise ValueError(f"Unresolved or inconsistent label: {uid}")
        if split in {"development", "test"}:
            reviewers = row["annotator_ids"].strip().lower()
            votes = row["annotator_labels"].split("|")
            if (row.get("status") != "confirmed" or reviewers in {"", "unknown"}
                    or label not in votes or any(v not in CLASS_ID for v in votes)):
                raise ValueError(f"Missing human review: {uid}")
        path = PureWindowsPath(row["relative_path"])
        if path.anchor or ".." in path.parts or not path.parts:
            raise ValueError(f"Invalid relative path: {uid}")
        for key in ("image_id", "relative_path", "sha256", "group_id", "fruit_instance_id"):
            value = row[key].strip()
            if value.lower() in {"", "unknown"}:
                if key == "fruit_instance_id":
                    continue
                raise ValueError(f"Missing {key}")
            if key == "sha256":
                value = value.lower()
                if len(value) != 64 or set(value) - set("0123456789abcdef"):
                    raise ValueError("Invalid SHA256")
            if key == "relative_path":
                value = path.as_posix().casefold()
            token = (key, value)
            if key in {"group_id", "fruit_instance_id"}:
                if groups.setdefault(token, split) != split:
                    raise ValueError(f"Cross-split group: {token}")
            elif token in seen:
                raise ValueError(f"Duplicate: {token}")
            seen.add(token)
        indexed[uid] = CLASS_ID[label]
    if not indexed:
        raise ValueError("Empty manifest")
    return indexed


def validate_predictions(rows, expected):
    seen = set()
    for row in rows:
        if tuple(row) != PREDICTION_FIELDS:
            raise ValueError("Unexpected prediction columns or probability order")
        uid = row["image_id"]
        if uid in seen or uid not in expected or str(row["y_true"]) != str(expected[uid]):
            raise ValueError(f"Prediction mismatch: {uid}")
        p = [float(row[key]) for key in PROBS]
        if not all(0 <= x <= 1 for x in p) or abs(fsum(p) - 1) > 1e-6:
            raise ValueError(f"Invalid probabilities: {uid}")
        confidence = float(row["confidence"])
        if not isfinite(confidence) or abs(confidence - max(p)) > 1e-6:
            raise ValueError(f"Invalid confidence: {uid}")
        if str(row["y_pred"]) != str(p.index(max(p))):
            raise ValueError(f"Invalid argmax: {uid}")
        seen.add(uid)
    if not seen or seen != set(expected):
        raise ValueError("Incomplete prediction set")
