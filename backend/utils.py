import numpy as np


def to_json_safe(arr):
    if not isinstance(arr, (list, np.ndarray)):
        return [arr] if arr is not None else [None]
    return [float(v) if np.isfinite(v) else None for v in arr]


def to_float(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        s = v.strip()
        if not s:
            return None
        return float(s)
    return float(v)
