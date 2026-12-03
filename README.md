# Climate Data Regridding & Spatial Processing (TWWRF)

Python utilities for mapping ERA5 climate data onto WRF-style regional grids and applying Taiwan administrative-area masks.

## Overview

ERA5 commonly uses one-dimensional latitude and longitude coordinates, while regional model grids may use two-dimensional coordinate arrays. This historical module addresses the coordinate-mapping problem and provides utilities for selecting regional subsets.

## Technical highlights

- NetCDF input processing with Xarray.
- Nearest-neighbor selection among surrounding ERA5 grid points for each target location.
- Time-dependent array transformation into the target grid shape.
- Administrative-area masks for 19 Taiwan regions using an Excel grid lookup.
- NumPy array operations and Pandas-based metadata ingestion.

## Workflow

```mermaid
flowchart TD
 A[ERA5 source grid and variable] --> C[Nearest-neighbor grid mapping]
 B[WRF target coordinates] --> C
 C --> D[Time by Y by X array]
 E[Administrative-area lookup] --> F[Regional masks]
 D --> G[Regional data subsets]
 F --> G
```

## Repository structure and API

| Path | Purpose |
| --- | --- |
| [TWWRF/Process.py](TWWRF/Process.py) | Regridding and regional mask functions |
| [TWWRF/WRF_TW_County_grid_T97.xlsx](TWWRF/WRF_TW_County_grid_T97.xlsx) | Historical grid-to-region lookup |

The historical API can be imported from the repository root:

```python
from TWWRF.Process import era2wrf

# Replace paths and variable with compatible, authorized inputs.
mapped = era2wrf("era5.nc", "wrf_grid.nc", "variable_name")
```

The source dataset must contain latitude, longitude and a compatible time-dependent variable. The target must expose nav_lat, nav_lon, x and y. Regional mask functions additionally expect the Excel lookup in the current working directory.

## Dependencies and status

The original environment specified Python 3.6 or later, NumPy, Xarray and Pandas. NetCDF and Excel readers may be required. Modern dependency compatibility and the example above have not been runtime-verified.

This is a historical research utility. Coordinate ordering, domain boundaries and fixed mask dimensions need validation. The implementation repeats spatial searches for each time step; precomputed mapping and vectorization are potential improvements, not implemented benchmarks.

Check dataset provenance and permissions before redistribution or reuse.

## Author

Wade Huang — scientific computing and data engineering. [Professional portfolio](https://milespapa.com/).
