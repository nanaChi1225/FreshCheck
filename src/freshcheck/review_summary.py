"""Describe actual review effort without imputing missing votes."""
from collections import Counter


def describe(rows):
    multiple = [r for r in rows if "|" in r["annotator_ids"]]
    agree = sum(len(set(r["annotator_labels"].split("|")))==1 for r in multiple)
    included = [r for r in rows if r["include"]=="yes"]
    return dict(reviewed=len(rows),included=len(included),excluded=len(rows)-len(included),
                exclusion_reasons=Counter(r["exclusion_reason"] for r in rows if r["include"]=="no"),
                review_pattern=Counter(r["agreement"] for r in rows),
                at_least_two_confirmed_votes=len(multiple),unanimous_confirmed_votes=agree,
                confirmed_vote_agreement=agree/len(multiple) if multiple else None,
                groups=len({r["group_id"] for r in included}),
                distributions={k:Counter(r[k] for r in included)
                               for k in ("label","source_type","background","lighting","severity")})
