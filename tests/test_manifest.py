"""In-memory schema fixtures only. No image or experiment data."""
import pytest

from freshcheck.manifest import FIELDS, PREDICTION_FIELDS, validate_manifest, validate_predictions


def record(uid, split):
    return dict(dict.fromkeys(FIELDS, "unknown"), image_id=uid, split=split,
                relative_path=f"{uid}.jpg", fruit_type="apple", freshness="fresh",
                label="fresh_apple", exclusion_reason="", group_id=uid, sha256=uid * 64)


@pytest.mark.parametrize("change", [
    {"image_id": "a"}, {"sha256": "a"*64}, {"group_id": "a"},
    {"fruit_instance_id": "shared"}, {"label": "ambiguous"}, {"split": "other"},
    {"relative_path": "../bad"}, {"relative_path": "C:\\bad"},
    {"exclusion_reason": "uncertain"}, {"freshness": "spoiled"}])
def test_manifest(change):
    a = dict(record("a", "train"), fruit_instance_id="shared")
    b = record("b", "val")
    assert validate_manifest([a, b]) == {"a": 0, "b": 0}
    with pytest.raises(ValueError):
        validate_manifest([a, b | change])


def test_predictions():
    row = dict(zip(PREDICTION_FIELDS, ["a", 0, 0, .7, .7, .3, 0, 0, 0, 0], strict=True))
    expected = {"a": 0}
    validate_predictions([row], expected)
    for rows in ([], [row, row], [dict(reversed(list(row.items())))],
                 *([row | change] for change in ({"confidence": "nan"}, {"p1": .4},
                   {"y_true": 2}, {"y_pred": 1}, {"image_id": "b"}, {"p2": "nan"}))):
        with pytest.raises(ValueError):
            validate_predictions(rows, expected)


@pytest.mark.parametrize("split", ["test", "development"])
def test_review_gate(split):
    row = record("a", split)
    confirmed = dict(row, status="confirmed", annotator_ids="reviewer",
                     annotator_labels=row["label"])
    assert validate_manifest([confirmed]) == {"a": 0}
    for invalid in (row, dict(confirmed, status="pending"), dict(confirmed, status="ambiguous"),
                    dict(confirmed, annotator_ids="unknown"), dict(confirmed, annotator_labels="")):
        with pytest.raises(ValueError):
            validate_manifest([invalid])
