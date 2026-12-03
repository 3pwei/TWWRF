import numpy as np
import pandas as pd
import pytest
import xarray as xr

from twwrf_modern import build_mapping, regional_masks, regrid_file


def test_mapping_matches_brute_force():
    lat = np.array([4., 2., 0.])
    lon = np.array([10., 12., 14.])
    y = np.array([[.2, 3.8], [2.2, 1.7]])
    x = np.array([[10.1, 13.8], [12.1, 10.2]])
    data = np.arange(18).reshape(2, 3, 3)
    expected = np.empty((2, 2, 2), dtype=int)
    for i, j in np.ndindex(y.shape):
        expected[:, i, j] = data[:, np.argmin(abs(lat-y[i,j])),
                                  np.argmin(abs(lon-x[i,j]))]
    np.testing.assert_array_equal(build_mapping(lat, lon, y, x).apply(data), expected)


def test_edges_ties_and_order():
    mapping = build_mapping([2, 0], [0, 2], [[0, 1, 2]], [[0, 1, 2]])
    np.testing.assert_array_equal(mapping.apply([[20, 22], [0, 2]]), [[0, 22, 22]])


@pytest.mark.parametrize("lat, target", [([0, 0], 0), ([0, 1], -1), ([0, 1], np.nan)])
def test_invalid_coordinates(lat, target):
    with pytest.raises(ValueError):
        build_mapping(lat, [0, 1], [[target]], [[0]])


def test_shape_mismatch():
    with pytest.raises(ValueError):
        build_mapping([0, 1], [0, 1], [[0]], [[0]]).apply([1, 2])


def test_region_masks():
    table = pd.DataFrame({"x": [1, 2], "y": [1, 2], "NO": [1, 2]})
    masks = regional_masks(table, (2, 2))
    np.testing.assert_array_equal(masks[1], [[True, False], [False, False]])
    with pytest.raises(ValueError):
        regional_masks(table.assign(x=[0, 2]), (2, 2))
    with pytest.raises(ValueError):
        regional_masks(pd.concat([table, table.iloc[:1].assign(NO=2)]), (2, 2))


def test_netcdf_roundtrip(tmp_path):
    src = xr.Dataset({"v": (("time", "latitude", "longitude"), np.arange(8).reshape(2,2,2))},
                     coords={"time": [0,1], "latitude": [0,1], "longitude": [10,11]})
    dst = xr.Dataset({"nav_lat": (("y","x"), [[1.]]), "nav_lon": (("y","x"), [[10.]])})
    src.to_netcdf(tmp_path/"src.nc")
    dst.to_netcdf(tmp_path/"dst.nc")
    result = regrid_file(tmp_path/"src.nc", tmp_path/"dst.nc", "v")
    assert result.dims == ("time", "y", "x")
    np.testing.assert_array_equal(result.values.ravel(), [2,6])
