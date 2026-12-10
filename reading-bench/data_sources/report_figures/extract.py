"""Extract ASE 2024128 figure rasters without the page's vector overlays."""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import geopandas as gpd
import numpy as np
import pymupdf
from osgeo import gdal, osr
from PIL import Image, ImageDraw
from scipy.ndimage import affine_transform, binary_erosion, gaussian_filter
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from skimage.feature import match_template
from skimage.registration import phase_cross_correlation

from readbench.geo import configure_local_proj

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT.parent / "archive/discussions-2026-10-05/sources/shared-files/Report/200043 Whitehawk Camp UAV Multispectral Survey & Figs v2reduced.pdf"
DATA = Path("/Users/jiajiezhang/Data/parallel-worlds")
OUT = DATA / "report_figures"
QA = ROOT / "data/qa/report_figures"
MANIFEST = Path(__file__).with_name("manifest.json")
PRODUCT = DATA / "Shared_Data_ReadingBench_v2/Veg_indices"
KEY = DATA / "Shared_Data/Interpretation/Features_Pre_ex_poly.shp"
REFS = {
    "rgb_dec": DATA / "derived/dec_rgb_8bit.vrt",
    "rgb_apr": DATA / "Shared_Data/Veg_indices/RGB/April ortho RGB clipped.tif",
    "nir_dec": PRODUCT / "December/D14-NIR-Grey.tif",
    "nir_apr": PRODUCT / "April/A12-NIR-Grey.tif",
    "arvi_apr": PRODUCT / "April/A17-ARVI grey.tif",
    "ndre_apr": PRODUCT / "April/A7-NDRE-Grey.tif",
    "ndre_dec": PRODUCT / "December/D9-NDRE-Grey.tif",
}
EXPECTED_SHIFT = {"nir_dec": (0, 0), "nir_apr": (1.998, -0.648), "arvi_apr": (2.015, -0.588),
                  "ndre_apr": (1.997, -0.612)}
IDS = {
    22: ("rgb_dec", "rgb_apr", "nir_dec", "nir_apr", "ndvi_dec", "ndvi_apr"),
    23: ("gndvi_dec", "gndvi_apr", "osavi_dec", "osavi_apr", "arvi_dec", "arvi_apr"),
    24: ("re_dec", "re_apr", "ndre_dec", "ndre_apr", "bgndre_dec", "bgndre_apr"),
}
gdal.UseExceptions()
configure_local_proj()


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def pixels_sha(arr):
    return hashlib.sha256(arr.tobytes()).hexdigest()


@dataclass
class Placement:
    page: int
    key: str
    role: str
    rgb: np.ndarray
    alpha: np.ndarray
    unit_to_page: np.ndarray
    xref: int
    smask: int
    bbox: tuple

    @property
    def page_matrix(self):
        """Corner pixel x,y to page x,y."""
        h, w = self.alpha.shape
        return self.unit_to_page @ np.diag([1 / w, 1 / h, 1])

    def evidence(self):
        return dict(page=self.page, page_index=self.page - 1, panel=self.key, role=self.role,
                    xref=self.xref, smask=self.smask, bbox=self.bbox,
                    transform=self.unit_to_page.tolist(), width=self.alpha.shape[1],
                    height=self.alpha.shape[0], rgb_sha256=pixels_sha(self.rgb),
                    mask_sha256=pixels_sha(self.alpha), valid_fraction=float(np.mean(self.alpha > 0)))

    def save(self, raw):
        stem = f"p{self.page}_{self.key}_{self.role}"
        Image.fromarray(self.rgb).save(raw / f"{stem}.png")
        Image.fromarray(self.alpha).save(raw / f"{stem}_mask.png")


def load_placements(doc):
    cache = {}
    panels = {}
    all_placements = []
    for num in range(20, 25):
        page = doc[num - 1]
        xrefs = {row[0]: row[1] for row in page.get_images()}
        groups = {}
        for info in page.get_image_info(xrefs=True):
            xref = info["xref"]
            if not xref or xref not in xrefs:
                raise ValueError(f"Unresolved raster placement p{num}: {info}")
            smask = xrefs[xref]
            if xref not in cache:
                pix = pymupdf.Pixmap(doc, xref)
                if pix.colorspace.n != 3:
                    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
                rgb = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3]
                if smask:
                    pix = pymupdf.Pixmap(doc, smask)
                    alpha = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., 0]
                else:
                    alpha = np.full(rgb.shape[:2], 255, dtype=np.uint8)
                cache[xref] = (rgb, alpha)
            a, b, c, d, x, y = info["transform"]
            if info["width"] < 100:
                key = "legend"
            elif num <= 21:
                key = "c1" if x < 300 else "c2"
            else:
                col = 1 if x < 300 else 2
                row = 1 if y < 200 else 2 if y < 600 else 3
                key = f"r{row}c{col}"
            rgb, alpha = cache[xref]
            p = Placement(num, key, "", rgb, alpha, np.array([[a,c,x], [b,d,y], [0,0,1.]]),
                          xref, smask, info["bbox"])
            groups.setdefault(key, []).append(p)
            all_placements.append(p)
        for key, placements in groups.items():
            if key == "legend":
                assert len(placements) == 1
                placements[0].role = "legend"
                continue
            large = sorted(placements, key=lambda p: np.count_nonzero(p.alpha), reverse=True)
            if num == 20:
                assert len(large) == 3
                overlay, = [p for p in large if np.mean(np.ptp(p.rgb[::10,::10], axis=2) > 3) > .1]
                overlay.role = "overlay"
                large = [p for p in large if p is not overlay]
            large[0].role = "base"
            if len(large) == 2:
                large[1].role = "strip"
            else:
                assert len(large) == 1
            panels[num, key] = {p.role: p for p in placements}
    return panels, all_placements


