import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


def read_config(name):
    return yaml.safe_load((ROOT / "configs" / name).read_text(encoding="utf-8"))


DEFAULTS = read_config("default.yaml")


def directory(key):
    value = os.getenv("FRESHCHECK_" + key.upper(), DEFAULTS[key])
    return (ROOT / Path(value).expanduser()).resolve()
