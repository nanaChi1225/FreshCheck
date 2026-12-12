from freshcheck.config import ROOT, directory
from freshcheck.labels import CLASS_ID, LABELS


def test_classes():
    expected = tuple(f"{state}_{fruit}" for fruit in ("apple", "banana", "orange")
                     for state in ("fresh", "spoiled"))
    assert LABELS == expected
    assert [CLASS_ID[label] for label in expected] == list(range(6))


def test_paths(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("FRESHCHECK_DATA_DIR", raising=False)
    assert directory("data_dir") == ROOT / "data"
    monkeypatch.setenv("FRESHCHECK_DATA_DIR", str(tmp_path))
    assert directory("data_dir") == tmp_path
