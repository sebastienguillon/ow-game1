"""Finds and downloads photos of a vehicle from Wikimedia Commons. They are only to look at and to measure: nothing of them goes into the game.

  python commons.py find "Talbot 1308"                          names of categories (often German, or by a code of the works)
  python commons.py categories "Category:Simca 1307/1308"       a category, those inside it, and how many files each has
  python commons.py list talbot1308 "Category:..." ...          lists the files, fetches small pictures and puts them on numbered sheets
  python commons.py more talbot1308                             goes on with the small pictures if some are missing
  python commons.py get talbot1308 12=side 40=front ...         downloads these numbers of the list, 3000 pixels wide at most

All of it lands in the research folder (tools/research.py), in Vehicles/<its folder>/Measuring: list.json, sheet0.jpg and so on, photos/side.jpg, and photos/sources.md
with the title and address of every photo, for the record. A vehicle that the game does not have yet is called by the name of its folder. A call stops after 100 s: "more" continues.
Wikimedia turns away clients in a hurry, so there are pauses. A site that refuses is not asked again.
Run it with the Python of tools/paris/.venv.
"""
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from research import measuring      # noqa: E402

API = "https://commons.wikimedia.org/w/api.php?"
AGENT = {"User-Agent": "reference-photo-lookup/1.0"}      # says what it does and names nobody
PAUSE = 6               # seconds between two questions or two large downloads
LARGEST = 3000          # pixels
READY = 3840            # the widest size that Wikimedia keeps ready; others count as a heavy request
TIME = 100              # seconds a call may take


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60).read()


def ask(**what):
    what.update(format="json", action="query")
    answer = json.loads(fetch(API + urllib.parse.urlencode(what)))
    time.sleep(PAUSE)
    return answer


def find(words):
    for hit in ask(list="search", srsearch=words, srnamespace=14, srlimit=30)["query"]["search"]:
        print(hit["title"])


def categories(names):
    todo, seen, end = list(names), set(), time.time() + TIME
    while todo:
        name = todo.pop(0)
        if name in seen:
            continue
        if time.time() > end:
            print("not looked at yet:", *todo, sep="\n  ")
            return
        seen.add(name)
        members = ask(list="categorymembers", cmtitle=name, cmlimit=500)["query"]["categorymembers"]
        inside = [m["title"] for m in members if m["ns"] == 14]
        print(name, len(members) - len(inside))
        todo += inside


def files(kind):
    return sorted(json.load(open(os.path.join(measuring(kind), "list.json"), encoding="utf-8")).items())


def list_files(kind, names):
    found = {}
    for name in names:
        more = {}
        while True:
            r = ask(generator="categorymembers", gcmtitle=name, gcmtype="file", gcmlimit=50, prop="imageinfo", iiprop="url|size", iiurlwidth=330, **more)
            for page in r.get("query", {}).get("pages", {}).values():
                if "imageinfo" in page:
                    i = page["imageinfo"][0]
                    found[page["title"]] = (i["width"], i["height"], i["thumburl"], i["url"])
            more = r.get("continue")
            if not more:
                break
    folder = measuring(kind)
    os.makedirs(folder, exist_ok=True)
    path, n = os.path.join(folder, "list.json"), 2
    if os.path.exists(path):        # the folder is shared, and older photos were chosen from the older list
        while os.path.exists(os.path.join(folder, "list %d.json" % n)):
            n += 1
        os.rename(path, os.path.join(folder, "list %d.json" % n))
    json.dump(found, open(path, "w", encoding="utf-8"), indent=0)
    for n, (title, v) in enumerate(files(kind)):
        print(n, title[5:], v[0], v[1])
    small = os.path.join(measuring(kind), "small")
    for old in os.listdir(small) if os.path.isdir(small) else []:      # a new list has new numbers
        os.remove(os.path.join(small, old))
    sheets(kind)


def sheets(kind):
    """Small pictures, a bit more than one a second, on sheets of 36 with their numbers."""
    small, listed, end = os.path.join(measuring(kind), "small"), files(kind), time.time() + TIME
    os.makedirs(small, exist_ok=True)
    have = []
    for n, (title, v) in enumerate(listed):
        path = os.path.join(small, "%d.jpg" % n)
        if not os.path.exists(path) and time.time() < end:
            try:
                data = fetch(v[2])
                open(path, "wb").write(data)
            except OSError as e:
                print(n, e)
                time.sleep(PAUSE)
            time.sleep(.6)
        if os.path.exists(path):
            have.append(n)
    print("%d of %d small pictures" % (len(have), len(listed)))
    for s in range(0, len(have), 36):
        sheet = Image.new("RGB", (6 * 300, 6 * 225))
        draw = ImageDraw.Draw(sheet)
        for k, n in enumerate(have[s:s + 36]):
            im = Image.open(os.path.join(small, "%d.jpg" % n)).convert("RGB")
            im.thumbnail((298, 223))
            at = (k % 6 * 300, k // 6 * 225)
            sheet.paste(im, at)
            draw.text((at[0] + 4, at[1] + 4), str(n), fill=(255, 0, 0), font_size=26, stroke_width=2, stroke_fill=(255, 255, 255))
        path = os.path.join(measuring(kind), "sheet%d.jpg" % (s // 36))
        sheet.save(path, quality=90)
        print(path)


def get(kind, wanted):
    folder, listed, end = os.path.join(measuring(kind), "photos"), files(kind), time.time() + TIME
    os.makedirs(folder, exist_ok=True)
    for one in wanted:
        n, short = one.split("=")
        if time.time() > end:
            print("no time left for", one)
            continue
        title, (w, h, thumb, url) = listed[int(n)]
        if w > READY:
            url = thumb.replace("/330px-", "/%dpx-" % READY)
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(fetch(url)))).convert("RGB")
        im.thumbnail((LARGEST, LARGEST))
        im.save(os.path.join(folder, short + ".jpg"), quality=93)
        page = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"), safe=":")
        open(os.path.join(folder, "sources.md"), "a", encoding="utf-8").write("- `%s`: [%s](%s)\n" % (short, title[5:], page))
        print(short, im.size, title[5:])
        time.sleep(PAUSE)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    what, first, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
    if what == "find":
        find(" ".join([first] + rest))
    elif what == "categories":
        categories([first] + rest)
    elif what == "list" and rest:
        list_files(first, rest)
    elif what == "more":
        sheets(first)
    elif what == "get" and rest:
        get(first, rest)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
