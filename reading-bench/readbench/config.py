"""Validated configuration and report-based visibility rules."""

from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT_DIR / "config"

Shape = Literal["ring or curve", "straight line", "spot or pit", "patch or area", "unsure"]
Expectation = Literal["visible", "not_visible", "not_reported"]


class ConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Layer(ConfigModel):
    id: str = Field(min_length=1)
    path: Path
    kind: Literal["rgb", "index_colour", "index_grey", "band_grey", "dem", "hillshade"]
    index: Literal[
        "RGB", "DEM", "NIR", "RE", "NDVI", "GNDVI", "OSAVI", "ARVI", "NDRE",
        "BGNDRE", "NDRE-NDVI",
    ]
    month: Literal["apr", "dec"]
    survey: str = Field(min_length=1)
    shift_m: tuple[float, float] = (0.0, 0.0)
    source: Literal["survey_product", "report_figure"] = "survey_product"
    lighting: str | None = None


class Site(ConfigModel):
    site_id: str
    crs: Literal["EPSG:27700"]
    features_path: Path
    known_features_paths: list[Path] = Field(default_factory=list)
    layers: list[Layer] = Field(min_length=1)


class Feature(ConfigModel):
    id: int = Field(ge=1)
    summary: str = Field(min_length=1)
    visible: list[str]
    not_visible: list[str]
    shape_ok: list[Shape] = Field(min_length=1)
    confounds: list[str]


class FeatureConfig(ConfigModel):
    source: str
    shapes: list[Shape] = Field(min_length=1)
    features: list[Feature] = Field(min_length=1)


class RenderConfig(ConfigModel):
    image_px: int = Field(gt=0)
    margin_px: int = Field(ge=0)
    label_mode: Literal["margin", "cell"]
    label_font_px: int = Field(gt=0)
    grid_n: int = Field(gt=0)
    grid_line_px: int = Field(gt=0)
    grid_line_rgba: tuple[int, int, int, int]
    resampling: Literal["average"]
    min_valid_frac: float = Field(ge=0, le=1)
    grey_stretch_percentiles: tuple[float, float]
    dem_render_m: float = Field(gt=0)


class BackgroundConfig(ConfigModel):
    count: int = Field(ge=0)
    size_m: float = Field(gt=0)
    buffer_m: float = Field(ge=0)
    layers_per_window: int = Field(gt=0)


class DevConfig(ConfigModel):
    count: int = Field(ge=0)
    size_m: float = Field(gt=0)
    layers: list[str] = Field(min_length=1)


class WindowConfig(ConfigModel):
    size_factor: float = Field(gt=0)
    size_min_m: float = Field(gt=0)
    size_max_m: float = Field(gt=0)
    placement_margin_m: float = Field(ge=0)
    max_tries: int = Field(gt=0)
    control_grid_step_m: float = Field(gt=0)
    background: BackgroundConfig
    dev: DevConfig


class KeyConfig(ConfigModel):
    min_overlap_frac: float = Field(ge=0, le=1)
    lenient_line_buffer_m: float = Field(ge=0)


class ScoringConfig(ConfigModel):
    max_cells: int = Field(gt=0)
    bootstrap_reps: int = Field(gt=0)
    permutation_reps: int = Field(gt=0)


class BrightnessConfig(ConfigModel):
    z_threshold: float = Field(gt=0)
    min_cell_valid_frac: float = Field(ge=0, le=1)


class CNNConfig(ConfigModel):
    score_threshold: float


class BaselineConfig(ConfigModel):
    brightness: BrightnessConfig
    cnn: CNNConfig


class TimeoutConfig(ConfigModel):
    local: int = Field(gt=0)
    cli: int = Field(gt=0)


class RunConfig(ConfigModel):
    repeats_vlm: int = Field(gt=0)
    timeout_s: TimeoutConfig
    max_transport_retries: int = Field(ge=0)
    max_format_repairs: int = Field(ge=0)


class GridcheckConfig(ConfigModel):
    n_images: int = Field(gt=0)
    circle_radius_px: int = Field(gt=0)
    pass_min: int = Field(gt=0)


class Protocol(ConfigModel):
    seed: int
    render: RenderConfig
    windows: WindowConfig
    keys: KeyConfig
    scoring: ScoringConfig
    baselines: BaselineConfig
    runs: RunConfig
    gridcheck: GridcheckConfig


