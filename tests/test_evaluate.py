import pytest
from freshcheck.evaluate import prediction_rows, evaluate


def test_marginals_and_coverage():
    truth = dict(a=1,b=3)
    rows = prediction_rows(truth, [[.4,.3,0,.3,0,0],[0,0,.9,.1,0,0]])
    result = evaluate(rows, truth, [.5,1])
    assert result["accuracy"] == 0
    assert result["fruit_accuracy"] == 1
    assert result["spoiled_recall"] == .5
    assert result["spoiled_precision"] == 1
    assert result["selective"][1]["false_fresh"] == 1
    assert result["selective"][1]["coverage"] == .5
    assert result["selective"][2]["accepted_accuracy"] is None
    with pytest.raises(ValueError):
        prediction_rows(truth, [[1,0,0,0,0,0]])
