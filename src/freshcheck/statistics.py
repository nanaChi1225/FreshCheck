"""Pre-specified paired six-class accuracy comparisons."""
import numpy as np
from scipy.stats import binomtest


def paired(truth, baseline, proposed, groups, seed=441, draws=10000):
    """Image-weighted accuracy difference with whole-cluster resampling."""
    y, a, b, g = map(np.asarray, (truth, baseline, proposed, groups))
    if y.ndim != 1 or not len(y) or not (y.shape == a.shape == b.shape == g.shape):
        raise ValueError("Expected nonempty aligned vectors")
    delta = (b == y).astype(int) - (a == y).astype(int)
    _, index, sizes = np.unique(g, return_inverse=True, return_counts=True)
    total = np.bincount(index, weights=delta)
    n = len(sizes)
    gains, losses = int(sum(delta == 1)), int(sum(delta == -1))
    result = dict(n=len(y), groups=n, gains=gains, losses=losses,
                  delta_accuracy=float(delta.mean()), lower=None, upper=None,
                  method="insufficient groups", p=None)
    if n < 2:
        return result
    rng = np.random.default_rng(seed)
    boot = []
    extreme = 0
    for start in range(0, draws, 256):
        shape = (min(draws-start, 256), n)
        indices = rng.integers(n, size=shape)
        boot.extend(total[indices].sum(axis=1) / sizes[indices].sum(axis=1))
        if n < len(y):
            signs = 2*rng.integers(2, size=shape)-1
            extreme += int((abs((signs*total).sum(axis=1)) >= abs(total.sum())).sum())
    result["lower"], result["upper"] = map(float, np.quantile(boot, [.025, .975]))
    if n == len(y):
        p = binomtest(gains, gains+losses).pvalue if gains+losses else 1.
        result.update(method="exact McNemar", p=float(p))
    else:
        result.update(method="cluster swap Monte Carlo", p=(1+extreme)/(1+draws))
    return result


def comparisons(truth, predictions, groups):
    """M5 minus M2 and M5 minus M4, Holm adjusted within this family."""
    rows = [dict(comparison=f"M5 minus {name}",
                 **paired(truth, predictions[name], predictions["M5"], groups))
            for name in ("M2", "M4")]
    if all(r["p"] is not None for r in rows):
        low, high = sorted(rows, key=lambda r:r["p"])
        low["holm_p"] = min(1., 2*low["p"])
        high["holm_p"] = max(low["holm_p"], high["p"])
    return rows
