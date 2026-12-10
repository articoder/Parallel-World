import hashlib
import json

from PIL import Image

from readbench import gridcheck
from readbench.config import ReaderSpec, load_protocol
from readbench.readers.base import RawResult


def test_gridcheck_images_reproducible_and_circle_position(tmp_path):
    a = gridcheck.generate_images(tmp_path / "a", load_protocol())
    b = gridcheck.generate_images(tmp_path / "b", load_protocol())
    assert len(a) == 12
    assert [row["image_sha256"] for row in a] == [row["image_sha256"] for row in b]
    for row in a:
        x, y = row["centre_px"]
        col, line = ord(row["cell"][0]) - 65, int(row["cell"][1]) - 1
        assert 40 + 250 * col < x < 40 + 250 * (col + 1)
        assert 40 + 250 * line < y < 40 + 250 * (line + 1)
        assert Image.open(row["image"]).getpixel((x, y)) == tuple(row["colour"])


def test_fake_reader_gets_twelve_and_can_resume(tmp_path, monkeypatch):
    monkeypatch.setattr(gridcheck, "ROOT_DIR", tmp_path)
    spec = ReaderSpec(id="fake", route="claude_cli", model="fake")
    monkeypatch.setattr(gridcheck, "select_readers", lambda arg: [spec])
    images = gridcheck.generate_images(tmp_path / "data/gridcheck", load_protocol())
    truth = {row["image_sha256"]: row["cell"] for row in images}
    calls = []

    class FakeReader:
        def version(self):
            return "fake 1"

        def read(self, image, prompt, schema, workdir):
            assert [path.name for path in workdir.iterdir()] == ["image.png"]
            assert "Answer only by looking at image.png. Do not run code, run commands, list directories or search the web." in prompt
            calls.append(image)
            cell = truth[hashlib.sha256(image.read_bytes()).hexdigest()]
            return RawResult(text=json.dumps({"cell": cell}))

    monkeypatch.setattr(gridcheck, "make_reader", lambda spec: FakeReader())
    summary = gridcheck.run_gridcheck("all")
    assert summary["fake"]["correct"] == 12 and summary["fake"]["passed"]
    assert len(calls) == 12
    assert gridcheck.run_gridcheck("all") == summary
    assert len(calls) == 12
