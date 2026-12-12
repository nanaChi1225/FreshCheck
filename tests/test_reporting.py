import pytest
from freshcheck.reporting import choose, report


def test_coverage_policy():
    rows = [dict(threshold=t,coverage=c,accepted_accuracy=a)
            for t,c,a in [(0,1,.8),(.4,.95,.9),(.5,.95,.9),(.6,.9,.9),(.7,.89,1)]]
    assert choose(rows)["threshold"] == .4
    assert choose([rows[-2]])["threshold"] == .6


def test_no_test_tuning(tmp_path):
    with pytest.raises(ValueError,match="threshold policy"):
        report(tmp_path,[{"split":"test"}],{})
