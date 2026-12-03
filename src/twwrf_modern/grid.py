"""Nearest-neighbor mapping on rectilinear geographic grids."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import ArrayLike, NDArray
import xarray as xr


def _nearest(axis: ArrayLike, targets: NDArray) -> NDArray[np.intp]:
    """Return source indices; ties select the larger coordinate."""
    values = np.asarray(axis, dtype=float)
    if values.ndim != 1 or not values.size or not np.isfinite(values).all():
        raise ValueError("Source axes must be nonempty, finite 1-D arrays.")
    order = np.argsort(values)
    sorted_values = values[order]
    if np.any(np.diff(sorted_values) <= 0):
        raise ValueError("Source coordinates must be unique.")
    if np.any((targets < sorted_values[0]) | (targets > sorted_values[-1])):
        raise ValueError("Target coordinates lie outside the source domain.")
    right = np.clip(np.searchsorted(sorted_values, targets), 0, len(values)-1)
    left = np.maximum(right-1, 0)
    choose_left = (targets-sorted_values[left]) < (sorted_values[right]-targets)
    return order[np.where(choose_left, left, right)]


@dataclass(frozen=True)
class GridMapping:
    """Precomputed row and column indices for a two-dimensional target grid."""

    latitude_indices: NDArray[np.intp]
    longitude_indices: NDArray[np.intp]
    source_shape: tuple[int, int]

    def apply(self, values: ArrayLike) -> NDArray:
        """Map trailing latitude/longitude axes, preserving leading axes."""
        data = np.asarray(values)
        if data.ndim < 2 or data.shape[-2:] != self.source_shape:
            raise ValueError("Data trailing axes do not match the source grid.")
        return data[..., self.latitude_indices, self.longitude_indices]


def build_mapping(latitude: ArrayLike, longitude: ArrayLike,
                  target_latitude: ArrayLike, target_longitude: ArrayLike) -> GridMapping:
    """Build reusable nearest-neighbor indices in coordinate-degree space.

    Both target coordinates must be finite 2-D arrays with identical shapes.
    Exact source coordinates and domain edges are supported. Extrapolation,
    periodic longitude wrapping and spherical distances are not supported.
    """
    lat = np.asarray(target_latitude, dtype=float)
    lon = np.asarray(target_longitude, dtype=float)
    if lat.ndim != 2 or lat.shape != lon.shape or not lat.size:
        raise ValueError("Target coordinates must have matching nonempty 2-D shapes.")
    if not np.isfinite(lat).all() or not np.isfinite(lon).all():
        raise ValueError("Target coordinates must be finite.")
    return GridMapping(_nearest(latitude, lat), _nearest(longitude, lon),
                       (np.size(latitude), np.size(longitude)))


def regrid_file(source: str | Path, target: str | Path, variable: str) -> xr.DataArray:
    """Read compatible NetCDF files and return mapped data in memory.

    Source variables must have latitude and longitude dimensions. Target
    nav_lat and nav_lon must share two dimensions. Leading coordinates,
    variable attributes and target geographic coordinates are retained.
    """
    with xr.open_dataset(source, decode_times=False) as src, xr.open_dataset(
        target, decode_times=False
    ) as dst:
        field = src[variable]
        if not {"latitude", "longitude"}.issubset(field.dims):
            raise ValueError("Variable must contain latitude and longitude dimensions.")
        lat, lon = dst["nav_lat"], dst["nav_lon"]
        if lat.dims != lon.dims or lat.ndim != 2:
            raise ValueError("Target coordinate dimensions must match.")
        leading = tuple(d for d in field.dims if d not in ("latitude", "longitude"))
        if set(leading) & set(lat.dims):
            raise ValueError("Source leading and target spatial dimensions overlap.")
        mapping = build_mapping(src.latitude.values, src.longitude.values,
                                lat.values, lon.values)
        data = mapping.apply(field.transpose(*leading, "latitude", "longitude").values)
        coords = {d: field.coords[d].load() for d in leading if d in field.coords}
        coords.update({d: dst.coords[d].load() for d in lat.dims if d in dst.coords})
        coords.update(nav_lat=lat.load(), nav_lon=lon.load())
        return xr.DataArray(data, dims=(*leading, *lat.dims), coords=coords,
                            name=variable, attrs=field.attrs.copy())
