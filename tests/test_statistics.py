import pytest

from freshcheck.statistics import paired, comparisons


def test_direction_and_holm():
    y = [0]*6
    results = comparisons(y, {"M2":[1]*6, "M4":y, "M5":y}, list(range(6)))
    assert results[0]["p"] == pytest.approx(2/64)
    assert results[0]["holm_p"] == pytest.approx(4/64)
    assert results[0]["delta_accuracy"] == results[0]["lower"] == 1
    assert results[1]["holm_p"] == 1


def test_clusters():
    args = ([1,1,1], [0,0,1], [1,1,0], ["a","a","b"])
    result = paired(*args)
    assert result == paired(*args)
    assert result["groups"] == 2 and result["p"] == 1
    assert result["delta_accuracy"] == pytest.approx(1/3)
    assert paired([1],[0],[1],["a"])["p"] is None
    with pytest.raises(ValueError):
        paired([1],[0],[],["a"])
