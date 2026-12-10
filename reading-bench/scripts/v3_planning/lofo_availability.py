"""Read-only: leave-one-feature-out example availability for v2 scored items."""
import json, collections, sys
from shapely import box
sys.path.insert(0, '.')
from readbench.config import load_site
site = load_site(); kinds = {l.id: l.kind for l in site.layers}
items = [json.loads(l) for l in open('data/items/v2/items.jsonl')]
keys = {r['item_id']: r for r in map(json.loads, open('data/keys/v2/keys.jsonl'))}
W = {w['window_id']: w for w in json.load(open('data/keys/v2/windows.json'))['windows']}
poly = {wid: box(*w['bounds_bng']) for wid, w in W.items()}
feat_items = [i for i in items if i['kind'] == 'feature']
def disjoint(a, b): return poly[a].intersection(poly[b]).area == 0
rows = []
for it in [i for i in items if i['kind'] != 'dev']:
    f = keys[it['item_id']]['feature']
    same_layer = [e for e in feat_items if e['layer_id'] == it['layer_id'] and keys[e['item_id']]['feature'] != f and disjoint(e['window_id'], it['window_id'])]
    same_kind = [e for e in feat_items if kinds[e['layer_id']] == kinds[it['layer_id']] and keys[e['item_id']]['feature'] != f and disjoint(e['window_id'], it['window_id'])]
    any_layer = [e for e in feat_items if keys[e['item_id']]['feature'] != f and disjoint(e['window_id'], it['window_id'])]
    nf = lambda xs: len({keys[e['item_id']]['feature'] for e in xs})
    rows.append((it['item_id'], it['kind'], f, it['layer_id'], kinds[it['layer_id']], nf(same_layer), nf(same_kind), nf(any_layer)))
for label, idx in (('same layer', 5), ('same kind', 6), ('any layer', 7)):
    c = collections.Counter(min(r[idx], 3) for r in rows)
    print(f"{label:10s} features available per item (capped at 3): {dict(sorted(c.items()))}")
print('items with 0 same-kind examples by feature:', collections.Counter(r[2] for r in rows if r[6] == 0))
print('items with 0 any-layer examples:', [(r[0], r[2], r[3]) for r in rows if r[7] == 0])
# which windows are disjoint from which
fw = {W[w]['feature']: w for w in W if W[w]['kind'] == 'feature'}
for f, w in sorted(fw.items()):
    print('F%-2d' % f, 'disjoint from features', [g for g, v in sorted(fw.items()) if g != f and disjoint(w, v)])
# key size and centre share of feature-item strict keys
ks = [len(keys[i['item_id']]['key_strict']) for i in feat_items]
print('strict |K| per feature item:', collections.Counter(ks))
