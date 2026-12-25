"""Lists the streets of the map that got their name after 1984, for THEN and NAMELESS in street_things.py.

    python tools/paris/names_since.py            the names that are not in those lists yet
    python tools/paris/names_since.py all        also the ones that are, to check them

FANTOIR, the tax office's register of streets (Licence Ouverte), gives every street of Paris a number. The first ones were given in
alphabetical order, long before 1984: a name that does not fit its place is a new one, and the names on either side show what the
old one began with. The register itself starts in June 1988 ("1988153", the 153rd day); whatever came later has its real date.
What a street was called before is for you to find out.
"""
import bisect
import json
import os
import re
import sys
import unicodedata
import zipfile

import bake
import sources
import street_things as ST

START = "1988153"


def register():
    """Number -> (name, day of its first entry). Until 2001 the arrondissements were 001 to 020, then 101 to 120."""
    out = {}
    with zipfile.ZipFile(os.path.join(sources.RAW, "fantoir.zip")) as z, z.open(z.namelist()[0]) as f:
        for line in f:
            if line[:2] == b"75" and line[6:10].isdigit():
                line = line.decode("latin1")
                code, name, made = int(line[6:10]), line[15:41].strip(), line[81:88]
                old = out.get(code)
                out[code] = (name if old is None or line[3] == "1" else old[0], min(made, old[1]) if old else made)
    return out


def sorted_as(name):
    n = "".join(c for c in unicodedata.normalize("NFD", name.upper().replace("'", " ")) if c.isalnum() or c == " ")
    return re.sub(r"^(DE LA|DE L|DU|DES|DE|D|LA|LE|LES|L|AUX|AU)\s+", "", n).replace(" ", "")


def in_order(names):
    """The most of them that are in alphabetical order."""
    last, at, before = [], [], []
    for i, n in enumerate(names):
        j = bisect.bisect_right(last, n)
        last[j:j + 1], at[j:j + 1] = [n], [i]
        before.append(at[j - 1] if j else None)
    out, i = [], at[-1]
    while i is not None:
        out.append(i)
        i = before[i]
    return out[::-1]


def main():
    known = register()
    codes = sorted(known)
    order = [codes[i] for i in in_order([sorted_as(known[c][0]) for c in codes])]
    x0, y0, x1, y1 = bake.AREA
    seen = {}
    with open(os.path.join(sources.RAW, "troncon_de_route.json")) as f:
        streets = json.load(f)["features"]
    for s in streets:
        x, y = s["geometry"]["coordinates"][len(s["geometry"]["coordinates"]) // 2][:2]
        if x0 <= x < x1 and y0 <= y < y1:
            for side in ("gauche", "droite"):
                name = " ".join((s["properties"].get("nom_voie_ban_" + side) or "").split())
                if name:
                    seen.setdefault((name, (s["properties"].get("identifiant_voie_ban_" + side) or "")[6:]), (round(x - 652000), round(6861800 - y)))
    for (name, code), at in sorted(seen.items()):
        then = ST.IN_1984.get(ST.letters(name))
        if then is not None and "all" not in sys.argv:
            continue
        made, near = "without a number", ""
        if code.isdigit():
            code = int(code)
            made = known.get(code, ("", "?"))[1]
            k = bisect.bisect_left(order, code)
            if k < len(order) and order[k] == code:
                near = "in order"
                if made <= START:
                    continue
            else:
                near = "between %s" % " and ".join(known[c][0] for c in order[max(k - 1, 0):k + 1])
        print("%s | %s | %s | %d, %d%s" % (name, "before mid 1988" if made == START else made, near, *at, "" if then is None else " | listed as: " + (then or "no name")))


if __name__ == "__main__":
    main()
