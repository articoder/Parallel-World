"""Paths and read-only inputs for the authorised exploratory diagnostic."""

from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ASSETS = Path('/Users/jiajiezhang/Data/parallel-worlds/reading-bench-diagnostics/2026-11-13')
sys.path.insert(0, str(ROOT))


def digest(path):
    h = sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def inputs():
    items = {r['item_id']: r for r in read_jsonl(ROOT / 'data/items/v3/items.jsonl')}
    keys = {r['item_id']: r for r in read_jsonl(ROOT / 'data/keys/v3/keys.jsonl')}
    return items, keys


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + '\n')


def protected_files():
    directories = ['config', 'data/locks', 'data/items', 'data/tiles', 'data/keys',
                   'data/examples', 'data/coding', 'data/embeddings', 'runs', 'results', 'report', 'readbench']
    paths = set()
    for folder in directories:
        for path in (ROOT / folder).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts:
                paths.add(path)
    paths.update(ROOT / name for name in ['PLAN.md', 'PLAN-V2.md', 'PLAN-V3.md', 'PLAN-CLOSE.md'])
    for name in ['AGENTS.md', 'CLAUDE.md', 'PROJECT.md', 'README.md', 'TECH-NOTES.md']:
        paths.add(ROOT.parent / name)
    paths.add(ROOT / 'data/qa/stretch.json')
    return sorted(paths)


def snapshot():
    path = HERE / 'protected.json'
    if path.exists():
        raise RuntimeError('A protected snapshot already exists; verify it, never replace it')
    rows = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else '../' + p.name: digest(p)
            for p in protected_files()}
    write_json(path, rows)
    return len(rows)


def verify_protected():
    expected = json.loads((HERE / 'protected.json').read_text())
    failures = [name for name, value in expected.items()
                if not (ROOT / name).is_file() or digest(ROOT / name) != value]
    current = {str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else '../' + p.name
               for p in protected_files()}
    failures += sorted(current - set(expected))
    if failures:
        raise RuntimeError('Protected files changed or added: ' + ', '.join(failures))
    return len(expected)
