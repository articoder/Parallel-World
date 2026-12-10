"""Pretrained ConvNeXt embeddings and leave-one-feature prototypes."""

from functools import lru_cache
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlparse

import numpy as np
from PIL import Image
from shapely import box

from ..answer import Answer, CellPick
from ..config import ROOT_DIR, load_protocol
from ..geo.grid import CELLS, cell_pixel_boxes
from .base import RawResult


def _normalise(values):
    values = np.asarray(values, dtype=float)
    return values / np.maximum(np.linalg.norm(values, axis=-1, keepdims=True), 1e-12)


def prototype_answer(query, target, references, min_other_features=3, score_threshold=0.0):
    target_box = box(*target["bounds_bng"])
    refs = [row for row in references if row["layer_id"] == target["layer_id"]
            and row["item_id"] != target["item_id"] and row.get("kind") != "dev"
            and (target.get("feature") is None or row.get("feature") != target["feature"])
            and target_box.intersection(box(*row["bounds_bng"])).area == 0]
    empty = Answer(cells=[], description="Insufficient independent features for a prototype.", confidence="low")
    if len({row["feature"] for row in refs if row.get("feature") is not None}) < min_other_features:
        return empty, ["no_prototype"]
    foreground, background = [], []
    for row in refs:
        keys = set(row["key_strict"])
        for cell, embedding in zip(CELLS, row["embeddings"]):
            (foreground if cell in keys else background).append(embedding)
    if not foreground or not background:
        return empty, ["no_prototype"]
    feature_mean, background_mean = np.mean(foreground, axis=0), np.mean(background, axis=0)
    if min(np.linalg.norm(feature_mean), np.linalg.norm(background_mean)) < 1e-12:
        return empty, ["no_prototype"]
    scores = _normalise(query) @ _normalise(feature_mean) - _normalise(query) @ _normalise(background_mean)
    selected = [int(i) for i in np.argsort(-scores, kind="stable") if scores[i] > score_threshold][:3]
    return Answer(cells=[CellPick(cell=CELLS[i], shape="unsure") for i in selected],
                  description="Prototype cosine differences: " + "; ".join(f"{CELLS[i]}={scores[i]:.4f}" for i in selected)
                  if selected else "No cell exceeded the fixed prototype threshold.", confidence="low"), []


def _file_sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


@lru_cache(maxsize=1)
def get_backbone(name="convnext_base.fb_in22k", device="mps"):
    import torch
    import timm
    from huggingface_hub import try_to_load_from_cache

    if device == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError("MPS is unavailable here; run the CNN check in the terminal")
    available = timm.list_models(pretrained=True)
    if name not in available:
        raise ValueError(f"Unknown pretrained backbone: {name}")
    model = timm.create_model(name, pretrained=True, num_classes=0).eval().to(device)
    config = timm.data.resolve_data_config({}, model=model)
    transform = timm.data.create_transform(**config)
    pretrained = model.pretrained_cfg
    paths = []
    if pretrained.get("file"):
        paths.append(Path(pretrained["file"]))
    if pretrained.get("hf_hub_id"):
        for filename in (pretrained.get("hf_hub_filename"), "model.safetensors", "pytorch_model.bin"):
            if filename:
                cached = try_to_load_from_cache(pretrained["hf_hub_id"], filename)
                if isinstance(cached, str):
                    paths.append(Path(cached))
    if pretrained.get("url"):
        paths.append(Path(torch.hub.get_dir()) / "checkpoints" / Path(urlparse(pretrained["url"]).path).name)
    weight_path = next((path for path in paths if path.is_file()), None)
    if weight_path is None:
        raise RuntimeError("Cannot locate the downloaded pretrained weight file for hashing")
    meta = {"backbone": name, "weights_sha256": _file_sha(weight_path), "torch_version": torch.__version__, "device": device}
    return model, transform, meta


