"""Normalized HSV histogram and rotation-invariant uniform LBP (8 neighbors)."""
import numpy as np
from PIL import Image


def uniform_lbp(gray):
    center = gray[1:-1,1:-1]
    neighbors = [gray[:-2,:-2],gray[:-2,1:-1],gray[:-2,2:],gray[1:-1,2:],
                 gray[2:,2:],gray[2:,1:-1],gray[2:,:-2],gray[1:-1,:-2]]
    bits = np.stack(neighbors) >= center
    changes = (bits != np.roll(bits,1,axis=0)).sum(axis=0)
    codes = np.where(changes <= 2, bits.sum(axis=0), 9)
    return np.bincount(codes.ravel(),minlength=10) / codes.size


def features(path):
    with Image.open(path) as image:
        rgb = image.convert("RGB").resize((224,224), Image.Resampling.BILINEAR)
    hsv = np.asarray(rgb.convert("HSV"),dtype=np.int32)
    codes = (hsv[:,:,0]//16)*64 + (hsv[:,:,1]//32)*8 + hsv[:,:,2]//32
    color = np.bincount(codes.ravel(),minlength=1024) / codes.size
    return color, uniform_lbp(np.asarray(rgb.convert("L")))
