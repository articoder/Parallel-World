"""Recover Figure 8 vector classes and verify the lenient key geometry."""

from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pymupdf
from PIL import Image, ImageDraw
from scipy.optimize import linear_sum_assignment
from shapely import affinity, make_valid
from shapely.geometry import LineString, Polygon, box

from extract import KEY, MANIFEST, OUT, PDF, QA, REFS, polygon_points, similarity, transform_points, write_json
from readbench.config import Layer
from readbench.geo.render import Bounds, render_window

MAP = box(43.88, 43.96, 813.71, 1089.03)
LEGEND = pymupdf.Rect(668.6, 835.3, 810.5, 1085.8)
TARGETS = ("DEM", "NDVI", "ARVI", "RE", "NDRE", "BG NDRE")
INCLUDED = {"base_of_slope", "top_of_slope", "previous_excavation_feature"}
WINS = ("w_09", "w_10", "w_11", "w_13", "w_07", "w_01")
LABELS = {
    "base_of_slope": "Base of Slope",
    "top_of_slope": "Top of Slope",
    "previous_excavation_feature": "Previous excavation: Feature",
    "previous_excavation_trench": "Previous excavation: Trench",
    "curwen_projection": "Curwen projection",
    "geophysics": "Geophysics: Moderate positive anomaly",
    "rchme": "RCHME survey",
    "feature_identified": "Feature identified",
}
COLOURS = {"base_of_slope": "#ff8d38", "top_of_slope": "#36e1ff", "previous_excavation_feature": "#ff6da0"}


def parts(geom, kind):
    if geom.is_empty:
        return []
    if geom.geom_type == kind:
        return [geom]
    if hasattr(geom, "geoms"):
        return [p for g in geom.geoms for p in parts(g, kind)]
    return []


def path_lines(path):
    """Convert MuPDF drawing operators; closed rings are kept closed."""
    paths = []
    xy = []
    for op, *values in path["items"]:
        if op == "qu":
            q, = values
            vertices = [q.ul, q.ur, q.lr, q.ll, q.ul]
        elif op == "re":
            r = values[0]
            vertices = [r.tl, r.tr, r.br, r.bl, r.tl]
        elif op == "l":
            vertices = values
        elif op == "c":
            p = np.asarray([tuple(v) for v in values])
            t = np.linspace(0,1,16)[:,None]
            vertices = (1-t)**3*p[0] + 3*(1-t)**2*t*p[1] + 3*(1-t)*t*t*p[2] + t**3*p[3]
        else:
            raise ValueError(f"Unexpected PDF path operator: {op}")
        vertices = [tuple(v) for v in vertices]
        if xy and np.linalg.norm(np.asarray(xy[-1])-vertices[0]) < .002:
            xy.extend(vertices[1:])
        else:
            if len(xy)>=2:
                paths.append(xy)
            xy=vertices
    if len(xy)>=2:
        if path["closePath"] and xy[0]!=xy[-1]:
            xy.append(xy[0])
        paths.append(xy)
    return paths


def colour_eq(a,b):
    return a is not None and b is not None and np.allclose(a,b,atol=.0002,rtol=0)


def legend_styles(drawings):
    # Y bands transcribed from the labelled legend in the 300 dpi reference.
    rows = {
        **dict(zip(TARGETS, [862.26,877.85,893.44,909.03,924.62,940.22])),
        "geophysics":971.40, "base_of_slope":999.13, "top_of_slope":1014.72,
        "curwen_projection":1030.31,"previous_excavation_trench":1053.02,
        "previous_excavation_feature":1068.61,
    }
    styles={}
    for name,y in rows.items():
        candidates=[p for p in drawings if abs(p["rect"].y0-y)<.02 and
                    abs(p["rect"].x0-674.28)<.02 and abs(p["rect"].x1-694.20)<.02]
        assert candidates, name
        p=candidates[0]
        styles[name]={k:p[k] for k in ("color","width","dashes","fill","fill_opacity")}
    rchme = [p for p in drawings if 682<p["rect"].x0<692 and 959<p["rect"].y0<962 and p["type"]=="fs"]
    styles["rchme"]=[{k:p[k] for k in ("color","width","dashes","fill")} for p in rchme]
    return styles


