"""Create a private artifact bundle without any photographs or credentials."""
import json
from zipfile import ZipFile, ZIP_DEFLATED

from prepare_test import DATA, META, POLICY
from freshcheck.config import directory
from freshcheck.reporting import digest


def pack():
    runs = directory("results_dir")
    target = DATA/"FreshCheck-evaluation.zip"
    policy=json.loads(POLICY.read_text())
    files={META/name for name in ("train.csv","val.csv","kaggle_inventory.csv")}
    for model,spec in policy["models"].items():
        folder=runs/spec["run"]
        weights=folder/spec["filename"]
        if digest(weights)!=spec["sha256"]:
            raise ValueError(model)
        files.add(weights)
        files.add(folder/"config.json")
        artifacts = ([model+".csv",model+".json"] if model in ("M1","M2")
                     else ["val.csv","metrics.json","history.jsonl"])
        files.update(folder/name for name in artifacts)
    with ZipFile(target,"x",compression=ZIP_DEFLATED,compresslevel=2) as bundle:
        for path in sorted(files):
            archive=("data/metadata/"+path.name if path.parent==META
                     else "results/"+path.relative_to(runs).as_posix())
            bundle.write(path,archive)
    with ZipFile(target) as bundle:
        if bundle.testzip() or len(bundle.namelist())!=len(files):
            raise ValueError("Invalid bundle")
    print(target,len(files),target.stat().st_size,digest(target))


if __name__=="__main__":
    pack()
