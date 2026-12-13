"""Copy Reading Bench into the public GitHub repository.

Every file under reading-bench/ falls under the first rule below that matches it. Files in
the "own" group are published. Files in the "ase" group are material from Archaeology
South-East (test images cut from their drone surveys and report plates, and report figures
showing those images); they are published only with --with-ase, which also publishes the
English website under docs/ for GitHub Pages. Files in the "local" group are never published;
they include the Chinese editions of the reports and the Chinese website, which are kept for
internal use. A file that no rule matches stops the run, so a new kind of file is never
published by accident.

The script manages two folders of the destination, reading-bench/ and docs/, and makes
each an exact copy of the selection; it leaves every other file of the destination alone,
including docs/tutorial/, where the Parallel Worlds user guide is published separately
(plugin/scripts/publish-tutorial.mjs).
It stops before copying anything if a selected file looks like it holds a key, a token, an
email address or an embedded image, or is too large for GitHub.

Usage (from reading-bench/):
    python scripts/publish_github.py ../../Parallel-World --dry-run --list files.tsv
    python scripts/publish_github.py ../../Parallel-World
    python scripts/publish_github.py ../../Parallel-World --with-ase

Use --with-ase only once Archaeology South-East has cleared their material for public
release, and rebuild the English website first:
    python -m readbench.export_web exports/local-web
(the export folder must not exist when you rebuild it).
"""

from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CHINESE = r"(^|/)[^/]+\.zh\.[A-Za-z0-9]+$"  # Chinese editions, kept for internal use

RULES = [
    # Never published.
    (r"(^|/)(__pycache__|\.pytest_cache|[^/]+\.egg-info)/", "local", "caches"),
    (r"\.pyc$|(^|/)\.DS_Store$", "local", "caches and system files"),
    (r"^\.gitignore$", "local", "ignore rules of the working copy"),
    (r"^exports/local-web/", "site", "built English website, published under docs/ with --with-ase"),
    (r"^exports/local-web-zh/", "local", "Chinese website, kept for internal use"),
    (CHINESE, "local", "Chinese editions, kept for internal use"),
    (r"^data/tiles/", "local", "intermediate survey images"),
    (r"^data/qa/.*\.(png|jpe?g|tiff?)$", "local", "alignment overlays drawn on survey images"),
    (r"^data/examples/.*\.png$", "local", "prompt example images"),
    (r"^results/[^/]+/figures/examples/", "local", "example figures drawn on survey images"),
    (r"^report/acceptance-note-draft\.md$", "local", "internal working file"),
    (r"(^|/)PLAN[^/]*\.md$|^diagnostics/[^/]+/[^/]*ADDENDUM[^/]*\.md$", "local",
     "working plans and their addenda (in Chinese)"),
    (r"^data_sources/(SUMMARY\.md|local_manifest\.csv|sharepoint_inventory\.csv"
     r"|expansion_v2/(README\.md|manifest\.json|sources\.json))$", "local", "internal records"),
    # Archaeology South-East material.
    (r"^data/items/.*\.png$", "ase", "test images cut from the surveys and report plates"),
    (r"^report/figures/fig[2-5]_.*\.png$", "ase", "report figures showing survey images"),
    # Published.
    (r"^(README\.md|environment\.yml|pyproject\.toml)$", "own", "project files"),
    (r"^(config|readbench|web|tests|scripts)/", "own", "code, configuration and tests"),
    (r"^data/(items|keys|locks|coding|embeddings|gridcheck|qa|examples)/", "own", "item lists, keys and records"),
    (r"^data_sources/.*\.(py|md|json)$", "own", "survey inspection scripts"),
    (r"^(runs|results|diagnostics)/", "own", "saved replies, scores and follow-up checks"),
    (r"^exports/reader-results/", "own", "GPT-6.2-Astra Max results"),
    (r"^report/", "own", "reports"),
]
RULES = [(re.compile(pattern), group, reason) for pattern, group, reason in RULES]

