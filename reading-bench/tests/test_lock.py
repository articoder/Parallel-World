import json
import shutil

import pytest

from readbench import lock
from readbench.cli import main
from readbench.config import CONFIG_DIR


@pytest.fixture
def lock_root(tmp_path, monkeypatch):
    shutil.copytree(CONFIG_DIR, tmp_path / "config")
    monkeypatch.setattr(lock, "ROOT_DIR", tmp_path)
    monkeypatch.setattr(lock, "ensure_ready", lambda set_id="v1": None)
    return tmp_path


def test_lock_hashes_change_and_restore(lock_root):
    assert lock.latest_lock() is None
    path = lock.create_lock()
    assert path.name == "protocol_1.lock.json"
    assert set(json.loads(path.read_text())["files"]) == set(lock.LOCK_FILES)
    assert lock.verify_lock() == (True, [])
    prompt = lock_root / "config/prompts/locate_describe_v1.txt"
    original = prompt.read_bytes()
    prompt.write_bytes(original + b"x")
    assert lock.verify_lock() == (False, ["config/prompts/locate_describe_v1.txt"])
    assert main(["run", "--set", "v1", "--reader", "opus55", "--scored"]) == 1
    prompt.write_bytes(original)
    assert lock.verify_lock() == (True, [])
    (lock_root / "config/readers.yaml").write_text("changed reader settings")
    assert lock.verify_lock() == (True, [])


def test_lock_refuses_unmet_preconditions(lock_root, monkeypatch):
    def not_ready(set_id="v1"):
        raise ValueError("Missing grid checks")

    monkeypatch.setattr(lock, "ensure_ready", not_ready)
    with pytest.raises(ValueError, match="grid"):
        lock.create_lock()
    assert lock.latest_lock() is None
