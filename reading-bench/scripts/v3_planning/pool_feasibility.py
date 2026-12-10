"""Read-only feasibility check for a tuning pool outside the v2 test windows."""
import json, math, sys
import numpy as np, shapely
from shapely import box, union_all
sys.path.insert(0, '.')
from readbench.config import load_site, load_protocol, load_sets
from readbench.items import layer_bounds
from readbench.geo.features import load_feature_geoms
from readbench.geo.keys import load_known_features, overlap_fractions
from readbench.geo.render import Bounds, coverage_grid

site, protocol = load_site(), load_protocol()
layers = {l.id: l for l in site.layers}
v2_layers = [layers[i] for i in load_sets()['v2'].layers]
geoms = load_feature_geoms(site.features_path)
test = union_all(list(geoms.values()))
known = load_known_features(site.known_features_paths, protocol.keys.lenient_line_buffer_m)
W = json.load(open('data/keys/v2/windows.json'))['windows']
scored_windows = [box(*w['bounds_bng']) for w in W if w['kind'] in ('feature', 'background')]
dev_windows = [box(*w['bounds_bng']) for w in W if w['kind'] == 'dev']
fp = [layer_bounds(l) for l in v2_layers]
sb = Bounds(min(b.xmin for b in fp), min(b.ymin for b in fp), max(b.xmax for b in fp), max(b.ymax for b in fp))
grids = {l.id: coverage_grid(l, sb) for l in v2_layers}
print('site bounds', [round(v) for v in sb.as_tuple()])

def run(size, buffer_m, min_frac, kmax, step=2.0, avoid_dev=False):
    xs = np.arange(math.ceil(sb.xmin/step)*step, sb.xmax-size+1e-8, step)
    ys = np.arange(math.ceil(sb.ymin/step)*step, sb.ymax-size+1e-8, step)
    xx, yy = [a.ravel() for a in np.meshgrid(xs, ys)]
    rect = shapely.box(xx, yy, xx+size, yy+size)
    excl = union_all(scored_windows + (dev_windows if avoid_dev else []))
    ok = ~shapely.intersects(rect, excl) | (shapely.area(shapely.intersection(rect, excl)) == 0)
    ok &= ~shapely.dwithin(rect, test, buffer_m)
    ok &= shapely.intersects(rect, known)
    cands = []
    for x, y in zip(xx[ok], yy[ok]):
        b = Bounds(float(x), float(y), float(x+size), float(y+size))
        cov = [lid for lid, g in grids.items() if g.fraction(b) >= protocol.render.min_valid_frac]
        if not cov:
            continue
        fr = overlap_fractions(b, known)
        k = [c for c, f in fr.items() if f >= min_frac]
        if 1 <= len(k) <= kmax:
            cands.append((b, cov, k))
    # greedy non-overlapping selection, prefer windows covering more layers
    rng = np.random.default_rng(20261104)
    order = sorted(range(len(cands)), key=lambda i: (-len(cands[i][1]), rng.random()))
    chosen = []
    for i in order:
        p = box(*cands[i][0].as_tuple())
        if all(p.intersection(box(*c[0].as_tuple())).area == 0 for c in chosen):
            chosen.append(cands[i])
    return len(cands), chosen

for size in (60.0, 45.0, 30.0):
    for buffer_m in (10.0, 5.0):
        for min_frac, kmax in ((0.005, 8), (0.005, 16), (0.05, 8)):
            n, chosen = run(size, buffer_m, min_frac, kmax)
            nk = [len(c[2]) for c in chosen]
            centre = sum(sum(cell in ('B2','C2','B3','C3') for cell in c[2]) for c in chosen)
            print(f"size={size:4.0f} buf={buffer_m:3.0f} minfrac={min_frac:.3f} kmax={kmax:2d}: candidates={n:5d} windows={len(chosen):2d} |K|={nk} centre_share={centre/max(1,sum(nk)):.2f} layers/window={[len(c[1]) for c in chosen]}")
            if size == 60.0 and buffer_m == 10.0 and min_frac == 0.005 and kmax == 16:
                for b, cov, k in chosen:
                    print('   ', [round(v) for v in b.as_tuple()], len(cov), sorted(set(cov) & {'apr_rgb','fig_dem','fig_rgb_apr','ndre_apr'}), k)