def on_base_grid(base, other):
    if np.array_equal(base.page_matrix, other.page_matrix):
        return other.rgb, other.alpha
    mapping = np.linalg.solve(other.page_matrix, base.page_matrix)
    # GDAL-style corner x/y to SciPy centre y/x.
    offset = mapping[:2, :2] @ np.full(2, .5) + mapping[:2, 2] - .5
    matrix = mapping[:2, :2][::-1, ::-1]
    shape = base.alpha.shape
    def resample(array, order):
        return affine_transform(array, matrix, offset[::-1], output_shape=shape, order=order)
    return (np.stack([resample(other.rgb[..., i], 1) for i in range(3)], axis=2),
            resample(other.alpha, 0))


def composite(panel):
    base = panel["base"]
    rgb, alpha = base.rgb.copy(), base.alpha.copy()
    if "strip" in panel:
        strip, strip_alpha = on_base_grid(base, panel["strip"])
        rgb[strip_alpha > 0] = strip[strip_alpha > 0]
        alpha = np.maximum(alpha, strip_alpha)
    rgb[alpha == 0] = 0
    return rgb, alpha


def crosses(page, base):
    """Centres of the solid black 17 pt horizontal grid ticks inside this panel."""
    pts = []
    rect = pymupdf.Rect(base.bbox)
    for p in page.get_drawings():
        if (p["type"] != "s" or p["color"] != (0., 0., 0.) or p["dashes"] != "[] 0"
                or abs(p["width"] - .8504) > .015 or len(p["items"]) != 1):
            continue
        r = p["rect"]
        if abs(r.width - 17.0079) < .025 and r.height < .001 and rect.contains(r):
            pts.append(((r.x0 + r.x1) / 2, r.y0, 1))
    pts.sort(key=lambda v: (v[1], v[0]))
    assert len(pts) == (2 if base.page <= 21 else 4), (base.page, base.key, pts)
    return (np.linalg.solve(base.page_matrix, np.asarray(pts).T).T)[:, :2]


def grid_guess(base, grid):
    # Visually transcribed labels: E 533000 (left cross), E 533200 (right),
    # N 104800 (upper cross), N 104600 (lower). Figure 4 has only the west column.
    north_spacing = grid[-1, 1] - grid[0, 1]
    px = 200 / north_spacing
    return np.array([[px, 0, 533000 - px * grid[0, 0]],
                     [0, -px, 104800 + px * grid[0, 1]], [0, 0, 1.]])


def project(path, grid, shape):
    """Reproject a survey product to a north-up BNG grid, without shift_m."""
    h, w = shape
    px = grid[0, 0]
    east, north = grid[:2, 2]
    ds = gdal.Warp("", str(path), format="MEM", dstSRS="EPSG:27700",
                   outputBounds=(east, north-h*px, east+w*px, north), width=w, height=h,
                   resampleAlg="average", dstAlpha=True)
    rgb = np.moveaxis(ds.ReadAsArray()[:3], 0, -1)
    return rgb, ds.GetRasterBand(ds.RasterCount).ReadAsArray() > 0


def luminance(rgb):
    return (rgb[..., 0].astype(np.float32)*.299 + rgb[..., 1]*.587 + rgb[..., 2]*.114).astype(np.float32)


def edges(rgb):
    grey = gaussian_filter(luminance(rgb), .9)
    gy, gx = np.gradient(grey)
    return np.hypot(gx, gy)


def subpixel(a, y, x):
    if y in (0,a.shape[0]-1) or x in (0,a.shape[1]-1):
        return np.zeros(2)
    def vertex(m, z, p):
        div = m - 2*z + p
        return np.clip((m-p)/(2*div), -.5, .5) if div < -1e-7 else 0
    return np.array([vertex(a[y,x-1], a[y,x], a[y,x+1]), vertex(a[y-1,x], a[y,x], a[y+1,x])])


