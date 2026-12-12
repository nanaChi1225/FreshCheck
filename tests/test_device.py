import random

import numpy as np
import pytest
import torch

from freshcheck.device import select_device, use_amp
from freshcheck.reproducibility import seed_all


@pytest.mark.parametrize("cuda,mps,name", [(True, True, "cuda"), (False, True, "mps"),
                                           (False, False, "cpu")])
def test_priority(monkeypatch, cuda, mps, name):
    monkeypatch.setattr(torch.cuda, "is_available", lambda: cuda)
    monkeypatch.setattr(torch.backends.mps, "is_available", lambda: mps)
    assert select_device().type == name
    assert use_amp(select_device()) == cuda
    assert select_device("cpu").type == "cpu"
    if not cuda:
        with pytest.raises(ValueError):
            select_device("cuda")


def test_seed():
    def draw():
        seed_all(441)
        return random.random(), np.random.rand(), torch.rand(1).item()
    assert draw() == draw()
