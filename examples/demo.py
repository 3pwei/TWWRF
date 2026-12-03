"""Run a small synthetic example without external climate data."""
import numpy as np
from twwrf_modern import build_mapping

mapping = build_mapping([0, 1, 2], [10, 11, 12], [[0.2, 1.8]], [[10.1, 11.9]])
print(mapping.apply(np.arange(18).reshape(2, 3, 3)))
