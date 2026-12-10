"""T1.3: row/column direction, pixel boxes and shared grid rendering."""

import numpy as np
from PIL import Image

from readbench.config import load_protocol
from readbench.geo.grid import CELLS, cell_pixel_boxes, cell_polygons, draw_item
from readbench.geo.render import Bounds


def test_cell_coordinates():
    cells = cell_polygons(Bounds(0, 0, 100, 100))
    assert list(cells) == list(CELLS)
    assert cells["A1"].bounds == (0, 75, 25, 100)
    assert cells["D4"].bounds == (75, 0, 100, 25)
    assert cells["B2"].bounds == (25, 50, 50, 75)
    assert sum(cell.area for cell in cells.values()) == 10000
    boxes = cell_pixel_boxes()
    assert boxes["A1"] == (0, 0, 250, 250)
    assert boxes["B2"] == (250, 250, 500, 500)
    assert boxes["D4"] == (750, 750, 1000, 1000)


def test_draw_item_and_margins():
    protocol = load_protocol()
    image = draw_item(Image.new("RGB", (1000, 1000), (80, 80, 80)), protocol)
    assert image.size == (1080, 1080)
    pixels = np.asarray(image)
    assert (pixels[1040:, :] == 255).all()
    assert (pixels[:, 1040:] == 255).all()
    assert (pixels[:40, :40] == 255).all()
    assert (pixels[:40, 40:1040] < 100).any()
    assert (pixels[40:1040, :40] < 100).any()
    assert np.all(pixels[150, 290] > 80)  # first vertical grid line
    assert image.info == {}


def test_cell_labels_supported():
    protocol = load_protocol()
    tile = Image.new("RGB", (1000, 1000), (80, 80, 80))
    margin = np.asarray(draw_item(tile, protocol))
    protocol.render.label_mode = "cell"
    cell = np.asarray(draw_item(tile, protocol))
    for x0, y0, _, _ in cell_pixel_boxes().values():
        assert np.any(margin[y0 + 45:y0 + 80, x0 + 45:x0 + 80] != cell[y0 + 45:y0 + 80, x0 + 45:x0 + 80])