def classify(path,styles):
    color,fill,w,dashes = path["color"],path["fill"],path["width"] or 0,path["dashes"]
    # In-map strokes are thinner than their legend swatches and the PDF
    # preserves different dash lengths. Require all three style properties.
    for name,width,pattern in (
        ("base_of_slope", .02834, "[ .1133773 .05668865 ] 0"),
        ("top_of_slope", .14172, "[ 3.3480385 3.3480385 ] 0"),
        ("curwen_projection", .14172, "[ .66960766 3.3480385 ] 0"),
        ("previous_excavation_trench", .14172, "[ .56691047 .28346727 .14172162 .28346727 ] 0"),
    ):
        if colour_eq(color,styles[name]["color"]) and abs(w-width)<.0001 and dashes==pattern:
            return name, "Polygon" if name.endswith("trench") else "LineString", None
    if colour_eq(fill,styles["previous_excavation_feature"]["fill"]) and colour_eq(color,(0,0,0)) and abs(w-.28346)<.0001 and dashes=="[] 0":
        return "previous_excavation_feature","Polygon",None
    if colour_eq(fill,styles["geophysics"]["fill"]) and path["type"]=="f":
        return "geophysics","Polygon",None
    if ((path["type"]=="s" and colour_eq(color,(0,0,0)) and abs(w-.737)<.0001 and dashes=="[] 0")
        or (path["type"]=="fs" and colour_eq(fill,(0,0,0)) and colour_eq(color,(.1372,.1372,.1372))
            and abs(w-1.304)<.002 and dashes=="[] 0")):
        return "rchme","LineString",None
    for label in TARGETS:
        if path["type"]=="f" and colour_eq(fill,styles[label]["fill"]):
            return "feature_identified","Polygon",label
    return None


def extract_paths(doc):
    paths=doc[24].get_drawings()
    styles=legend_styles(paths)
    legend_start=min(p["seqno"] for p in paths if p["type"]=="f" and p["fill"]==(1,1,1)
                     and abs(p["rect"].x0-668.67)<.05 and abs(p["rect"].y0-835.38)<.05)
    groups=defaultdict(list)
    for p in paths:
        if p["seqno"]>=legend_start:
            continue
        category=classify(p,styles)
        if not category:
            continue
        kind,geom_type,notes=category
        if kind=="feature_identified":
            # QGIS exports filled stroke outlines as additional paths. A
            # feature fill is one closed continuous contour, not a stroke mesh.
            v=polygon_points(p)
            if v is None or np.linalg.norm(v[0]-v[-1]) > .01:
                continue
            values=[v]
        else:
            values=path_lines(p)
        for xy in values:
            if geom_type=="Polygon":
                if len(xy)<3:
                    continue
                geom=make_valid(Polygon(xy))
            else:
                geom=LineString(xy)
            for clipped in parts(geom.intersection(MAP),geom_type):
                if clipped.is_empty or clipped.length==0:
                    continue
                groups[kind].append(dict(geometry=clipped, notes=notes, source_path=p["seqno"],
                                          full=MAP.covers(geom), **{"class":LABELS[kind]},
                                          included=kind in INCLUDED, source_page=25))
    return groups,styles


def fit(groups):
    # Approximate BNG seed from the labelled E 533000 / N 104800 grid cross
    # and 200 m interval. Fit uses polygon centroids, never the grid labels.
    px=200/(1032.006-465.067)
    guess=np.array([[px,0,533000-px*376.146],[0,-px,104800+px*465.067],[0,0,1]])
    polygons=gpd.read_file(KEY).to_crs(27700)
    pts_page,pts_bng,labels=[],[],[]
    for label in TARGETS:
        source=[r for r in groups["feature_identified"] if r["notes"]==label and r["full"]]
        target=polygons.loc[polygons.Notes==label]
        if not source or target.empty:
            continue
        a=np.array([(r["geometry"].centroid.x,r["geometry"].centroid.y) for r in source])
        b=np.array([(p.x,p.y) for p in target.centroid])
        distances=np.linalg.norm(transform_points(guess,a)[:,None,:]-b[None,:,:],axis=-1)
        rows,cols=linear_sum_assignment(distances)
        for i,j in zip(rows,cols):
            if distances[i,j]>10:
                continue
            pts_page.append(a[i]); pts_bng.append(b[j])
            labels.append((label,int(target.iloc[j].Ctx_id),source[i]["source_path"]))
    if len(pts_bng)<8:
        return None,dict(n=len(pts_bng),passed=False,reason="Could not match enough complete feature polygons")
    m=similarity(np.asarray(pts_page),np.asarray(pts_bng),allow_reflection=True)
    errors=np.linalg.norm(transform_points(m,pts_page)-pts_bng,axis=1)
    return m,dict(n=len(errors),mean_m=float(errors.mean()),max_m=float(errors.max()),
                  passed=bool(errors.mean()<=1 and errors.max()<=2),matrix_bng=m.tolist(),
                  pairs=[dict(notes=l,feature=f,source_path=s,error_m=float(d)) for (l,f,s),d in zip(labels,errors)])


def to_bng(groups,matrix):
    a,b,c,d=matrix[:2,:2].ravel()
    x,y=matrix[:2,2]
    result={}
    for name,rows in groups.items():
        result[name]=gpd.GeoDataFrame([{**r,"geometry":affinity.affine_transform(r["geometry"],[a,b,c,d,x,y])}
                                       for r in rows],crs="EPSG:27700").drop(columns="full")
    return result


