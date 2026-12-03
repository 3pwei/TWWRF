"""Compare repeated brute-force searches with reusable grid mapping."""
from time import perf_counter
import numpy as np
from twwrf_modern import build_mapping


def main():
    rng = np.random.default_rng(42)
    lat, lon = np.linspace(0, 10, 100), np.linspace(0, 10, 120)
    y, x = rng.uniform(0, 10, (30, 40)), rng.uniform(0, 10, (30, 40))
    data = rng.random((20, len(lat), len(lon)))
    start = perf_counter()
    reference = np.empty((20, *y.shape))
    for t in range(20):
        for i, j in np.ndindex(y.shape):
            reference[t,i,j] = data[t, np.argmin(abs(lat-y[i,j])), np.argmin(abs(lon-x[i,j]))]
    slow = perf_counter()-start
    start = perf_counter()
    actual = build_mapping(lat, lon, y, x).apply(data)
    fast = perf_counter()-start
    np.testing.assert_array_equal(actual, reference)
    print(f"Repeated search: {slow:.6f}s; reusable mapping: {fast:.6f}s; ratio: {slow/fast:.2f}x")


if __name__ == "__main__":
    main()