def embed_cells(tile, name="convnext_base.fb_in22k", device="mps") -> np.ndarray:
    import torch

    model, transform, _ = get_backbone(name, device)
    tile = Image.fromarray(tile) if isinstance(tile, np.ndarray) else tile
    tile = tile.convert("RGB")
    batch = torch.stack([transform(tile.crop(bounds)) for bounds in cell_pixel_boxes(tile.width).values()]).to(device)
    with torch.inference_mode():
        result = model(batch).float().cpu().numpy()
    return _normalise(result).astype(np.float32)


class CNNReader:
    def __init__(self, spec):
        self.spec, self.id = spec, spec.id
        self.references = None

    def version(self):
        import torch

        return f"{self.spec.model}; torch {torch.__version__}"

    def prepare_item(self, set_id, item, root=ROOT_DIR):
        self.root, self.set_id, self.item = Path(root), set_id, item
        if self.references is None:
            keys = {row["item_id"]: row for row in map(json.loads, (self.root / "data/keys" / set_id / "keys.jsonl").read_text().splitlines())}
            rows = list(map(json.loads, (self.root / "data/items" / set_id / "items.jsonl").read_text().splitlines()))
            self.targets = {row["item_id"]: {**row, **keys[row["item_id"]]} for row in rows}
            self.references = [self.targets[row["item_id"]] for row in rows if row["kind"] != "dev"]

    def _embedding(self, item, override=None):
        name, device = self.spec.model, self.spec.settings["device"]
        _, _, metadata = get_backbone(name, device)
        source = Path(override) if override else self.root / item["tile"]
        fingerprint = {**metadata, "tile_sha256": _file_sha(source)}
        folder = self.root / "data/embeddings" / self.set_id
        if self.set_id not in {"v1", "v2"}:
            folder = folder / self.id
        folder.mkdir(parents=True, exist_ok=True)
        path, info = folder / f"{item['item_id']}.npy", folder / f"{item['item_id']}.json"
        if path.exists() and info.exists() and json.loads(info.read_text()) == fingerprint:
            return np.load(path, allow_pickle=False)
        embeddings = embed_cells(Image.open(source), name, device)
        np.save(path, embeddings, allow_pickle=False)
        info.write_text(json.dumps(fingerprint, sort_keys=True) + "\n")
        return embeddings

    def read(self, image, prompt, schema, workdir, examples=()):
        if examples:
            raise ValueError("CNN reader does not accept examples")
        started = time.perf_counter()
        if self.references is None:
            raise RuntimeError("CNN item context is not prepared")
        for reference in self.references:
            if "embeddings" not in reference:
                reference["embeddings"] = self._embedding(reference)
        query = self._embedding(self.item, override=image)
        answer, violations = prototype_answer(query, self.targets[self.item["item_id"]], self.references,
            min_other_features=self.spec.settings["min_other_features"], score_threshold=load_protocol().baselines.cnn.score_threshold)
        _, _, metadata = get_backbone(self.spec.model, self.spec.settings["device"])
        return RawResult(text=answer.model_dump_json(), latency_s=time.perf_counter() - started,
                         meta={**metadata, "violations": violations})


def smoke_cnn(spec=None, set_id="v1"):
    import torch

    rows = list(map(json.loads, (ROOT_DIR / "data/items" / set_id / "items.jsonl").read_text().splitlines()))
    item = next(row for row in rows if row["kind"] == "dev")
    name, device = (spec.model, spec.settings["device"]) if spec else ("convnext_base.fb_in22k", "mps")
    model, _, metadata = get_backbone(name, device)
    if device == "mps":
        torch.mps.synchronize()
    started = time.perf_counter()
    embeddings = embed_cells(Image.open(ROOT_DIR / item["tile"]), name, device)
    if device == "mps":
        torch.mps.synchronize()
    elapsed = time.perf_counter() - started
    result = {**metadata, "shape": list(embeddings.shape), "latency_s": elapsed,
              "ok": embeddings.shape == (16, model.num_features if spec else 1024) and elapsed < 10}
    folder = ROOT_DIR / "data/qa" / set_id
    folder.mkdir(parents=True, exist_ok=True)
    filename = "cnn_smoke.json" if set_id == "v1" else f"cnn_smoke_{spec.id}.json"
    (folder / filename).write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    return result
