import json
import platform
import sys
from pathlib import Path

import torch
import torchvision

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from freshcheck.config import DEFAULTS
from freshcheck.device import select_device, use_amp
from freshcheck.reproducibility import seed_all


if __name__ == "__main__":
    device = select_device(DEFAULTS["device"])
    seed_all(DEFAULTS["seed"])
    value = torch.arange(4, device=device).square().sum().item()
    if value != 14:
        raise RuntimeError("Device arithmetic failed")
    print(json.dumps(dict(platform=platform.system(), python=platform.python_version(),
                          torch=torch.__version__, torchvision=torchvision.__version__,
                          device=str(device), cuda=torch.version.cuda, amp=use_amp(device),
                          seed=DEFAULTS["seed"], sum_squares=value)))
