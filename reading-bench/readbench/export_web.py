"""Export the saved Reading Bench results as a local, read-only website.

The English edition is one page in English. The Chinese edition is one page that shows Simplified Chinese
or English: a link in its header changes the language in place and keeps the reader's place, and since the
page itself is never replaced, the browser keeps the reader's zoom. Each language has its own page script
and data file; the test images, result files, report figures and stylesheet are shared.
"""

import argparse
import copy
from html import escape, unescape
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
from urllib.parse import quote

from . import documents, server, zh
from .config import ROOT_DIR

# Each language's data file, its name in that language, and the note that marks the footer of an offline
# copy. The first language is the one the Chinese edition opens in.
EDITIONS = {
    "zh": {"snapshot": "snapshot.zh.js", "lang": "zh-Hans", "name": zh.LANGUAGE_NAME,
           "offline_note": zh.OFFLINE_NOTE},
    "en": {"snapshot": "snapshot.js", "lang": "en-GB", "name": "English",
           "offline_note": " Offline copy for internal use."},
}
GLOBE = ('<svg aria-hidden="true" viewBox="0 0 16 16" width="15" height="15"><circle cx="8" cy="8" r="6.25"/>'
         '<path d="M1.75 8h12.5M8 1.75c1.7 1.8 2.55 3.9 2.55 6.25S9.7 12.45 8 14.25M8 1.75C6.3 3.55 5.45 5.65 5.45 8'
         's.85 4.45 2.55 6.25"/></svg>')

STYLESHEET = re.compile(r'href="/web/style\.css[^"\n]*"')
PAGE_SCRIPT = re.compile(r'<script type="module" src="/web/app\.js[^"\n]*"></script>')
ROUND_TABS = re.compile(r'<div class="round-tabs" id="round-tabs"[^>]*></div>')
TITLE = re.compile(r"<title>(.*?)</title>")
BODY = re.compile(r"(<body>\n)(.*?)(</body>)", re.S)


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


def export_data(assets):
    """Copy the test images, result files and report figures, and return the data the page script reads."""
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
    for figure in documents.list_figures(server.ROOT_DIR):
        copy_file(figure, assets / "report" / "figures" / figure.name)
    return sets, responses


def write_snapshot(path, sets, responses, docs):
    snapshot = json.dumps(
        dict(sets=sets, responses=responses, documents=docs),
        allow_nan=False,
        separators=(",", ":"),
    )
    path.write_text(f"window.readingBenchSnapshot = {snapshot};\n", encoding="utf-8")


def language_switch(current):
    """The header link that changes the Chinese edition to its other language, named in that language."""
    other = next(lang for lang in EDITIONS if lang != current)
    code, name = EDITIONS[other]["lang"], EDITIONS[other]["name"]
    return f'<a class="lang-switch" href="?lang={other}" lang="{code}" hreflang="{code}">{GLOBE}{name}</a>'


def page_script(lang):
    """The page script in one language; the Chinese one is checked against the translation catalogue."""
    script = (server.WEB_DIR / "app.js").read_text(encoding="utf-8")
    return zh.translate(script, zh.APP, "web/app.js") if lang == "zh" else script


def write_data(path, lang, sets, responses):
    """Write one language's data file: the results with their labels, and the documents in that language."""
    docs = documents.export_all_documents(
        server.ROOT_DIR,
        figure_base="assets/report/figures",
        result_base="assets/results",
        specs=zh.DOCUMENT_SPECS if lang == "zh" else None,
    )
    write_snapshot(path, sets, responses, docs)


def page(lang, scripts, switch=""):
    """One language's page with the given script tags, and the language switch after the round tabs if given."""
    index = (server.WEB_DIR / "index.html").read_text(encoding="utf-8")
    index, styles = STYLESHEET.subn('href="assets/style.css"', index)
    index, page_scripts = PAGE_SCRIPT.subn(scripts, index)
    if styles != 1 or page_scripts != 1 or index.count("</footer>") != 1:
        raise ValueError("The Reading Bench page no longer has the expected stylesheet, script and footer")
    if lang == "zh":
        index = zh.translate(index, zh.INDEX, "web/index.html")
    if switch:
        index, switches = ROUND_TABS.subn(lambda tabs: f"{tabs[0]}\n      {switch}", index)
        if switches != 1:
            raise ValueError("The Reading Bench page no longer has the round tabs that the language switch follows")
    return index.replace("</footer>", f"{EDITIONS[lang]['offline_note']}</footer>")


