"""T1.7: report the BNG correction consumed by layer.shift_m."""

import numpy as np
from scipy.ndimage import gaussian_filter

from readbench.config import Layer
from readbench.geo.qa import measure_offset
from readbench.geo.render import Bounds


def test_offset_and_shift_correction(make_tiff):
    noise = gaussian_filter(np.random.default_rng(1).normal(size=(400, 400)), 2)
    pixels = np.clip(127 + noise * 150, 0, 255).astype(np.uint8)
    a_path = make_tiff("a.tif", np.stack([pixels] * 3))
    # B needs +5 pixels east and -3 pixels north to match A.
    shifted = np.roll(pixels, (-3, -5), axis=(0, 1))
    b_path = make_tiff("b.tif", np.stack([shifted] * 3))
    common = dict(kind="rgb", index="RGB", month="apr", survey="Synthetic")
    a, b = Layer(id="a", path=a_path, **common), Layer(id="b", path=b_path, **common)
    bounds = Bounds(533005, 104665, 533035, 104695)
    dx, dy, error = measure_offset(a, b, bounds, px=300)
    assert np.allclose((dx, dy), (0.5, -0.3), atol=0.05)
    assert np.isfinite(error)
    b.shift_m = (dx, dy)
    dx, dy, _ = measure_offset(a, b, bounds, px=300)
    assert abs(dx) < 0.05 and abs(dy) < 0.05


def test_reference_uses_set_membership_and_prefers_same_month():
    from readbench.geo.qa import reference_layer

    def layer(id, month, kind="rgb", source="survey_product"):
        return Layer(id=id,path="unused.tif",kind=kind,index="RGB",month=month,survey="Test",source=source)

    both = {"apr_rgb", "dec_rgb"}
    assert reference_layer(layer("apr_rgb", "apr"), both) == "dec_rgb"
    assert reference_layer(layer("dec_rgb", "dec"), both) == "apr_rgb"
    assert reference_layer(layer("fig_rgb_apr", "apr", source="report_figure"), both) == "apr_rgb"
    assert reference_layer(layer("fig_rgb_dec", "dec", source="report_figure"), both) == "dec_rgb"
    assert reference_layer(layer("dec_index", "dec", kind="index_colour"), {"apr_rgb", "dec_index"}) == "apr_rgb"
    assert reference_layer(layer("apr_rgb", "apr"), {"apr_rgb", "dec_index"}) is None
