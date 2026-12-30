"""Downloads the public map data that tools/paris/bake.py turns into the game's Paris.

    python tools/paris/fetch.py

Everything goes to tools/paris/raw/ (not in git, about 5 GB). Files that are already there are kept.
Sources, all under the French "Licence Ouverte" (free to use and sell, with credit; see docs/CREDITS.md):
- IGN, BD TOPO: buildings with their heights, streets, railways, the river, bridges, the borders of the arrondissements and towns
- IGN, LiDAR HD: height of the ground and of everything on it, every 50 cm, from a laser scan
- IGN, BD ORTHO: aerial photos, to look at only; nothing of them is in the game
- Ville de Paris, PCRS: the survey of the streets: curbs, facades, trees, lamps
- Île-de-France Mobilités: the lines of the metro and their stations, for rails.py
- DGFiP, FANTOIR: the tax office's register of street names with their dates, for names_since.py
Coordinates are Lambert 93 (EPSG:2154), in meters.
"""
import concurrent.futures
import json
import os
import urllib.parse
import urllib.request

import extent

FONT = "FjallaOne-Regular.ttf"          # for the street name plates; SIL Open Font License
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
AREA = (641600, 6855400, 662600, 6869400)      # What is downloaded: the map and the skyline around it, in whole tiles.
TILE = 1000                                    # Pictures and heights come in tiles of 1 km.
WFS = "https://data.geopf.fr/wfs/ows"
WMS = "https://data.geopf.fr/wms-r/wms"
CITY = "https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/pcrs-paris/attachments/paris%02d_20261130_3949zip"
LAYERS = ("batiment", "troncon_de_route", "surface_hydrographique", "construction_surfacique",
    "construction_lineaire", "construction_ponctuelle", "zone_de_vegetation", "voie_nommee",
    "zone_d_activite_ou_d_interet", "terrain_de_sport", "cimetiere", "troncon_de_voie_ferree", "arrondissement_municipal", "commune")
METRO = "https://data.iledefrance-mobilites.fr/api/explore/v2.1/catalog/datasets/%s/exports/geojson"
RAILS = {"idfm_lines.geojson": "traces-du-reseau-ferre-idf", "idfm_stations.geojson": "emplacement-des-gares-idf"}
NAMES = "https://data.economie.gouv.fr/api/v2/catalog/datasets/fichier-fantoir-des-voies-et-lieux-dits/attachments/fichier_national_fantoir_situation_avril_2023_zip"
DISTRICTS = tuple(range(1, 21))
PAGE = 5000


def get(url, params=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": "map-data-fetch/1.0"})
    with urllib.request.urlopen(request, timeout=300) as answer:
        return answer.read()


def save(name, data):
    path = os.path.join(RAW, name)
    with open(path + ".part", "wb") as f:
        f.write(data)
    os.replace(path + ".part", path)
    return "%-32s %8.1f MB" % (name, len(data) / 1e6)


def vector(layer):
    features, start = [], 0
    while True:
        page = json.loads(get(WFS, {
            "SERVICE": "WFS", "VERSION": "2.0.0", "REQUEST": "GetFeature", "OUTPUTFORMAT": "application/json",
            "SRSNAME": "EPSG:2154", "TYPENAMES": "BDTOPO_V3:" + layer, "SORTBY": "cleabs",
            "BBOX": "%d,%d,%d,%d,EPSG:2154" % AREA, "COUNT": PAGE, "STARTINDEX": start}))
        features += page["features"]
        start += PAGE
        if len(page["features"]) < PAGE:
            break
    return save(layer + ".json", json.dumps({"bbox": AREA, "features": features}).encode())


def current(name):
    path = os.path.join(RAW, name)
    if not os.path.exists(path):
        return False
    if not name.endswith(".json"):
        return True
    # A previous bake may have downloaded a smaller rectangle under the same name.
    prefix = json.dumps({"bbox": AREA})[:-1].encode() + b","
    with open(path, "rb") as f:
        return f.read(len(prefix)) == prefix


def picture(name, layer, x, y, pixels, kind):
    data = get(WMS, {
        "SERVICE": "WMS", "VERSION": "1.3.0", "REQUEST": "GetMap", "STYLES": "", "CRS": "EPSG:2154",
        "LAYERS": layer, "FORMAT": kind, "WIDTH": pixels, "HEIGHT": pixels,
        "BBOX": "%d,%d,%d,%d" % (x, y, x + TILE, y + TILE)})
    if b"ServiceException" in data[:600]:
        raise RuntimeError(name + ": " + data[:600].decode(errors="replace"))
    return save(name, data)


def main():
    os.makedirs(RAW, exist_ok=True)
    jobs = {}
    for layer in LAYERS:
        jobs[layer + ".json"] = lambda layer=layer: vector(layer)
    for x in range(AREA[0], AREA[2], TILE):
        for y in range(AREA[1], AREA[3], TILE):
            if not extent.near((x, y, x + TILE, y + TILE)):
                continue
            at = "%d_%d" % (x, y)
            for short in ("MNT", "MNH", "MNS"):
                layer = "IGNF_LIDAR-HD_%s_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93" % short
                name = "%s_%s.bil" % (short, at)
                jobs[name] = lambda n=name, l=layer, x=x, y=y: picture(n, l, x, y, 2000, "image/x-bil;bits=32")
            name = "photo_%s.jpg" % at
            jobs[name] = lambda n=name, x=x, y=y: picture(n, "HR.ORTHOIMAGERY.ORTHOPHOTOS", x, y, 4000, "image/jpeg")
    for d in DISTRICTS:
        name = "pcrs_%02d.zip" % d
        jobs[name] = lambda n=name, d=d: save(n, get(CITY % d))
    for name, title in RAILS.items():
        jobs[name] = lambda n=name, t=title: save(n, get(METRO % t))
    jobs["fantoir.zip"] = lambda: save("fantoir.zip", get(NAMES))
    jobs[FONT] = lambda: save(FONT, get("https://raw.githubusercontent.com/google/fonts/main/ofl/fjallaone/" + FONT))
    todo = {n: j for n, j in jobs.items() if not current(n)}
    print("%d files, %d to download" % (len(jobs), len(todo)))
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        running = {pool.submit(j): n for n, j in todo.items()}
        failed = []
        for r in concurrent.futures.as_completed(running):
            try:
                print(r.result(), flush=True)
            except Exception as e:
                print("FAILED", running[r], e, flush=True)
                failed.append(running[r])
        if failed:
            raise SystemExit("Run fetch.py again to retry %d failed downloads." % len(failed))


if __name__ == "__main__":
    main()