SITES = [  # (built website, folder under docs/, each page with the note the exporter adds for offline copies)
    ("exports/local-web", "reading-bench", {"index.html": " Offline copy for internal use."}),
]
REDIRECT = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Parallel Worlds</title>
<meta http-equiv="refresh" content="0; url=reading-bench/">
</head>
<body>
<p><a href="reading-bench/">Reading Bench</a></p>
</body>
</html>
"""

MAX_BYTES = 95 * 1024 * 1024  # GitHub refuses files over 100 MiB
SUSPECT = re.compile(
    # Each pattern is written so that it does not match its own text in this file.
    rb"sk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}"
    rb"|xox[bp]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}"
    rb"|ya29\.[A-Za-z0-9_-]{10,}|Bearer [A-Za-z0-9._-]{15,}|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}"
    rb"|data:image/(png|jpe?g|gif|webp)|iVBORw0KGg[o]|/9j/4AA[Q]")
TEXT_SUFFIXES = {".py", ".md", ".json", ".jsonl", ".csv", ".txt", ".log", ".yaml", ".yml", ".toml",
                 ".sh", ".lock", ".last", ".exit", ".sha256", ".js", ".css", ".html", ".svg", ""}


def classify(rel: str) -> tuple[str, str] | None:
    for pattern, group, reason in RULES:
        if pattern.search(rel):
            return group, reason
    return None


def source_files() -> dict[str, tuple[str, str]]:
    found, unmatched = {}, []
    for folder, dirs, files in os.walk(ROOT):
        dirs.sort()
        for name in sorted(files):
            rel = (Path(folder) / name).relative_to(ROOT).as_posix()
            rule = classify(rel)
            if rule is None:
                unmatched.append(rel)
            else:
                found[rel] = rule
    if unmatched:
        sys.exit("No rule covers these files; add one to RULES before publishing:\n  "
                 + "\n  ".join(unmatched[:40]))
    return found


def exact_path_exists(root: Path, rel: str, cache: dict) -> bool:
    """Exists with the same letter case, as on GitHub Pages; macOS ignores case."""
    folder = root
    for part in rel.split("/"):
        if folder not in cache:
            cache[folder] = set(os.listdir(folder)) if folder.is_dir() else set()
        if part not in cache[folder]:
            return False
        folder = folder / part
    return True


def site_files(with_ase: bool) -> dict[str, Path | bytes]:
    if not with_ase:
        return {}
    chosen: dict[str, Path | bytes] = {".nojekyll": b"", "index.html": REDIRECT.encode()}
    for built, target, notes in SITES:
        site = ROOT / built
        cache: dict = {}
        texts = []
        for name, note in notes.items():
            if not (site / name).is_file():
                sys.exit(f"{built}/{name} is missing; rebuild the website.")
            page = (site / name).read_text(encoding="utf-8")
            if page.count(note) != 1:
                sys.exit(f"{built}/{name} does not carry the offline note once; rebuild it.")
            chosen[f"{target}/{name}"] = page.replace(note, "").encode()
            # The page script and data file that the page loads name the other files it uses.
            # Whole-line comments load nothing, so a path they mention is not checked.
            texts += [page] + [re.sub(r"(?m)^\s*//.*$", "", (site / ref).read_text(encoding="utf-8"))
                               for ref in re.findall(r'<script src="(assets/[^"]+)"', page)
                               if exact_path_exists(site, ref, cache)]
        missing = sorted({ref for ref in re.findall(r"assets/[A-Za-z0-9_./-]+\.[A-Za-z0-9]+", "".join(texts))
                          if not exact_path_exists(site, ref, cache)})
        if missing:
            sys.exit(f"{built} links to files that do not exist with that exact case: {missing[:10]}")
        for path in sorted(site.rglob("*")):
            rel = path.relative_to(site).as_posix()
            if path.is_file() and rel not in notes and path.name != ".DS_Store" and not re.search(CHINESE, rel):
                chosen[f"{target}/{rel}"] = path
    return chosen


def check(selection: dict[str, Path | bytes]) -> None:
    problems = []
    for rel, src in selection.items():
        data_size = len(src) if isinstance(src, bytes) else src.stat().st_size
        if data_size > MAX_BYTES:
            problems.append(f"{rel}: {data_size / 2**20:.0f} MiB is too large for GitHub")
        if isinstance(src, Path) and src.suffix.lower() in TEXT_SUFFIXES:
            hit = SUSPECT.search(src.read_bytes())
            if hit:
                problems.append(f"{rel}: contains {hit.group()[:40]!r}")
    if problems:
        sys.exit("Stopped before copying:\n  " + "\n  ".join(problems[:40]))


def mirror(selection: dict[str, Path | bytes], dest: Path, dry_run: bool,
           keep: tuple[str, ...] = ()) -> tuple[int, int]:
    present = {p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()} if dest.exists() else set()
    present = {rel for rel in present if not rel.startswith(keep)} if keep else present
    removed = sorted(present - set(selection))
    copied = 0
    if dry_run:
        changed = [rel for rel, src in selection.items() if rel not in present
                   or (dest / rel).read_bytes() != (src if isinstance(src, bytes) else src.read_bytes())]
        return len(removed), len(changed)
    for rel in removed:
        (dest / rel).unlink()
    for rel, src in selection.items():
        target = dest / rel
        data = src if isinstance(src, bytes) else None
        if target.exists() and target.stat().st_size == (len(data) if data is not None else src.stat().st_size):
            if (data if data is not None else src.read_bytes()) == target.read_bytes():
                continue
        target.parent.mkdir(parents=True, exist_ok=True)
        if data is not None:
            target.write_bytes(data)
        else:
            shutil.copy2(src, target)
        copied += 1
    for folder in sorted((p for p in dest.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
        if not any(folder.iterdir()):
            folder.rmdir()
    return len(removed), copied


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("destination", type=Path, help="local clone of the GitHub repository")
    parser.add_argument("--with-ase", action="store_true",
                        help="also publish Archaeology South-East material and the websites")
    parser.add_argument("--dry-run", action="store_true", help="report what would change and copy nothing")
    parser.add_argument("--list", type=Path, help="write every published file with its size and SHA-256")
    args = parser.parse_args()

    dest = args.destination.resolve()
    if not (dest / ".git").exists():
        sys.exit(f"{dest} is not a Git checkout.")
    if dest == ROOT or ROOT in dest.parents or dest in ROOT.parents:
        sys.exit("The destination must be a separate folder from the working copy.")

    files = source_files()
    groups = {"own", "ase"} if args.with_ase else {"own"}
    bench = {rel: ROOT / rel for rel, (group, _) in files.items() if group in groups}
    docs = site_files(args.with_ase)
    check(bench | {f"docs/{rel}": src for rel, src in docs.items()})

    removed_b, copied_b = mirror(bench, dest / "reading-bench", args.dry_run)
    removed_d, copied_d = mirror(docs, dest / "docs", args.dry_run, keep=("tutorial/",))

    size = lambda src: len(src) if isinstance(src, bytes) else src.stat().st_size
    for group in ("own", "ase", "local", "site"):
        chosen = [rel for rel, (g, _) in files.items() if g == group]
        total = sum((ROOT / rel).stat().st_size for rel in chosen)
        state = "published" if group in groups else ("published under docs/" if group == "site" and args.with_ase else "left out")
        print(f"{group:5}  {len(chosen):5} files  {total / 1e6:7.1f} MB  {state}")
    print(f"docs   {len(docs):5} files  {sum(map(size, docs.values())) / 1e6:7.1f} MB  website for GitHub Pages")
    verb = "would copy" if args.dry_run else "copied"
    print(f"reading-bench/: {verb} {copied_b}, removed {removed_b}; docs/: {verb} {copied_d}, removed {removed_d}")

    if args.list:
        lines = ["group\tbytes\tsha256\tpath"]
        for rel, src in sorted(bench.items()):
            lines.append(f"{files[rel][0]}\t{src.stat().st_size}\t{hashlib.sha256(src.read_bytes()).hexdigest()}\treading-bench/{rel}")
        for rel, src in sorted(docs.items()):
            data = src if isinstance(src, bytes) else src.read_bytes()
            lines.append(f"site\t{len(data)}\t{hashlib.sha256(data).hexdigest()}\tdocs/{rel}")
        args.list.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
