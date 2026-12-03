"""Build regional masks from explicit one-based grid lookup tables."""
import numpy as np
import pandas as pd
from numpy.typing import NDArray


def regional_masks(table: pd.DataFrame, shape: tuple[int, int]) -> dict[int, NDArray]:
    """Return boolean masks keyed by region ID (NO).

    The table must contain integer x, y and NO columns. Coordinates are
    one-based, matching the historical Excel lookup. Conflicting cell
    assignments are rejected; repeated identical rows are harmless.
    """
    if len(shape) != 2 or any(n <= 0 for n in shape):
        raise ValueError("Grid shape must contain two positive dimensions.")
    columns = ["x", "y", "NO"]
    if not set(columns).issubset(table.columns):
        raise ValueError("Lookup must contain x, y and NO columns.")
    values = table[columns].to_numpy(dtype=float)
    if not np.isfinite(values).all() or not np.equal(values, np.floor(values)).all():
        raise ValueError("Lookup values must be finite integers.")
    x, y, ids = values.astype(int).T
    if np.any((x < 1) | (x > shape[1]) | (y < 1) | (y > shape[0]) | (ids < 1)):
        raise ValueError("Lookup coordinates or region IDs are out of range.")
    unique = table[columns].drop_duplicates()
    if unique.duplicated(["x", "y"]).any():
        raise ValueError("Conflicting region assignments.")
    result = {}
    for region in np.unique(ids):
        mask = np.zeros(shape, dtype=bool)
        selected = ids == region
        mask[y[selected]-1, x[selected]-1] = True
        result[int(region)] = mask
    return result
