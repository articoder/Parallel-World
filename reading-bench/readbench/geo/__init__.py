"""British National Grid geometry, rendering and quality checks."""

import os
from pathlib import Path

def configure_local_proj() -> None:
    """Use installed grids even when the sandbox changes PROJ's user directory."""
    # CNN/grid drawing needs no GDAL. Keep its OpenMP runtime out of that process.
    from osgeo import osr
    from pyproj import datadir, network

    installed = Path.home() / "Library/Application Support/proj"
    if installed.is_dir() and str(installed) not in datadir.get_data_dir().split(os.pathsep):
        datadir.append_data_dir(str(installed))
    network.set_network_enabled(False)
    osr.SetPROJEnableNetwork(False)
    osr.SetPROJSearchPaths(datadir.get_data_dir().split(os.pathsep))