def wrapped_script(script, lang):
    """The page script as a function that assets/language.js starts, so that both languages' copies can load
    into one page without their top-level names clashing."""
    return f"window.readingBenchLanguages.apps.{lang} = function () {{\n{script}\n}};\n"


def bilingual_page(pages):
    """Join the languages' pages into one: the first language's head, each language's body in a template
    for assets/language.js to put on show, and that script."""
    templates = []
    for lang, html in pages.items():
        title, body = TITLE.search(html), BODY.search(html)
        if not title or not body:
            raise ValueError("The Reading Bench page no longer has the expected title and body")
        data = {"lang": lang, "html-lang": EDITIONS[lang]["lang"], "title": unescape(title[1]),
                "snapshot": f"assets/{EDITIONS[lang]['snapshot']}", "script": f"assets/app.{lang}.js"}
        attributes = " ".join(f'data-{key}="{escape(value)}"' for key, value in data.items())
        templates.append(f"  <template {attributes}>\n{body[2].rstrip()}\n  </template>\n")
    loader = '  <script src="assets/language.js"></script>\n'
    return BODY.sub(lambda body: body[1] + "".join(templates) + loader + body[3], next(iter(pages.values())))


def export_web(destination, lang="en"):
    """Write the offline site to a new folder: lang "en" builds the English edition, and lang "zh" the
    Chinese edition, whose page also shows English."""
    if lang not in EDITIONS:
        raise ValueError(f"Unknown language: {lang}")
    destination = destination.resolve()
    if destination.exists():
        raise FileExistsError(f"Choose a new output folder: {destination}")
    if lang == "zh":
        zh.check_documents(server.ROOT_DIR)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temporary:
        folder = Path(temporary) / "site"
        assets = folder / "assets"
        sets, responses = export_data(assets)
        stylesheet = (server.WEB_DIR / "style.css").read_text(encoding="utf-8")
        if lang == "en":
            (assets / "style.css").write_text(stylesheet, encoding="utf-8")
            (assets / "app.js").write_text(page_script("en"), encoding="utf-8")
            write_data(assets / "snapshot.js", "en", sets, responses)
            scripts = '<script src="assets/snapshot.js"></script>\n  <script src="assets/app.js"></script>'
            (folder / "index.html").write_text(page("en", scripts), encoding="utf-8")
        else:
            (assets / "style.css").write_text(stylesheet + zh.CSS, encoding="utf-8")
            pages = {}
            for page_lang in EDITIONS:
                # The Chinese labels replace the English ones in place, so the Chinese data is built from a copy.
                data = zh.translate_data(*copy.deepcopy((sets, responses))) if page_lang == "zh" else (sets, responses)
                (assets / f"app.{page_lang}.js").write_text(
                    wrapped_script(page_script(page_lang), page_lang), encoding="utf-8")
                write_data(assets / EDITIONS[page_lang]["snapshot"], page_lang, *data)
                pages[page_lang] = page(page_lang, "", language_switch(page_lang))
            copy_file(server.WEB_DIR / "language.js", assets / "language.js")
            (folder / "index.html").write_text(bilingual_page(pages), encoding="utf-8")
        folder.rename(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, nargs="?")
    parser.add_argument("--lang", choices=("en", "zh"), default="en",
                        help="zh builds the Chinese edition, whose page also shows English "
                             "(default folder exports/local-web-zh)")
    args = parser.parse_args()
    default = zh.DEFAULT_DESTINATION if args.lang == "zh" else "exports/local-web"
    destination = args.destination or ROOT_DIR / default
    export_web(destination, args.lang)
    print(destination.resolve() / "index.html")


if __name__ == "__main__":
    main()
