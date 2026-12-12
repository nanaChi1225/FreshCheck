import pytest
from freshcheck.curation import merge, select


def fixture(reviewer="a", label="fresh_apple"):
    return dict(image_id="e"*64,reviewer=reviewer,label=label,status="confirmed",
                suggested_label="spoiled_apple",source_type="self")


def test_curation():
    paths={"e"*64:"raw/example.jpg"}
    row=list(merge([fixture()],paths))[0]
    assert row["label"]=="fresh_apple" and row["agreement"]=="single"
    with pytest.raises(ValueError):
        select([row])
    row.update(include="yes",provenance_verified="yes",rights_reviewed="yes")
    assert select([row])[0]["freshness"]=="fresh"
    with pytest.raises(ValueError):
        list(merge([fixture(),fixture()],paths))
    assert not list(merge([dict(fixture(),status="pending")],paths))
    tie=list(merge([fixture(),fixture("b","spoiled_apple")],paths))[0]
    assert tie["agreement"]=="disputed" and tie["label"]==""


def test_agreement_denominator():
    from freshcheck.review_summary import describe
    paths={"e"*64:"raw/example.jpg"}
    rows=list(merge([fixture("a"),fixture("b","spoiled_apple")],paths))
    rows[0].update(include="no",exclusion_reason="disputed")
    result=describe(rows)
    assert result["at_least_two_confirmed_votes"]==1
    assert result["confirmed_vote_agreement"]==0
    assert result["included"]==0 and result["excluded"]==1