class ReaderSpec(ConfigModel):
    id: str = Field(min_length=1)
    route: Literal[
        "ollama", "codex_cli", "claude_cli", "agy_cli", "cnn_prototype", "brightness", "manual"
    ]
    model: str = Field(min_length=1)
    settings: dict[str, Any] = Field(default_factory=dict)
    notes: str | None = None
    enabled: bool = True


class ReaderConfig(ConfigModel):
    readers: list[ReaderSpec]


class ItemSetSpec(ConfigModel):
    layers: list[str] = Field(min_length=1)
    per_feature: Literal["all", "report"]
    readers: list[str] | None = None
    lock: str | None = None
    lock_files: list[str] = Field(default_factory=list)
    derived_from: str | None = None
    post_lock_readers: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_post_lock_readers(self):
        if not set(self.post_lock_readers) <= set(self.readers or []):
            raise ValueError("post_lock_readers must be included in the set's readers")
        return self


class SetConfig(ConfigModel):
    sets: dict[str, ItemSetSpec]


def _read(filename: str, path: Path | str | None) -> dict:
    source = Path(path) if path is not None else CONFIG_DIR / filename
    with source.open(encoding="utf-8") as stream:
        data = yaml.safe_load(stream)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a YAML mapping in {source}")
    return data


def _unique_ids(values: list, label: str) -> None:
    ids = [value.id for value in values]
    if len(ids) != len(set(ids)):
        raise ValueError(f"Duplicate {label} ids")


def load_site(check_paths: bool = False, *, path: Path | str | None = None) -> Site:
    site = Site.model_validate(_read("site.yaml", path))
    _unique_ids(site.layers, "layer")
    if check_paths:
        paths = [site.features_path, *site.known_features_paths, *(layer.path for layer in site.layers)]
        missing = [source for source in paths if not source.is_file()]
        if missing:
            raise FileNotFoundError("Missing source paths:\n" + "\n".join(map(str, missing)))
    return site


def load_features(*, path: Path | str | None = None) -> list[Feature]:
    config = FeatureConfig.model_validate(_read("features.yaml", path))
    _unique_ids(config.features, "feature")
    for feature in config.features:
        if not set(feature.shape_ok) <= set(config.shapes):
            raise ValueError(f"Feature {feature.id}: shape_ok is not included in shapes")
    return config.features


def load_protocol(*, path: Path | str | None = None) -> Protocol:
    return Protocol.model_validate(_read("protocol.yaml", path))


def load_readers(*, path: Path | str | None = None) -> list[ReaderSpec]:
    readers = ReaderConfig.model_validate(_read("readers.yaml", path)).readers
    _unique_ids(readers, "reader")
    return readers


def load_sets(*, path: Path | str | None = None) -> dict[str, ItemSetSpec]:
    return SetConfig.model_validate(_read("sets.yaml", path)).sets


def set_spec(set_id: str, *, path: Path | str | None = None) -> ItemSetSpec:
    sets = load_sets(path=path)
    if set_id not in sets:
        raise ValueError(f"Unknown set: {set_id}")
    return sets[set_id]


def set_readers(set_id: str, *, config_dir: Path | None = None) -> list[ReaderSpec]:
    folder = config_dir or CONFIG_DIR
    spec = set_spec(set_id, path=folder / "sets.yaml")
    readers = load_readers(path=folder / "readers.yaml")
    if spec.readers is None:
        return [reader for reader in readers if reader.enabled]
    by_id = {reader.id: reader for reader in readers}
    if len(spec.readers) != len(set(spec.readers)):
        raise ValueError(f"Duplicate reader ids in set {set_id}")
    for name in spec.readers:
        if name not in by_id or not by_id[name].enabled:
            raise ValueError(f"Unknown or disabled reader {name} in set {set_id}")
    return [by_id[name] for name in spec.readers]


def select_readers(arg: str) -> list[ReaderSpec]:
    readers = load_readers()
    if arg == "all":
        return [reader for reader in readers if reader.enabled]
    for reader in readers:
        if reader.id == arg:
            if not reader.enabled:
                detail = "enable local models in Phase L" if reader.route == "ollama" else "see config/readers.yaml notes"
                raise ValueError(f"Reader {arg} is disabled; {detail}.")
            return [reader]
    raise ValueError(f"Unknown reader: {arg}. Available ids: {', '.join(r.id for r in readers)}")


def expectation(feature: Feature, layer: Layer) -> Expectation:
    name = f"{layer.index}_{layer.month}"
    if any(fnmatchcase(name, pattern) for pattern in feature.visible):
        return "visible"
    if any(fnmatchcase(name, pattern) for pattern in feature.not_visible):
        return "not_visible"
    return "not_reported"
