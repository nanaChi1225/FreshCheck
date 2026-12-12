"""ResNet-18 variants for the shared six-class task."""
import hashlib

import torch
from PIL import Image
from torch import nn
from torch.utils.data import Dataset
from torchvision import transforms as T
from torchvision.models import resnet18

from .labels import CLASS_ID


class Photos(Dataset):
    def __init__(self, rows, root, variant, config, training):
        self.rows, self.root = rows, root
        ops = [T.Resize((224, 224))]
        if training:
            ops.append(T.RandomHorizontalFlip(config["flip_probability"]))
            if variant == "M5":
                ops.extend([
                    T.ColorJitter(brightness=config["brightness"], contrast=config["contrast"]),
                    T.RandomApply([T.GaussianBlur(3, sigma=(0.1, 0.8))], p=config["blur_probability"]),
                ])
        self.transform = T.Compose(ops + [
            T.ToTensor(), T.Normalize([.485, .456, .406], [.229, .224, .225])
        ])

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        row = self.rows[i]
        with Image.open(self.root / row["relative_path"]) as im:
            x = self.transform(im.convert("RGB"))
        return x, CLASS_ID[row["label"]]


def build(variant, weights):
    model = resnet18(weights=None)
    if weights is not None:
        digest = hashlib.sha256(weights.read_bytes()).hexdigest()
        if not digest.startswith("f37072fd"):
            raise ValueError("Unexpected ImageNet checkpoint hash")
        model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    if variant == "M3":
        model.requires_grad_(False)
    model.fc = nn.Linear(model.fc.in_features, len(CLASS_ID))
    return model


def training_mode(model, variant):
    model.train(variant != "M3")
    model.fc.train()


def optimizer(model, config):
    groups = [{"params": model.fc.parameters(), "lr": config["head_lr"]}]
    backbone = [p for n,p in model.named_parameters() if p.requires_grad and not n.startswith("fc.")]
    if backbone:
        groups.append({"params": backbone, "lr": config["backbone_lr"]})
    return torch.optim.AdamW(groups, weight_decay=config["weight_decay"])
