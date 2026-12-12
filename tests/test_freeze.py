"""Only temporary fixtures. Never reads, marks or predicts on real candidates."""
import sys
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import prepare_test as prep
from freshcheck.evaluate import prediction_rows
from freshcheck.reporting import MODELS, digest, report, table, read_csv


def test_freeze_and_verify(tmp_path,monkeypatch):
    for k,filename in dict(DATA="",META="",DRAFT="draft.csv",TEST="test.csv",
                           LOCK="lock.json",POLICY="policy.json").items():
        monkeypatch.setattr(prep,k,tmp_path/filename)
    monkeypatch.setattr(prep,"load",lambda *args:[])
    prep.POLICY.write_text("{}")
    (tmp_path/"raw").mkdir()
    image=tmp_path/"raw"/"unit.png"
    Image.new("RGB",(16,16)).save(image)
    uid=digest(image)
    log=tmp_path/"unit.csv"
    table(log,[dict(image_id=uid,reviewer="unit",label="fresh_apple",status="confirmed",source_type="self")])
    (tmp_path/"kaggle_inventory.csv").write_text("sha256,phash\n")
    prep.draft([log])
    with pytest.raises(ValueError):
        prep.freeze()
    rows=read_csv(prep.DRAFT)
    rows[0].update(include="yes",provenance_verified="yes",rights_reviewed="yes")
    table(prep.DRAFT,rows)
    prep.freeze()
    assert prep.frozen()[0]["image_id"]==uid
    with pytest.raises(FileExistsError):
        prep.freeze()
    preds=prediction_rows({uid:0},[[.7,.3,0,0,0,0]])
    output=report(tmp_path,prep.frozen(),{m:preds for m in MODELS},
                  locked={m:dict(threshold=.8) for m in MODELS})
    assert output["M1"]["rejected"]==1
    assert len(read_csv(tmp_path/"coverage.csv"))==10
    prep.POLICY.write_text("changed")
    with pytest.raises(ValueError,match="changed"):
        prep.frozen()
