"""Shared six-class and selective prediction evaluation."""
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix

from .labels import LABELS
from .manifest import PREDICTION_FIELDS, PROBS, validate_predictions


def prediction_rows(expected, probabilities):
    rows = []
    for (uid, truth), p in zip(expected.items(), probabilities, strict=True):
        values = [uid, truth, int(np.argmax(p)), float(max(p)), *map(float, p)]
        rows.append(dict(zip(PREDICTION_FIELDS, values, strict=True)))
    validate_predictions(rows, expected)
    return rows


def evaluate(rows, expected, thresholds=()):
    rows = list(rows)
    validate_predictions(rows, expected)
    p = np.array([[float(r[k]) for k in PROBS] for r in rows])
    y = np.array([expected[r["image_id"]] for r in rows])
    predicted = p.argmax(axis=1)
    correct = predicted == y
    spoiled = y % 2 == 1
    positive = p[:, 1::2].sum(axis=1) >= .5
    fruit = (p[:, ::2] + p[:, 1::2]).argmax(axis=1)
    tp = int((positive & spoiled).sum())
    ids = list(range(len(LABELS)))
    report = classification_report(y, predicted, labels=ids, target_names=list(LABELS),
                                   zero_division=0, output_dict=True)
    selective = []
    for t in sorted({0., *thresholds}):
        if not 0 <= t <= 1:
            raise ValueError("Invalid threshold")
        keep = p.max(axis=1) >= t
        selective.append(dict(threshold=t, coverage=float(keep.mean()),
                              accepted_accuracy=float(correct[keep].mean()) if keep.any() else None,
                              rejected=int((~keep).sum()),
                              false_fresh=int((keep & spoiled & ~positive).sum())))
    return dict(n=len(y), accuracy=float(correct.mean()), macro_f1=report["macro avg"]["f1-score"],
                fruit_accuracy=float((fruit == y//2).mean()),
                freshness_accuracy=float((positive == spoiled).mean()),
                spoiled_precision=tp/int(positive.sum()) if positive.any() else None,
                spoiled_recall=tp/int(spoiled.sum()) if spoiled.any() else None,
                by_class={k:report[k] for k in LABELS},
                confusion=confusion_matrix(y,predicted,labels=ids).tolist(), selective=selective)
