"""Fixed brightness baseline with plane detrending and robust cell scores."""

import time

import numpy as np
from PIL import Image

from ..answer import Answer, CellPick
from ..config import load_protocol
from ..geo.grid import cell_pixel_boxes
from .base import RawResult


def brightness_answer(tile: np.ndarray, valid: np.ndarray, protocol) -> Answer:
    grey = np.asarray(tile, dtype=float)
    if grey.ndim == 3:
        grey = grey[:, :, :3] @ np.array([0.299, 0.587, 0.114])
    valid = valid & np.isfinite(grey)
    empty = Answer(cells=[], description="No cell exceeded the fixed brightness threshold.", confidence="low")
    indices = np.flatnonzero(valid)
    if len(indices) < 3:
        return empty
    rng = np.random.default_rng(protocol.seed)
    chosen = rng.choice(indices, min(20000, len(indices)), replace=False)
    yy, xx = np.indices(grey.shape, dtype=float)
    xx = (xx / max(1, grey.shape[1] - 1)) * 2 - 1
    yy = (yy / max(1, grey.shape[0] - 1)) * 2 - 1
    matrix = np.column_stack([np.ones(len(chosen)), xx.ravel()[chosen], yy.ravel()[chosen]])
    coefficients = np.linalg.lstsq(matrix, grey.ravel()[chosen], rcond=None)[0]
    residual = grey - (coefficients[0] + coefficients[1] * xx + coefficients[2] * yy)
    medians = {}
    for cell, (x0, y0, x1, y1) in cell_pixel_boxes(grey.shape[0]).items():
        mask = valid[y0:y1, x0:x1]
        if mask.mean() >= protocol.baselines.brightness.min_cell_valid_frac:
            medians[cell] = float(np.median(residual[y0:y1, x0:x1][mask]))
    if not medians:
        return empty
    values = np.array(list(medians.values()))
    centre = np.median(values)
    mad = np.median(np.abs(values - centre))
    if mad < 1e-6:
        return empty
    scores = {cell: (value - centre) / (1.4826 * mad) for cell, value in medians.items()}
    selected = sorted((cell for cell in scores if abs(scores[cell]) >= protocol.baselines.brightness.z_threshold),
                      key=lambda cell: -abs(scores[cell]))[:protocol.scoring.max_cells]
    return Answer(cells=[CellPick(cell=cell, shape="patch or area") for cell in selected],
                  description="Detrended brightness: " + "; ".join(f"{cell} z={scores[cell]:.2f}" for cell in selected)
                  if selected else empty.description, confidence="low")


class BrightnessReader:
    def __init__(self, spec):
        self.spec, self.id = spec, spec.id

    def version(self):
        return f"brightness v1; numpy {np.__version__}"

    def read(self, image, prompt, schema, workdir, examples=()):
        if examples:
            raise ValueError("Brightness reader does not accept examples")
        started = time.perf_counter()
        tile = Image.open(image).convert("RGBA")
        pixels = np.asarray(tile)
        answer = brightness_answer(pixels[:, :, :3], pixels[:, :, 3] > 0, load_protocol())
        return RawResult(text=answer.model_dump_json(), latency_s=time.perf_counter() - started)
