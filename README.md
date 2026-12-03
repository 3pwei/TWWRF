# Climate Data Regridding & Spatial Processing (TWWRF)

A historical climate-data research utility with a modern Python implementation for mapping rectilinear ERA5 coordinates to regional WRF-style grids.

## Highlights

- Reusable nearest-neighbor coordinate indices instead of repeated time-step searches.
- Vectorized mapping over leading dimensions, including time.
- Explicit validation of coordinates, grid dimensions and regional lookup tables.
- Xarray NetCDF adapter and synthetic, credential-free examples.
- English API documentation, regression-oriented tests and a reproducible benchmark harness.

```mermaid
flowchart TD
 A[Source latitude and longitude] --> C[Build reusable indices]
 B[Target coordinate grid] --> C
 C --> D[Vectorized array mapping]
 E[Source variable] --> D
 D --> F[Mapped regional grid]
 G[Region lookup] --> H[Boolean regional masks]
```

## Quick start

Python 3.10 or later:

```bash
python -m pip install -e ".[test]"
python examples/demo.py
python -m pytest
python benchmarks/compare.py
```

```python
from twwrf_modern import regrid_file

mapped = regrid_file("era5.nc", "wrf_grid.nc", "variable_name")
```

Use authorized compatible NetCDF files; the source variable needs latitude and longitude dimensions, and the target needs two-dimensional nav_lat and nav_lon coordinates.

## Project structure

| Path | Purpose |
| --- | --- |
| [src/twwrf_modern/](src/twwrf_modern/) | Modern implementation |
| [tests/](tests/) | Synthetic correctness tests |
| [examples/](examples/) | Runnable demonstration |
| [benchmarks/](benchmarks/) | Repeated-search comparison |
| [TWWRF/Process.py](TWWRF/Process.py) | Unmodified original research code |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Algorithm and design decisions |
| [docs/BENCHMARKS.md](docs/BENCHMARKS.md) | Benchmark methodology |
| [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) | Data provenance and constraints |

## Historical and modern implementations

The original research code is preserved at its original path. The 2026 modernization is a separate API, not a drop-in replacement. It accepts exact grid edges, rejects extrapolation, uses an explicit tie rule and returns boolean regional masks. It does not implement spherical distance, longitude wrapping or distributed execution. The historical Excel lookup and source data require permission checks before reuse.

Automated validation is configured in GitHub Actions. No real-data reproduction or measured performance improvement is claimed until verified.

## Author

Wade Huang — scientific computing and data engineering. [Professional portfolio](https://milespapa.com/).