def observations(moving, reference, *, content=False):
    """Select texture-rich, non-overlapping blocks by fixed site sectors.

    For content shifts, use edge images and a narrow search in each sector.
    Survey comparisons use the same-season image or display product.
    """
    m_rgb, m_alpha = moving
    r_rgb, r_alpha = reference
    ma, ra = m_alpha > 0, r_alpha > 0
    mm, rr = edges(m_rgb), edges(r_rgb)
    h, w = ma.shape
    ny, nx = (9, 9) if h > 2000 else (8, 8)
    search = 16 if h < 2000 else 26
    radius = min(h // ny, w // nx) // 2 - search - 6
    out = []
    for iy in range(ny):
        for ix in range(nx):
            y0, y1 = iy*h//ny, (iy+1)*h//ny
            x0, x1 = ix*w//nx, (ix+1)*w//nx
            candidates = []
            for yo in (0, -5, 5):
                for xo in (0, -5, 5):
                    x, y = (x0+x1)//2+xo, (y0+y1)//2+yo
                    # Keep all correlation support inside the sector.
                    pad = radius + search
                    if not (x0 <= x-pad and x+pad <= x1 and y0 <= y-pad and y+pad <= y1):
                        continue
                    small = np.s_[y-radius:y+radius, x-radius:x+radius]
                    big = np.s_[y-pad:y+pad, x-pad:x+pad]
                    if np.mean(ma[small]) < 1 or np.mean(ra[big]) < .999:
                        continue
                    candidates.append((float(mm[small].std()), x, y, small, big))
            if not candidates:
                continue
            sd, x, y, small, big = max(candidates, key=lambda t: t[0])
            if sd < .75:
                continue
            corr = match_template(rr[big], mm[small])
            j, i = np.unravel_index(np.argmax(corr), corr.shape)
            peak = float(corr[j,i])
            if peak < (.23 if content else .28) or i in (0,corr.shape[1]-1) or j in (0,corr.shape[0]-1):
                continue
            delta = np.array([i-search, j-search])
            if content:
                # Coarse template peak limits the search. Estimate the remaining
                # subpixel shift by phase correlation on Hann-tapered gradient blocks.
                shift_x, shift_y = delta
                a = mm[small]
                b = rr[y+shift_y-radius:y+shift_y+radius, x+shift_x-radius:x+shift_x+radius]
                win = np.hanning(2*radius)
                win = win[:,None]*win[None,:]
                refined, _, _ = phase_cross_correlation((b-b.mean())*win, (a-a.mean())*win,
                                                        upsample_factor=20)
                if np.linalg.norm(refined) > 2.5:
                    continue
                delta = delta + refined[::-1]
            else:
                delta = delta + subpixel(corr,j,i)
            out.append(dict(pixel=[x,y], delta_px=delta.tolist(), peak=peak,
                            sector=[iy,ix], holdout=(iy+ix)%2 == 1))
    return out


def transform_points(matrix, xy):
    return np.asarray(xy) @ matrix[:2,:2].T + matrix[:2,2]


def similarity(src, dst, allow_reflection=False):
    """Least squares scaled orthogonal transform of Nx2 points."""
    src_mean, dst_mean = np.mean(src, axis=0), np.mean(dst, axis=0)
    x, y = src-src_mean, dst-dst_mean
    u, s, vt = np.linalg.svd(x.T @ y)
    correction = np.eye(2)
    if not allow_reflection and np.linalg.det(u @ vt) < 0:
        correction[1,1] = -1
    r = (u @ correction @ vt).T
    a = r * (s * correction.diagonal()).sum() / np.square(x).sum()
    result = np.eye(3)
    result[:2,:2] = a
    result[:2,2] = dst_mean - a @ src_mean
    return result


def registration(rows, guess):
    training = [r for r in rows if not r["holdout"]]
    if len(training) < 4:
        return None
    x = np.array([r["pixel"] for r in training])
    delta = np.array([r["delta_px"] for r in training])
    centre = np.median(delta, axis=0)
    initial = np.linalg.norm(delta-centre, axis=1) < 3
    if initial.sum() < 4:
        return None
    fit = similarity(x[initial], (x+delta)[initial])
    # Repeat the fit once after removing false matches from the training blocks.
    clean = np.linalg.norm(transform_points(fit, x)-x-delta, axis=1) < 1.5
    if clean.sum() >= 4:
        fit = similarity(x[clean], (x+delta)[clean])
    return guess @ fit


def residuals(rows, guess, matrix):
    if matrix is None:
        return dict(n=0, rms_px=None, max_px=None, passed=False, blocks=[])
    blocks = []
    for row in rows:
        if not row["holdout"]:
            continue
        xy = np.array(row["pixel"])
        prediction = transform_points(np.linalg.solve(guess, matrix), xy)
        error = xy + row["delta_px"] - prediction
        blocks.append({**row, "residual_px": error.tolist(), "magnitude_px": float(np.linalg.norm(error))})
    mags = np.array([b["magnitude_px"] for b in blocks])
    rms = float(np.sqrt(np.mean(mags*mags))) if mags.size else None
    maximum = float(mags.max()) if mags.size else None
    return dict(n=len(blocks), rms_px=rms, max_px=maximum,
                passed=bool(len(blocks) >= 9 and rms <= 1 and maximum <= 2), blocks=blocks)


def compare_frames(a,b,shape):
    h,w = shape
    corners = np.array([[0,0], [w,0], [0,h], [w,h]])
    return float(np.max(np.linalg.norm(transform_points(a, corners)-transform_points(b, corners), axis=1))
                 / np.linalg.norm(a[:2,0]))


def bng_correlation(moving, frame, reference, guess):
    # Compare in the figure's nominal grid: move the panel by its fitted affine.
    rgb, alpha = moving
    inverse = np.linalg.solve(frame, guess)
    offset = inverse[:2,:2] @ np.full(2,.5) + inverse[:2,2] - .5
    a = affine_transform(luminance(rgb), inverse[:2,:2][::-1,::-1], offset[::-1],
                         output_shape=alpha.shape, order=1)
    valid = affine_transform((alpha>0).astype(np.uint8), inverse[:2,:2][::-1,::-1], offset[::-1],
                             output_shape=alpha.shape, order=0) > 0
    other, other_alpha = reference
    return correlation(a, luminance(other), valid & (other_alpha>0))


def correlation(a,b,valid):
    valid = binary_erosion(valid, iterations=8)
    if valid.sum() < 100:
        return None
    smooth_a = gaussian_filter(a,2)[valid]
    smooth_b = gaussian_filter(b,2)[valid]
    return float(np.corrcoef(smooth_a,smooth_b)[0,1])


def gdal_frame(m):
    return (m[0,2], m[0,0], m[0,1], m[1,2], m[1,0], m[1,1])


def memory_raster(rgb, alpha, matrix):
    h,w = alpha.shape
    ds = gdal.GetDriverByName("MEM").Create("",w,h,4,gdal.GDT_Byte)
    ref = osr.SpatialReference()
    ref.ImportFromEPSG(27700)
    ds.SetSpatialRef(ref)
    ds.SetGeoTransform(gdal_frame(matrix))
    for i, values in enumerate([*np.moveaxis(rgb,-1,0), alpha]):
        band = ds.GetRasterBand(i+1)
        band.SetColorInterpretation((gdal.GCI_RedBand,gdal.GCI_GreenBand,gdal.GCI_BlueBand,gdal.GCI_AlphaBand)[i])
        band.WriteArray(values)
    return ds


def grey_fraction(rgb, alpha):
    return float(np.mean(np.ptp(rgb, axis=2)[alpha>0] <= 3))


def polygon_points(path):
    """One closed path made of straight segments; ignore text/stroke outlines."""
    if not path["items"] or not all(it[0] == "l" for it in path["items"]):
        return None
    pts = [(path["items"][0][1].x,path["items"][0][1].y)]
    for _, a,b in path["items"]:
        if np.linalg.norm(np.asarray(pts[-1])-np.asarray(a)) > .02:
            return None
        pts.append((b.x,b.y))
    return np.array(pts) if len(pts)>=4 else None


def check_boundaries(doc, panels, frames):
    from scipy.optimize import linear_sum_assignment
    result = {}
    features = gpd.read_file(KEY).to_crs(27700)
    targets = {20:{"c2":[1,2,3]},22:{"r3c1":[4]},23:{"r3c2":[5]},24:{"r1c1":[6,7],"r2c2":[8],"r3c1":[9,10]}}
    for page, selections in targets.items():
        checks = []
        drawings = doc[page-1].get_drawings()
        for key, ids in selections.items():
            m = frames.get((page,key))
            if m is None:
                continue
            base = panels[page,key]["base"]
            rect = pymupdf.Rect(base.bbox)
            outlines = []
            for p in drawings:
                if not rect.contains(p["rect"]):
                    continue
                color, fill = p["color"], p["fill"]
                if page == 20:
                    if not fill or not np.allclose(fill, [.259,.812,.804], atol=.002):
                        continue
                elif (not color or not np.allclose(color,[.137,.165,1],atol=.002)
                      or (page==22 and abs(p["width"]-.8504)>.01)
                      or (page>22 and abs(p["width"]-.1417)>.01)):
                    continue
                if (pts:=polygon_points(p)) is not None:
                    outlines.append(LineString(transform_points(m @ np.linalg.inv(base.page_matrix), pts)))
            polys = list(features.loc[features.Ctx_id.astype(int).isin(ids), "geometry"])
            if not outlines or len(outlines) != len(polys):
                checks.append(dict(panel=key,status="not performed",reason="Could not separate every outline reliably",
                                   expected=len(polys),found=len(outlines)))
                continue
            def pts_on(g):
                return np.array([(p.x,p.y) for p in (g.interpolate(s) for s in np.linspace(0,g.length,
                                      max(8,int(g.length/.3))))])
            pairs = np.array([[o.centroid.distance(p.centroid) for p in polys] for o in outlines])
            i,j = linear_sum_assignment(pairs)
            distances = []
            for a,b in zip(i,j):
                x,y = pts_on(outlines[a]),pts_on(polys[b].boundary)
                distances.append(float((cKDTree(x).query(y)[0].mean()+cKDTree(y).query(x)[0].mean())/2))
            checks.append(dict(panel=key,status="performed",distances_m=distances,
                               mean_boundary_m=float(np.mean(distances))))
        means = [c["mean_boundary_m"] for c in checks if c["status"]=="performed"]
        result[str(page)] = dict(checks=checks, status="performed" if means else "not performed",
                                passed=all(d<=3 for d in means))
    return result


def iou(a,b):
    a,b = a>0,b>0
    return float(np.count_nonzero(a&b) / np.count_nonzero(a|b))


def save_preview(path, rgb, alpha=None, size=(620,680)):
    image = Image.fromarray(rgb)
    if alpha is not None:
        image.putalpha(Image.fromarray(alpha))
    image.thumbnail(size)
    image.save(path)


def qa_residual_plot(name, rgb, evidence):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    h,w = rgb.shape[:2]
    fig,ax = plt.subplots(figsize=(6,6), constrained_layout=True)
    ax.imshow(rgb, extent=(0,w,h,0))
    blocks = evidence["blocks"]
    if blocks:
        xy = np.array([b["pixel"] for b in blocks])
        d = np.array([b["residual_px"] for b in blocks])
        ax.scatter(*xy.T,s=10,c="red")
        ax.quiver(*xy.T,*(d*65).T,angles="xy",scale_units="xy",scale=1,color="red")
    ax.set_title(f"{name}: independent blocks; arrows ×65")
    ax.set_xlabel("Panel x (pixels)")
    ax.set_ylabel("Panel y (pixels)")
    fig.savefig(QA / f"{name}_residuals.png",dpi=130)
    plt.close(fig)


def analyse(doc):
    panels, placements = load_placements(doc)
    images = {tag: composite(panel) for tag,panel in panels.items()}
    grids = {tag: crosses(doc[tag[0]-1], panel["base"])
             for tag,panel in panels.items() if tag[0]>20}
    guesses = {tag: grid_guess(panels[tag]["base"], grid) for tag,grid in grids.items()}
    reg = {}
    reference_images = {}
    frames = {}
    def fit(tag,ref):
        key = f"p{tag[0]}_{tag[1]}_{ref}"
        guess = guesses[tag]
        moving = images[tag]
        ref_array = project(REFS[ref],guess,moving[1].shape)
        reference_images[ref] = ref_array
        rows = observations(moving,ref_array)
        matrix = registration(rows,guess)
        validation = residuals(rows,guess,matrix)
        reg[key] = dict(page=tag[0],panel=tag[1],reference=ref,source=str(REFS[ref]),
                        initial_bng=guess.tolist(),fitted_bng=None if matrix is None else matrix.tolist(),
                        independent=validation, fit_blocks=[r for r in rows if not r["holdout"]])
        return key, matrix if validation["passed"] else None

    rgb_tags = {"dec":(22,"r1c1"), "apr":(22,"r1c2")}
    big_tags = {"dec":(21,"c1"), "apr":(21,"c2")}
    rgb_fits = {m:fit(tag,"rgb_"+m) for m,tag in rgb_tags.items()}
    big_fits = {m:fit(tag,"rgb_"+m) for m,tag in big_tags.items()}
    same_layer = {"nir_dec":(22,"r2c1"),"nir_apr":(22,"r2c2"),"arvi_apr":(23,"r3c2"),"ndre_apr":(24,"r2c2")}
    # Keep the original April and December panel reference samples: the
    # larger Figure 4 uses a different grid despite having the same source.
    rgb_references = {m:project(REFS["rgb_"+m],guesses[tag],images[tag][1].shape)
                      for m,tag in rgb_tags.items()}
    direct = {layer:fit(tag,layer) for layer,tag in same_layer.items()}
    month_frames = {m:pair[1] for m,pair in rgb_fits.items()}
    difference = None
    if all(x is not None for x in month_frames.values()):
        a,b = month_frames.values()
        difference = compare_frames(a,b,images[22,"r1c1"][1].shape)
        if difference <= 1:
            month_frames = {m:(a+b)/2 for m in month_frames}
    for m,tag in rgb_tags.items():
        name,_ = rgb_fits[m]
        reg[name]["used_frame_validation"] = residuals(
            reg[name]["independent"]["blocks"], guesses[tag], month_frames[m])
    base_dem = panels[20,"c2"]["base"]
    # Both columns have the same pixel-to-frame mapping; compare in intrinsic
    # coordinates, ignoring the translation between columns on the page.
    dem_ious = {m:iou(base_dem.alpha,panels[tag]["base"].alpha) for m,tag in big_tags.items()}
    best_dem = max(dem_ious, key=dem_ious.get)
    a,b = (pair[1] for pair in big_fits.values())
    big_difference = None if a is None or b is None else compare_frames(a,b,base_dem.alpha.shape)
    dem_frame = big_fits[best_dem][1]
    if dem_frame is not None:
        frames[20,"c1"] = frames[20,"c2"] = dem_frame
    for m,tag in big_tags.items():
        if big_fits[m][1] is not None:
            frames[tag] = big_fits[m][1]

    ids = {}
    for page, layers in IDS.items():
        for i,layer in enumerate(layers):
            ids[layer] = (page, f"r{i//2+1}c{i%2+1}")
    rgb_pair_shapes = {m:panels[tag]["base"] for m,tag in rgb_tags.items()}
    framework = {}
    for layer,tag in ids.items():
        m = layer.rsplit("_",1)[1]
        base = panels[tag]["base"]
        ref_tag = rgb_tags[m]
        grid_dist = float(np.max(np.linalg.norm(grids[tag]-grids[ref_tag],axis=1)))
        mask = base.alpha
        refmask = rgb_pair_shapes[m].alpha
        framework[layer] = dict(max_grid_delta_px=grid_dist, crosses_px=grids[tag].tolist(),
                                same_mask_sha256=pixels_sha(mask)==pixels_sha(refmask),
                                mask_iou=iou(mask,refmask),
                                mask_sha256=pixels_sha(mask), ref_mask_sha256=pixels_sha(refmask))
        if grid_dist <= 1 and month_frames[m] is not None:
            frames[tag] = month_frames[m]
        elif layer in direct and direct[layer][1] is not None and any(t is not None for t in month_frames.values()):
            frames[tag] = direct[layer][1]
    boundaries = check_boundaries(doc,panels,frames)

    # Duplicate identity: direct fits for April; framework for December.
    duplicate = images[24,"r3c1"]
    assert all(pixels_sha(a)==pixels_sha(b) for a,b in zip(images[24,"r2c1"],duplicate))
    dec_frame = frames.get((24,"r3c1"))
    identity = {"duplicated_placements":["Figure 7(c)","Figure 7(e)"],"basis":"Same decoded RGB and mask hashes",
                "known_pairs":{}, "other_december_comparisons":{}}
    for layer,tag in same_layer.items():
        _,m = direct[layer]
        if layer.endswith("_dec"):
            m = frames.get(tag)
        if m is not None:
            identity["known_pairs"][layer] = bng_correlation(images[tag],m,reference_images[layer],guesses[tag])
    limit = min(identity["known_pairs"].values()) if len(identity["known_pairs"])==4 else None
    identity["threshold"] = limit
    if dec_frame is not None:
        dup_guess = guesses[24,"r3c1"]
        for layer in ("ndre_dec","nir_dec","rgb_dec"):
            ref = project(REFS[layer],dup_guess,duplicate[1].shape)
            identity["other_december_comparisons"][layer] = bng_correlation(duplicate,dec_frame,ref,dup_guess)
        for layer,tag in ids.items():
            if layer.endswith("_dec") and tag not in ((24,"r2c1"),(24,"r3c1")):
                identity["other_december_comparisons"]["fig_"+layer] = correlation(
                    luminance(duplicate[0]),luminance(images[tag][0]),(duplicate[1]>0)&(images[tag][1]>0))
    d9 = identity["other_december_comparisons"].get("ndre_dec")
    identity["selected"] = ("ndre_dec" if d9>=limit else "bgndre_dec") if d9 is not None and limit is not None else None
    if identity["selected"] == "bgndre_dec":
        identity["all_other_december_below_threshold"] = all(
            v is not None and v < limit for v in identity["other_december_comparisons"].values())
        identity["basis"] += "; caption and ASE 2024128 §4.3.11 identify Fig. 7(e); compare all December rasters against the same-product threshold"
    else:
        identity["basis"] += "; compare D9 against the lowest same-product correlation"

    candidates = {"fig_"+k:v for k,v in ids.items()}
    candidates["fig_dem"] = (20,"c2")
    layers = {}
    px = float(np.linalg.norm(rgb_fits["dec"][1][:2,0])) if rgb_fits["dec"][1] is not None else None
    if px is None and rgb_fits["apr"][1] is not None:
        px = float(np.linalg.norm(rgb_fits["apr"][1][:2,0]))
    for lid,tag in candidates.items():
        layer = lid[4:]
        rgb,alpha = images[tag]
        rgb_layer = layer.startswith("rgb")
        m = layer.rsplit("_",1)[-1]
        page,key = tag
        e = dict(page=page, panel=key, status="pass", drop_reasons=[], shift_m=[0.,0.],
                 grey_fraction=None if rgb_layer else grey_fraction(rgb,alpha))
        layers[lid] = e
        if layer.startswith(("gndvi","osavi")):
            e["drop_reasons"].append("Excluded by design: no feature reported visible on this index")
        if not rgb_layer and e["grey_fraction"] < .995:
            e["drop_reasons"].append("Fewer than 99.5% of valid pixels satisfy RGB range ≤ 3")
        if layer in {"ndre_dec","bgndre_dec"}:
            if layer!=identity["selected"]:
                e["drop_reasons"].append("Figure 7(c) and (e) duplicate one raster; this index is unavailable")
            elif layer=="bgndre_dec":
                e["identity"]="inferred"
                if not identity["all_other_december_below_threshold"]:
                    e["drop_reasons"].append("Another December raster meets the known same-product correlation threshold")
        frame = frames.get(tag)
        if px is None or frame is None:
            e["drop_reasons"].append("No qualifying registration framework for this panel")
        if page in (20,22,23,24) and not boundaries[str(page)]["passed"]:
            e["drop_reasons"].append("Independent mean feature boundary distance exceeds 3 m on this page")
        if frame is not None and px is not None:
            e["matrix_bng"] = frame.tolist()
            e["pixel_m"] = px
            e["fit"] = (big_fits[best_dem][0] if layer=="dem" else
                        direct[layer][0] if frame is not month_frames[m] and layer in direct else rgb_fits[m][0])
            if not reg[e["fit"]]["independent"]["passed"]:
                e["drop_reasons"].append("Inherited registration did not pass independent blocks")
            if rgb_layer and not reg[e["fit"]]["used_frame_validation"]["passed"]:
                e["drop_reasons"].append("Assigned framework failed the RGB panel's independent blocks")
        if not rgb_layer and layer!="dem" and not e["drop_reasons"]:
            obs = observations(images[tag],images[rgb_tags[m]],content=True)
            if len(obs)<4:
                e["drop_reasons"].append("Fewer than four usable same-season gradient phase-correlation blocks")
            else:
                # Correlation finds the correction from moving pixels to the reference.
                shift = np.median(np.array([frame[:2,:2] @ row["delta_px"] for row in obs]),axis=0)
                d = -shift
                e["content_offset_m"] = d.tolist()
                e["phase_blocks"] = obs
                e["shift_m"] = shift.tolist() if np.linalg.norm(d)>.3 else [0.,0.]
                if layer in direct:
                    name, own = direct[layer]
                    if own is None:
                        e["drop_reasons"].append("Direct same-product fit did not pass independent blocks")
                    else:
                        centre = (np.array(alpha.shape[::-1])/2)
                        delta = transform_points(own,centre)-transform_points(frame,centre)
                        p = -np.array(EXPECTED_SHIFT[layer])
                        error = float(np.linalg.norm(delta+d-p))
                        e["consistency"] = dict(fit=name,delta_m=delta.tolist(),d_m=d.tolist(),p_m=p.tolist(),
                                                error_m=error,passed=error<=.3)
                        if error>.3:
                            e["drop_reasons"].append("Same-product consistency |Δ + d − p| exceeds 0.3 m")
        if e["drop_reasons"]:
            e["status"] = "drop"
    evidence = dict(pdf=str(PDF),pdf_sha256=digest(PDF),pages=len(doc),
                    placements=[p.evidence() for p in placements], fits=reg,
                    notes=["Placement order differs from panel order; grouped by page geometry",
                           "Each page includes an additional 33 × 292 pixel legend raster; not a map layer",
                           "Page 24 has ten distinct map raster XRefs, with the (c) pair reused in (e)"],
                    framework=dict(panel_grid_and_mask=framework,fig5_dec_apr_max_delta_px=difference,
                                   fig4_dec_apr_max_delta_px=big_difference,dem_reference_iou=dem_ious,
                                   dem_registration_month=best_dem,
                                   method="Labelled vector grid seed; gradient template matches on disjoint site sectors; "
                                          "similarity fit on alternating sectors, remaining sectors held out. "
                                          "December and April frameworks averaged if within one pixel."),
                    boundary_diagnostics=boundaries,duplicate=identity,layers=layers)
    return evidence,images,placements,panels


def write_tiff(path,rgb,alpha,matrix,px,grey):
    src = memory_raster(rgb,alpha,matrix)
    scaled = gdal.Warp("",src,format="MEM",dstSRS="EPSG:27700",xRes=px,yRes=px,
                       resampleAlg="average",srcAlpha=True,dstAlpha=True,outputType=gdal.GDT_Byte)
    rgba = scaled.ReadAsArray()
    rgb = np.moveaxis(rgba[:3],0,-1)
    alpha = rgba[3]
    rgb[alpha==0] = 0
    if grey:
        rgb[:] = rgb[:,:,:1]
    ds = memory_raster(rgb,alpha,np.array([[px,0,scaled.GetGeoTransform()[0]],
                                          [0,-px,scaled.GetGeoTransform()[3]],[0,0,1.]]))
    output = gdal.Translate(str(path),ds,format="GTiff",
                            creationOptions=["COMPRESS=DEFLATE","TILED=YES","PHOTOMETRIC=RGB","ALPHA=YES"])
    output.Close()


def qa_contacts(layers):
    from readbench.config import Layer
    from readbench.geo.render import Bounds, _warp
    bounds = json.loads((ROOT / "data/keys/v1/windows.json").read_text())
    available = {k:v for k,v in layers.items() if v["status"]=="pass"}
    for fid in (5,8):
        if isinstance(bounds,dict):
            windows=bounds["windows"]
        else:
            windows=bounds
        win = next(w for w in windows if w.get("feature")==fid)
        b = Bounds(*win["bounds_bng"])
        rows = [(k,v["path"],v["shift_m"]) for k,v in available.items()]
        rows.extend((k,str(v),EXPECTED_SHIFT.get(k,(0,0))) for k,v in REFS.items())
        sheet=Image.new("RGB",(5*220,((len(rows)+4)//5)*244),"white")
        draw=ImageDraw.Draw(sheet)
        for j,(name,path,shift) in enumerate(rows):
            layer = Layer(id=name,path=path,index="RGB",kind="rgb",month="apr",survey="QA",shift_m=shift)
            ds = _warp(layer,b,220,220)
            img = np.moveaxis(ds.ReadAsArray()[:3],0,-1)
            x,y=(j%5)*220,(j//5)*244
            sheet.paste(Image.fromarray(img),(x,y+20))
            draw.text((x+5,y+2),name,fill="black")
        sheet.save(QA / f"f{fid}_all_layers.png")


def materialize(doc, data, images, placements, out):
    for p in placements:
        p.save(out / "raw")
    for name,e in data["layers"].items():
        tag = (e["page"],e["panel"])
        rgb,alpha=images[tag]
        save_preview(QA / f"{name}_preview.png",rgb,alpha)
        if e["status"]=="pass":
            stem = "fig3_dem_hillshade" if name=="fig_dem" else f"fig{e['page']-17}_{name[4:]}"
            path = out / "geotiff" / f"{stem}.tif"
            write_tiff(path,rgb,alpha,np.asarray(e["matrix_bng"]),e["pixel_m"],e["grey_fraction"] is not None)
            e["path"]=str(path)
            e["geotiff_sha256"]=digest(path)
    for name, fit in data["fits"].items():
        qa_residual_plot(name,images[fit["page"],fit["panel"]][0],fit["independent"])
    qa_contacts(data["layers"])
    write_json(MANIFEST,data)


def dem_review(doc,data):
    from matplotlib import colormaps
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    panels,_=load_placements(doc)
    panel=panels[20,"c2"]
    colour,mask=on_base_grid(panel["base"],panel["overlay"])
    base=panel["base"]
    pixels,alpha=composite(panel)
    # The embedded viridis raster is decoded separately; 11% is a PDF
    # transparency setting and does not affect its native colour samples.
    lut=colormaps["viridis"](np.linspace(0,1,256))[:,:3]*255
    relative=cKDTree(lut).query(colour.reshape(-1,3))[1].reshape(mask.shape).astype(np.float32)
    h=gaussian_filter(relative,2)
    dy,dx=np.gradient(h)
    val=binary_erosion((mask>0)&(alpha>0),iterations=8)
    norm=np.sqrt(dx*dx+dy*dy+1)
    shaded=luminance(pixels)[val]
    azimuths=np.arange(0,360,5)
    corr=[]
    for a in np.deg2rad(azimuths):
        light=np.maximum(0,(1 - np.sin(a)*dx + np.cos(a)*dy)/(np.sqrt(2)*norm))
        corr.append(float(np.corrcoef(shaded,light[val])[0,1]))
    i=int(np.argmax(corr))
    angle=int(azimuths[i])
    best,opposite=corr[i],corr[(i+36)%72]
    lighting="north-west" if abs((angle-315+180)%360-180)<=30 and best>=.3 and best-opposite>=.1 else None
    ious=data["framework"]["dem_reference_iou"]
    m=max(ious,key=ious.get)
    if ious[m]>=.98 and abs(ious["apr"]-ious["dec"])>=.02:
        month=m
        survey={"dec":"December 2023","apr":"April 2024"}[m]
        basis="Figure 3/4 mask IoU meets both thresholds"
    else:
        month="dec"
        survey="December 2023 or April 2024 (flight not stated)"
        basis="Mask IoU not discriminating; Figure 3 title and legend do not identify a flight. Month is a technical placeholder."
    e=dict(month=month,survey=survey,lighting=lighting,month_basis=basis,mask_iou=ious,
           lighting_best_azimuth_deg=angle,lighting_best_r=best,lighting_opposite_r=opposite,
           lighting_altitude_deg=45,azimuth_deg=azimuths.tolist(),correlation=corr)
    data["dem_review"]=e
    data["layers"]["fig_dem"].update(month=month,survey=survey,lighting=lighting)
    fig,ax=plt.subplots(figsize=(7,3.8),constrained_layout=True)
    ax.plot(azimuths,corr)
    ax.scatter([angle],[best])
    ax.set(xlabel="Azimuth (degrees)",ylabel="Pearson r",title="Figure 3 hillshade compared with decoded viridis elevations")
    fig.savefig(QA / "dem_lighting_curve.png",dpi=140)
    plt.close(fig)
    write_json(QA / "dem_review.json",e)
    write_json(MANIFEST,data)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inspect",action="store_true",help="Print gates and write only preview PNGs, no raw or GeoTIFF files")
    parser.add_argument("--rgb-reviewed",action="store_true",help="Attest visually clean RGB map rasters")
    parser.add_argument("--dem-review",action="store_true",help="Run T2 on a completed T1 manifest")
    args=parser.parse_args()
    with pymupdf.open(PDF) as doc:
        if args.dem_review:
            data=json.loads(MANIFEST.read_text())
            assert data["pdf_sha256"]==digest(PDF)
            dem_review(doc,data)
            print(json.dumps(data["dem_review"],indent=2))
            return
        data,images,placements,panels=analyse(doc)
        for name,e in data["layers"].items():
            if name.startswith("fig_rgb"):
                e["rgb_review"]="No burnt-in annotations in full-panel preview" if args.rgb_reviewed else "Pending visual check"
            print(name,e["status"],e["drop_reasons"],e.get("grey_fraction"),e["shift_m"],
                  e.get("consistency",{}).get("error_m"))
        print("DEM mask IoU",data["framework"]["dem_reference_iou"])
        print("Duplicate identity",json.dumps(data["duplicate"]))
        print("Boundary diagnostics",json.dumps(data["boundary_diagnostics"]))
        if args.inspect:
            for name,e in data["layers"].items():
                rgb,alpha=images[e["page"],e["panel"]]
                save_preview(QA / f"{name}_preview.png",rgb,alpha)
            return
        if not args.rgb_reviewed and any(x["status"]=="pass" for k,x in data["layers"].items() if k.startswith("fig_rgb")):
            parser.error("Inspect the RGB previews before retaining these layers")
        materialize(doc,data,images,placements,OUT)


if __name__=="__main__":
    main()
