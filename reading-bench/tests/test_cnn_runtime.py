"""Regression: the CNN-only process must not load GDAL's second OpenMP runtime."""

import subprocess
import sys


def test_cnn_import_does_not_load_gdal():
    result = subprocess.run(
        [sys.executable, "-c", "import sys; import readbench.readers.cnn; assert not any(m.startswith('osgeo') for m in sys.modules)"],
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_cnn_parallel_cpu_initialisation_does_not_crash():
    # ConvNeXt uses erfinv_ during truncated-normal parameter initialisation.
    # No weights, source images, network calls or GPU are needed for this check.
    result = subprocess.run(
        [sys.executable, "-X", "faulthandler", "-u", "-c",
         "import readbench.readers.cnn; import torch; x=torch.empty((1024,1024)); "
         "torch.nn.init.trunc_normal_(x,std=0.02); assert torch.isfinite(x).all(); print('initialisation OK')"],
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
