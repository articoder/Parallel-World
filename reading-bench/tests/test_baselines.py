import numpy as np

from readbench.config import load_protocol
from readbench.readers.baselines import brightness_answer


def test_gradient_plus_c3():
    yy, xx = np.mgrid[:1000, :1000]
    tile = 80 + 0.02 * xx + 0.01 * yy
    tile[500:750, 500:750] += 40
    answer = brightness_answer(tile, np.ones(tile.shape, dtype=bool), load_protocol())
    # Jiajie approved retaining the fixed algorithm and its extra false positives.
    assert answer.cells[0].cell == "C3"


def test_gradient_and_constant_abstain():
    yy, xx = np.mgrid[:1000, :1000]
    for tile in (80 + 0.02 * xx + 0.01 * yy, np.full((1000, 1000), 80.0)):
        assert brightness_answer(tile, np.ones(tile.shape, dtype=bool), load_protocol()).cells == []


def test_invalid_cell_not_selected():
    tile = np.full((1000, 1000), 80.0)
    tile[500:750, 500:750] += 40
    valid = np.ones(tile.shape, dtype=bool)
    valid[500:750, 500:750] = False
    assert brightness_answer(tile, valid, load_protocol()).cells == []
