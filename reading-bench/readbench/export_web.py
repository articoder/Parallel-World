"""Export the saved Reading Bench results as a local, read-only website."""

import argparse
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import quote

from . import documents, server, zh
from .config import ROOT_DIR


def copy_file(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def export_results(set_id, card, assets):
    target = assets / "results" / set_id
    files = ["scorecard.md", "runs_scored.csv", "methods.md", "figures/lift_by_reader.png"]
    for reader in card["readers"]:
        files.extend([f"matrix_{reader}.csv", f"figures/matrix_{reader}.png"])
        if card.get("has_figure_layers"):
            files.append(f"figures/matrix_{reader}_figure.png")
    for name in files:
        copy_file(server._result_path(set_id, name), target / name)
    try:
        copy_file(server._result_path(set_id, "posthoc.md"), target / "posthoc.md")
    except FileNotFoundError:
        pass


def export_snapshot(assets, lang="en"):
    sets = []
    responses = {}
    copied_images = set()
    for set_id in server._sets():
        items = server._items(set_id)
        frame = server._frame(set_id)
        windows = server._windows(set_id)
        card = server._scorecard(set_id, frame)
        manifest = ROOT_DIR / "data/items" / set_id / "manifest.json"
        sets.append(dict(id=set_id, counts=json.loads(manifest.read_text())["counts"],
                         readers=server._readers(set_id)))
        data = {"/api/windows": windows, "/api/scorecard": card}
        for window in windows:
            for entry in window["items"]:
                item = items[entry["item_id"]]
                source = Path(item["image"])
                image = Path("images") / source.relative_to("data/items")
                if image not in copied_images:
                    copy_file(ROOT_DIR / source, assets / image)
                    copied_images.add(image)
                entry["image_url"] = "assets/" + quote(image.as_posix())
                item_id = quote(item["item_id"])
                data[f"/api/runs?item_id={item_id}"] = server._summaries(set_id, item, frame)
                data[f"/api/items/{item_id}/key"] = server._key(set_id, item)
        export_results(set_id, card, assets)
        responses[set_id] = data
        print(f"Exported {set_id}: {len(windows)} windows, {len(items)} images", flush=True)
    if not sets:
        raise ValueError("No Reading Bench test sets are available to export")
    if lang == "zh":
        zh.check_documents(server.ROOT_DIR)
        zh.translate_data(sets, responses)
    docs = documents.export_all_documents(
        server.ROOT_DIR,
        figure_base="assets/report/figures",
        result_base="assets/results",
        specs=zh.DOCUMENT_SPECS if lang == "zh" else None,
    )
    for figure in documents.list_figures(server.ROOT_DIR):
        copy_file(figure, assets / "report" / "figures" / figure.name)
    snapshot = json.dumps(
        dict(sets=sets, responses=responses, documents=docs),
        allow_nan=False,
        separators=(",", ":"),
    )
    (assets / "snapshot.js").write_text(f"window.readingBenchSnapshot = {snapshot};\n", encoding="utf-8")


def export_web(destination, lang="en"):
    """Write the offline site to a new folder; lang "zh" builds the Simplified Chinese edition."""
    if lang not in ("en", "zh"):
        raise ValueError(f"Unknown language: {lang}")
    destination = destination.resolve()
    if destination.exists():
        raise FileExistsError(f"Choose a new output folder: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temporary:
        folder = Path(temporary) / "site"
        assets = folder / "assets"
        for name in ("style.css", "app.js"):
            copy_file(server.WEB_DIR / name, assets / name)
        if lang == "zh":
            script = assets / "app.js"
            script.write_text(zh.translate(script.read_text(encoding="utf-8"), zh.APP, "web/app.js"), encoding="utf-8")
            stylesheet = assets / "style.css"
            stylesheet.write_text(stylesheet.read_text(encoding="utf-8") + zh.CSS, encoding="utf-8")
        export_snapshot(assets, lang)
        index = (server.WEB_DIR / "index.html").read_text(encoding="utf-8")
        index, styles = re.subn(r'href="/web/style\.css[^"\n]*"', 'href="assets/style.css"', index)
        index, scripts = re.subn(r'<script type="module" src="/web/app\.js[^"\n]*"></script>',
                                 '<script src="assets/snapshot.js"></script>\n  <script src="assets/app.js"></script>', index)
        if styles != 1 or scripts != 1:
            raise ValueError("The Reading Bench page no longer has the expected stylesheet and script tags")
        if lang == "zh":
            index = zh.translate(index, zh.INDEX, "web/index.html")
            index = index.replace("</footer>", f"{zh.OFFLINE_NOTE}</footer>")
        else:
            index = index.replace("</footer>", " Offline copy for internal use.</footer>")
        (folder / "index.html").write_text(index, encoding="utf-8")
        folder.rename(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?")
    parser.add_argument("--lang", choices=("en", "zh"), default="en",
                        help="zh builds the Simplified Chinese edition (default folder exports/local-web-zh)")
    args = parser.parse_args()
    default = zh.DEFAULT_DESTINATION if args.lang == "zh" else "exports/local-web"
    destination = args.destination or ROOT_DIR / default
    export_web(destination, args.lang)
    print(destination.resolve() / "index.html")


if __name__ == "__main__":
    main()
