"""Shared finite-sample statistics; callers filter failed runs before aggregation."""
import math
from typing import Optional, Tuple
import numpy as np
import pandas as pd

def median_iqr(values: pd.Series) -> Tuple[float, float]:
    clean = np.asarray(values, dtype=float)
    clean = clean[np.isfinite(clean)]
    if len(clean) == 0:
        return float("nan"), float("nan")
    med = float(np.median(clean))
    q25, q75 = np.percentile(clean, [25, 75])
    return med, float(q75 - q25)


def mann_whitney_u_pvalue(x: np.ndarray, y: np.ndarray) -> Optional[float]:
    """Two-sided Mann-Whitney U p-value (scipy if available, else numpy tie-corrected normal approx)."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    x = x[np.isfinite(x)]
    y = y[np.isfinite(y)]
    if len(x) < 2 or len(y) < 2:
        return None
    if np.all(x == x[0]) and np.all(y == x[0]):
        return 1.0
    try:
        from scipy.stats import mannwhitneyu  # type: ignore

        _, p = mannwhitneyu(x, y, alternative="two-sided")
        return float(p)
    except ImportError:
        n1, n2 = len(x), len(y)
        n = n1 + n2
        combined = np.concatenate([x, y])
        order = np.argsort(combined, kind="mergesort")
        sorted_vals = combined[order]
        ranks = np.empty(n, dtype=float)
        tie_term = 0.0
        i = 0
        while i < n:
            j = i + 1
            while j < n and sorted_vals[j] == sorted_vals[i]:
                j += 1
            avg_rank = 0.5 * ((i + 1) + j)
            ranks[order[i:j]] = avg_rank
            t = j - i
            if t > 1:
                tie_term += t**3 - t
            i = j
        r1 = float(np.sum(ranks[:n1]))
        u1 = r1 - n1 * (n1 + 1) / 2.0
        mean_u = n1 * n2 / 2.0
        var_u = (n1 * n2 / 12.0) * ((n + 1.0) - tie_term / (n * (n - 1.0))) if n > 1 else 0.0
        if var_u <= 0:
            return 1.0
        z = (abs(u1 - mean_u) - 0.5) / math.sqrt(var_u)
        z = max(0.0, z)
        p = math.erfc(z / math.sqrt(2.0))
        return float(min(1.0, max(0.0, p)))