def contact_sheet(gdf,manifest):
    from shapely.geometry import box
    windows={w["window_id"]:w for w in json.loads((QA.parent.parent/"keys/v1/windows.json").read_text())["windows"]}
    layers=[Layer(id="apr_rgb",kind="rgb",index="RGB",month="apr",survey="April 2024",path=REFS["rgb_apr"])]
    dem=manifest["layers"]["fig_dem"]
    if dem["status"]=="pass":
        layers.append(Layer(id="fig_dem",kind="rgb",index="DEM",month="dec",survey=dem["survey"],path=Path(dem["path"])))
    px=360
    sheet=Image.new("RGB",(px*2*len(layers),(px+22)*len(WINS)),"white")
    draw=ImageDraw.Draw(sheet)
    for row,wid in enumerate(WINS):
        w=windows[wid]
        b=Bounds(*w["bounds_bng"])
        area=box(*b.as_tuple())
        def xy(coords):
            return [((x-b.xmin)*px/b.width,(b.ymax-y)*px/b.height) for x,y in coords]
        y=row*(px+22)
        for col,layer in enumerate(layers):
            im=Image.fromarray(render_window(layer,b,px).rgb)
            overlay=im.copy()
            layer_draw=ImageDraw.Draw(overlay)
            for name in sorted(INCLUDED):
                for geom in gdf[name].geometry:
                    clipped=geom.intersection(area)
                    for p in parts(clipped,"LineString"):
                        layer_draw.line(xy(p.coords),fill=COLOURS[name],width=2)
                    for p in parts(clipped,"Polygon"):
                        layer_draw.line(xy(p.exterior.coords),fill=COLOURS[name],width=2)
            scale=3*px/b.width
            layer_draw.line([(12,px-12),(12+scale,px-12)],fill="white",width=2)
            layer_draw.text((15+scale,px-18),"3 m",fill="white")
            x=px*col*2
            sheet.paste(im,(x,y+22))
            sheet.paste(overlay,(x+px,y+22))
            draw.text((x+6,y+4),f"{wid} / {layer.id}",fill="black")
            draw.text((x+px+6,y+4),"Top (cyan), base (orange), excavation (pink)",fill="black")
    sheet.save(QA/"known_features_contact.png")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--visual-pass",action="store_true",help="Record that the overlay meets the 3 m visual check and write both GeoPackages")
    p.add_argument("--visual-fail",help="Record a failed visual check and its reason without creating a lenient key")
    args=p.parse_args()
    manifest=json.loads(MANIFEST.read_text())
    with pymupdf.open(PDF) as doc:
        groups,styles=extract_paths(doc)
    m,e=fit(groups)
    e["legend_styles"]=styles
    e["legend_note"]="Figure 8 labels its blue swatch NDVI, not NIR; consistent with Features_Pre_ex_poly Notes."
    print({k:len(v) for k,v in groups.items()})
    print({k:v for k,v in e.items() if k not in ("pairs","legend_styles")})
    if not e["passed"]:
        e.update(status="宽松键未通过",reason="Figure 8 polygon centroid registration did not meet the thresholds")
    else:
        gdf=to_bng(groups,m)
        assert INCLUDED <= gdf.keys(), "An included class was not recovered"
        if args.visual_fail:
            e.update(status="宽松键未通过",reason=args.visual_fail)
        elif args.visual_pass:
            import pandas as pd
            all_path=OUT/"vectors/known_features_all.gpkg"
            lenient_path=OUT/"vectors/known_features_lenient.gpkg"
            for label,frame in sorted(gdf.items()):
                frame.to_file(all_path,layer=label,driver="GPKG",index=False)
            lenient=gpd.GeoDataFrame(pd.concat([gdf[k] for k in sorted(INCLUDED)],ignore_index=True),crs=27700)
            lenient.to_file(lenient_path,layer="known_features_lenient",driver="GPKG",index=False)
            for name,frame in gdf.items():
                again=gpd.read_file(all_path,layer=name)
                assert len(again)==len(frame) and again.crs.to_epsg()==27700
            again=gpd.read_file(lenient_path)
            assert len(again)==len(lenient) and again.crs.to_epsg()==27700 and again.included.all()
            assert set(again["class"])=={LABELS[k] for k in INCLUDED}
            e.update(status="pass",visual_check="Apr RGB and Figure 3 overlays in six windows; no systematic shift over 3 m",
                     counts={k:len(frame) for k,frame in gdf.items()},all_path=str(all_path),lenient_path=str(lenient_path))
        else:
            contact_sheet(gdf,manifest)
            e["status"]="visual review pending"
    if e["status"]!="visual review pending":
        manifest["known_features"]=e
        write_json(MANIFEST,manifest)
    write_json(QA/"known_features_check.json",e)


if __name__=="__main__":
    main()
