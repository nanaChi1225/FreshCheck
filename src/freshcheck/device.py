import torch


def select_device(request="auto"):
    available = {"cuda": torch.cuda.is_available(),
                 "mps": torch.backends.mps.is_available(), "cpu": True}
    if request == "auto":
        request = next(key for key, ok in available.items() if ok)
    if not available.get(request):
        raise ValueError(f"Unavailable device: {request}")
    return torch.device(request)


def use_amp(device):
    return device.type == "cuda"
