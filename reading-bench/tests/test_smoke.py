"""T0.1: required dependencies and the Python CLI entry point."""

import importlib
import subprocess
import sys


def test_imports():
    for module in (
        "osgeo.gdal", "pyproj", "geopandas", "shapely", "torch", "timm", "fastapi"
    ):
        importlib.import_module(module)


def test_cli_help():
    result = subprocess.run(
        [sys.executable, "-m", "readbench", "--help"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout
    assert "Reading Bench" in result.stdout
