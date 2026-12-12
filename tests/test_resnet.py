import pytest
import torch

from freshcheck.config import read_config
from freshcheck.resnet import build, training_mode, optimizer
from freshcheck.splits import load


def test_block_test_data():
    with pytest.raises(ValueError):
        load("test", 0)


@pytest.mark.parametrize("variant", ["M3", "M4", "M5"])
def test_training_mode(variant):
    model = build(variant, None)
    training_mode(model, variant)
    assert model.fc.training and model.fc.weight.requires_grad
    assert model.fc.out_features == 6
    assert model.conv1.weight.requires_grad == (variant != "M3")
    assert all(m.training == (variant != "M3") for m in model.modules()
               if isinstance(m, torch.nn.BatchNorm2d))
    opt = optimizer(model, read_config("resnet.yaml"))
    assert len(opt.param_groups) == (1 if variant=="M3" else 2)
