"""T0.2: the preferred WGS84-to-BNG transformation uses OSTN15."""

from pyproj.transformer import TransformerGroup
from pyproj import Transformer, network
import math
from readbench.geo import configure_local_proj


def test_ostn15_available():
    configure_local_proj()
    group = TransformerGroup("EPSG:4326", "EPSG:27700", always_xy=True)
    assert group.best_available
    assert "OSTN15" in group.transformers[0].definition, group.transformers[0].definition


def test_ostn15_works_offline_without_fallback():
    configure_local_proj()
    assert not network.is_network_enabled()
    transformer = Transformer.from_crs(4326, 27700, always_xy=True)
    assert all(math.isfinite(v) for v in transformer.transform(-0.1144, 50.8292, errcheck=True))
    assert "OSTN15" in transformer.get_last_used_operation().definition
