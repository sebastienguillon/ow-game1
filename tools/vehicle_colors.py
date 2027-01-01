"""Compile the catalogue to the project handbook, Godot constants and local photo sheets.

Edit docs/vehicle_colors.txt and run python tools/vehicle_colors.py. Use --check
to compare without writing. With --sheets it does the same for the photo sheets in
the research folder (tools/research.py). All machines and branches share those: write
them from master only, or an older catalogue replaces what a newer one has written.
"""
import argparse
import html
import json
import math
import re
from pathlib import Path
from urllib.parse import quote

import research

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'docs/vehicle_colors.txt'
HANDBOOK = ROOT / 'docs/VEHICLE_PALETTES.md'
RUNTIME = ROOT / 'scripts/vehicles/vehicle_palettes.gd'
FLEET = {'renault4_ptt', 'renault12_police', 'sc10', 'pr180', 'trafic_sos', 'jn90', 'berliet770'}  # presets that exist in one livery only
TWO_TONE = {'espace'}  # presets whose second colour the shader works out from the first (SECOND_WARM and SECOND_COOL in shaders/car.gdshaderinc)
# How strongly each colour draws the cars of 1984. A car divides its hundred among the colours it was sold in, and each colour
# among its paints, unless `share` rows of the catalogue say otherwise. A colour that came in four shades counts twice, or the only
# lime of a car was as common as all its blues. With these numbers 100 cars of the street in the game (without the fixed liveries)
# wear: white 14, grey 14, black 3, blue 15, green 12, red 23, orange 3, yellow 5, beige 7, brown 3.
# The registrations of new cars in West Germany (KBA, FZ 7; it has no beige) were in 1980 and 1985: white 12 and 18, grey 12 and 19,
# black 1 and 3, blue 12 and 15, green 18 and 7, red 22 and 20, orange 2 and 0, yellow 12 and 7, brown 6 and 3. No table for France
# was found. The game has a little more colour than that on purpose. If cars are added, count the street again.
STREET = {'white': 13, 'grey': 12, 'black': 6, 'blue': 8, 'green': 12, 'red': 21, 'orange': 9, 'yellow': 10, 'beige': 5, 'brown': 5}
FINISHES = {'S': 'solid', 'M': 'metallic', 'U': 'unspecified', 'L': 'fleet livery'}
NOTICE = ('Selected customer colours documented by 31 December 1984. Dates give evidence of availability '
          'and may cover only part of a production run. The sRGB swatches are visual approximations. '
          'A restored vehicle may have been repainted.')


def rgb(value):
    if not re.fullmatch('[0-9a-f]{6}', value):
        raise ValueError(f'Invalid RGB value {value!r}')
    return '#' + value


def read_catalog():
    records = []
    for number, line in enumerate(CATALOG.read_text(encoding='utf-8').splitlines(), 1):
        if not line or line.startswith('#'):
            continue
        tag, *fields = line.split('|')
        if tag == 'vehicle':
            model, kinds, scope, evidence = fields
            record = dict(vehicle=model, game_kinds=[k for k in kinds.split(',') if k], scope=scope,
                          evidence=evidence, sources=[], source_titles=[], shares={}, colors=[])
            records.append(record)
        elif tag == 'notes':
            record['notes'], = fields
        elif tag == 'folder':
            record['folder'], = fields
        elif tag == 'photo':
            record['photo'], record['photo_review'] = fields
        elif tag == 'source':
            title, url = fields
            if not title or not url.startswith(('https://', 'http://')):
                raise ValueError(f'Invalid source at line {number}')
            record['sources'].append(url)
            record['source_titles'].append(title)
        elif tag == 'share':
            value, percent = fields
            if rgb(value) in record['shares'] or not 0 < float(percent) < 100:
                raise ValueError(f'Invalid share at line {number}')
            record['shares'][rgb(value)] = float(percent)
        elif tag == 'paint':
            name, code, value, finish, period, ref, restriction, accents = fields
            years = [int(n) for n in re.findall(r'(?<!\d)\d{4}(?!\d)', period)]
            if not name or not years or min(years) < 1900 or max(years) > 1984:
                raise ValueError(f'Missing paint name or invalid evidence year at line {number}')
            if not 1 <= int(ref) <= len(record['sources']):
                raise ValueError(f'Unknown source at line {number}')
            kinds = record['game_kinds']
            # Presets that share a record can each keep paints to themselves: "<kind> only".
            own = re.fullmatch(r'(\w+) only', restriction)
            if own:
                if own[1] not in kinds:
                    raise ValueError(f'Unknown preset {own[1]!r} at line {number}')
                kinds, restriction = [own[1]], ''
            # A single body paint cannot represent a livery or a required two-tone pairing, unless the model wears the rest of it.
            eligible = [k for k in kinds if not restriction and (k in FLEET or (finish != 'L' and (not accents or k in TWO_TONE)))]
            color = dict(name=name, code=code or None, hex=rgb(value), finish=FINISHES[finish],
                         period=period, source=int(ref), in_game=eligible)
            if restriction:
                color['restriction'] = restriction
            if accents:
                color['accents'] = []
                for accent in accents.split(','):
                    label, shade = accent.split(':')
                    color['accents'].append(dict(name=label, hex=rgb(shade)))
            record['colors'].append(color)
        else:
            raise ValueError(f'Unknown row at line {number}: {tag}')

    for key, keys in (('vehicle', [r['vehicle'] for r in records]), ('game kind', [k for r in records for k in r['game_kinds']])):
        if len(set(keys)) != len(keys):
            raise ValueError(f'Duplicate {key}')
    for r in records:
        if not r.get('notes') or not r['colors'] or ('photo' not in r and not r['vehicle'].startswith('Fictional ')):
            raise ValueError(f'Incomplete catalogue entry: {r["vehicle"]}')
        if not r['shares'].keys() <= {c['hex'] for c in game_colors(r)}:
            raise ValueError(f'A share of {r["vehicle"]} belongs to no paint in the game')
    return records


def game_colors(record, kind=None):
    """The paints of one preset, or of all presets of the record."""
    return [c for c in record['colors'] if (kind in c['in_game'] if kind else c['in_game'])]


def colour_family(value):
    """Which colour of STREET a paint belongs to, by its lightness, strength and hue in OKLCh."""
    r, g, b = (((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in (int(value[i:i+2], 16) / 255 for i in (1, 3, 5)))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    light = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    across, up = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s, 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    strong, hue = math.hypot(across, up), math.degrees(math.atan2(up, across)) % 360
    if light < 0.32 and strong < 0.03:
        return 'black'
    if light > 0.90 and strong < 0.035:
        return 'white'
    if strong < (0.032 if hue > 195 else 0.025):
        return 'grey'
    if hue >= 330 or hue < 35:
        return 'brown' if strong < 0.04 else 'red'
    if hue < 62 and strong >= 0.115:
        return 'orange'
    if hue < 112 and strong >= 0.1 and light > 0.72:
        return 'yellow'
    if hue < 106:
        return 'beige' if light > 0.70 else 'brown'
    return 'green' if hue < 195 else 'blue'


def shares(record, kind):
    """How many of a hundred cars wear each paint of a preset: as the `share` rows say, where paints without one divide the
    rest evenly, or without such rows as common as their colour was on the street."""
    paints = game_colors(record, kind)
    if not record['shares']:
        families = [colour_family(c['hex']) for c in paints]
        pull = [STREET[f] / math.sqrt(families.count(f)) for f in families]      # so a colour gets STREET × √(its shades)
        return [round(100 * n / sum(pull), 3) for n in pull]
    given = [record['shares'].get(c['hex']) for c in paints]
    left, others = 100 - sum(g or 0 for g in given), given.count(None)
    if left < 0 or (left > 0) != (others > 0):
        raise ValueError(f'The shares of {kind} do not add up to 100')
    return [round(left / others, 3) if g is None else g for g in given]


def presets(record):
    return ', '.join(f'`{k}`' for k in record['game_kinds'])


def handbook(records):
    """Render all researched options, even for vehicles without a Godot preset."""
    real = [r for r in records if 'photo' in r]
    fictional = [r for r in records if 'photo' not in r]
    lines = [
        '# Vehicle paint index · Paris 1984', '',
        'Generated from [vehicle_colors.txt](vehicle_colors.txt) by [vehicle_colors.py](../tools/vehicle_colors.py).',
        'Follow the [vehicle colour rules](VEHICLE_COLORS.md) before adding or changing a model.', '',
        f'## Reference vehicles ({len(real)})', '',
        'Entries use reference photos from `Vehicles/` in the research folder ([where it is](../CLAUDE.md#research)). The tables below work without it.',
        'The counts include all documented options, even those excluded from the current game preset.', '',
    ]
    for group in (real, fictional):
        if group is fictional:
            lines += ['## Original game designs', '']
        lines += ['| Vehicle | Scope | Game preset | Options | In game |', '|---|---|---|---:|---:|']
        for r in group:
            name = r['vehicle']
            anchor = re.sub(r'[^\w -]', '', name.lower()).replace(' ', '-')
            preset = presets(r) or 'Future'
            lines.append(f'| [{name}](#{anchor}) | {r["scope"]} | {preset} | '
                         f'{len(r["colors"])} | {len(game_colors(r))} |')
        lines.append('')

    lines += [
        '## Reading the tables', '',
        'The first eligible paint is the **default**. Other **in game** rows can also spawn. '
        '**Candidate** means the paint still needs a match to the future vehicle’s trim, date and market. '
        '**Fleet only** and **paired finish** rows require their full scheme. A dash means the code is unknown. '
        'The percentage says how many of these cars wear the paint in the game.', '',
        'The evidence column gives a documented year or period and the source number for this vehicle. '
        'A date can be one known example. The hex values are visual estimates in sRGB.', '',
    ]
    for r in real + fictional:
        name, kinds = r['vehicle'], r['game_kinds']
        status = f'Preset{"s" if len(kinds) > 1 else ""} {presets(r)}' if kinds else 'Future vehicle'
        lines += [f'## {name}', '', f'**{status}** · {r["scope"]} · {r["evidence"]}', '',
                  r['notes'], '', '| Paint | Code | sRGB | Finish | Evidence | Use |', '|---|---|---|---|---|---|']
        first = {k: game_colors(r, k)[0] for k in kinds}
        worn = {(k, c['hex']): f' {n:.0f}%' if n >= 1 else f' {n:g}%' for k in kinds if len(game_colors(r, k)) > 1
                for c, n in zip(game_colors(r, k), shares(r, k))}
        for c in r['colors']:
            if c['in_game']:
                default = [k for k in c['in_game'] if c is first[k]]
                use = ('**Default**' if default else 'In game') + worn.get((kinds[0], c['hex']), '')
                if len(kinds) > 1:
                    use = ' · '.join(f'{"**Default**" if k in default else "In game"} `{k}`{worn.get((k, c["hex"]), "")}' for k in c['in_game'])
            elif c['finish'] == 'fleet livery':
                use = 'Fleet only'
            elif c.get('accents'):
                use = 'Paired finish'
            else:
                use = 'Candidate'
            if c.get('restriction'):
                use = c['restriction']
            for a in c.get('accents', []):
                use += f' · {a["name"]} `{a["hex"]}`'
            code = f'`{c["code"]}`' if c['code'] else '—'
            lines.append(f'| {c["name"]} | {code} | `{c["hex"]}` | {c["finish"]} | '
                         f'{c["period"]} · {c["source"]} | {use} |')
        lines += ['', '**Sources**', '']
        for i, (title, url) in enumerate(zip(r['source_titles'], r['sources']), 1):
            lines.append(f'{i}. [{title}](<{url}>)')
        lines += ['', '[Back to index](#reference-vehicles-' + str(len(real)) + ')', '']
    return '\n'.join(lines)


def runtime_source(records):
    lines = ['extends RefCounted', '## Generated by tools/vehicle_colors.py from docs/vehicle_colors.txt.',
             '## sRGB approximations for period paint; no per-frame loading or allocations.', '',
             'const PALETTES := {']
    playable = [(kind, record) for record in records for kind in record['game_kinds']]
    for kind, record in playable:
        paints = game_colors(record, kind)
        if not paints:
            raise ValueError(f'No eligible single-body paints for {kind}. See docs/VEHICLE_COLORS.md')
        if len({c['hex'] for c in paints}) != len(paints):
            raise ValueError(f'Duplicate in-game shade for {kind}. Restrict the other code to reference use.')
        lines.append(f'\t"{kind}": [')
        for i in range(0, len(paints), 5):
            lines.append('\t\t' + ', '.join(f'Color("{c["hex"][1:]}")' for c in paints[i:i+5]) + ',')
        lines.append('\t],')
    lines.extend(['}', '', '## Names for --paint, indexed identically to PALETTES.',
                  'const PAINT_NAMES := {'])
    for kind, record in playable:
        names = [json.dumps(c['name'], ensure_ascii=False) for c in game_colors(record, kind)]
        lines.append(f'\t"{kind}": [')
        for i in range(0, len(names), 5):
            lines.append('\t\t' + ', '.join(names[i:i+5]) + ',')
        lines.append('\t],')
    lines.extend(['}', '', '## How many of a hundred cars wear each paint, indexed identically to PALETTES. Fixed liveries are left out.',
                  'const PAINT_SHARES := {'])
    for kind, record in playable:
        if len(game_colors(record, kind)) > 1:
            lines.append(f'\t"{kind}": [{", ".join(str(float(n)) for n in shares(record, kind))}],')
    lines.extend(['}', ''])
    return '\n'.join(lines)


CSS = """
*{box-sizing:border-box}body{margin:0 auto;padding:30px 5vw 80px;max-width:1400px;
font:16px/1.5 system-ui,sans-serif;color:#172941;background:#f6f4ef}
header,.tools,.meta{display:flex;flex-wrap:wrap;align-items:center;gap:10px}
header{border-top:6px solid #172941;padding:14px 0;justify-content:space-between}
header,b,small{font:700 .77rem/1.4 system-ui,sans-serif;letter-spacing:.075em;text-transform:uppercase}
header span{color:#a63523}h1{font-size:clamp(2rem,5vw,3.6rem);letter-spacing:-.045em;line-height:1.05;margin:.4em 0}
h2{font-size:1.2rem;margin:1.8em 0 .7em}p{max-width:80ch}a{color:#174975;overflow-wrap:anywhere}
.muted,.meta,figcaption{font-size:.9rem;color:#49596a}.tools{margin:24px 0}
input,select{color:inherit;font:inherit;background:white;padding:10px 12px;border:1px solid #a4a9b0;border-radius:4px}
input{min-width:0;flex:1 1 260px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(215px,100%),1fr));gap:16px}
.index{grid-template-columns:repeat(auto-fill,minmax(min(255px,100%),1fr))}
.card{display:flex;flex-direction:column;border:1px solid #d8d8d2;background:white;overflow:hidden;border-radius:5px;
text-decoration:none;color:inherit;break-inside:avoid}a.card:hover,a.card:focus-visible{border-color:currentColor;box-shadow:0 3px 10px #14263d17}
.label{display:flex;flex-direction:column;gap:5px;padding:14px;flex:1}.label strong{line-height:1.25;font-size:1.05rem}
.swatch{height:100px;border-bottom:1px solid #0001}.strip{display:flex;height:22px}.strip span{flex:1}
small{color:#9c3322}code{font: .9rem/1.4 Consolas,monospace;user-select:all}
.accent{font-size:.85rem}.dot{display:inline-block;width:1em;height:1em;vertical-align:-2px;margin-right:6px;border:1px solid #0002}
figure{margin:0;display:grid;grid-template-columns:minmax(180px,32%) 1fr;gap:20px;align-items:center}
figure img{display:block;width:100%;height:185px;object-fit:contain;background:#ebe8e1}
figcaption{overflow-wrap:anywhere}ol{padding-left:1.5rem;line-height:1.9}footer{margin-top:36px;border-top:1px solid #b7bcc1}
[hidden]{display:none!important}@media(max-width:600px){figure{grid-template-columns:1fr}.tools{align-items:stretch}select{width:100%}}
@media print{.tools{display:none}.swatch,.strip,.dot{print-color-adjust:exact}.grid{grid-template-columns:repeat(3,1fr)}}
"""

FILTER = """
<script>
const search = document.querySelector('input'), filter = document.querySelector('select');
const cards = Array.from(document.querySelectorAll('.card'));
const fold = s => s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();
const words = cards.map(c => fold(c.textContent + ' ' + c.dataset.search));
function update() {
  const tokens = fold(search.value).trim().split(/\\s+/);
  let n = 0;
  cards.forEach((c,i) => {
    c.hidden = !tokens.every(t => words[i].includes(t)) || (filter.value && !c.dataset.group.includes(filter.value));
    if (!c.hidden) n++;
  });
  document.querySelector('output').textContent = n + ' / ' + cards.length;
}
search.addEventListener('input',update);
filter.addEventListener('change',update);
window.addEventListener('pageshow',update);
</script>"""


def esc(value):
    return html.escape(str(value), quote=True)


def document(title, body):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · Paris 1984</title><style>{CSS}</style></head>
<body><header><span>Paris &nbsp; / &nbsp; 1984</span>Vehicle paint archive</header>
{body}<footer><p class="muted">{esc(NOTICE)}</p></footer>{FILTER}</body></html>
"""


def controls(prompt, options, total):
    labels = ''.join(f'<option value="{key}">{value}</option>' for key, value in options)
    return (f'<div class="tools"><input type="search" placeholder="{prompt}" aria-label="{prompt}">'
            f'<select aria-label="Filter by category">{labels}</select><output>{total} / {total}</output></div>')


def reference_sheet(r, json_name):
    title = r['vehicle']
    cards = []
    kinds = r['game_kinds']
    for c in r['colors']:
        code = f' · Code {esc(c["code"])}' if c['code'] else ''
        accents = ''.join(f'<span class="accent"><span class="dot" style="background:{a["hex"]}"></span>'
                          f'{esc(a["name"])} {a["hex"]}</span>' for a in c.get('accents', []))
        ref = c['source']
        eligible = c['in_game']
        group = c['finish'] + (' game' if eligible else '')
        label = f'<small>In game{" · " + ", ".join(eligible) if len(kinds) > 1 else ""}</small>' if eligible else ''
        if c.get('restriction'):
            label = f'<span class="muted">{esc(c["restriction"])}</span>'
        cards.append(f"""<article class="card" data-search="" data-group="{group}">
<div class="swatch" style="background:{c["hex"]}"></div><div class="label">
<strong>{esc(c["name"])}</strong><span class="muted"><code>{c["hex"]}</code>{code}</span>
<span class="muted">{c["finish"]} · <a href="#s{ref}" title="{esc(r["source_titles"][ref-1])}">{esc(c["period"])} [{ref}]</a></span>
{accents}{label}</div></article>""")

    links = ''.join(f'<li id="s{i}"><a href="{esc(url)}">{esc(r["source_titles"][i-1])}</a></li>'
                    for i, url in enumerate(r['sources'], 1))
    photo = '../' + quote(r.get('folder', title) + '/' + r['photo'])
    options = [('', 'All finishes'), ('solid', 'Solid'), ('metallic', 'Metallic'), ('fleet', 'Fleet')]
    play = ''
    if kinds:
        options.insert(1, ('game', 'In game'))
        play = f'<p>{len(game_colors(r))} in-game colours. Preview any marked shade with its six-digit hex value.'
        for kind in kinds:
            play += f'<br><code>.\\play.cmd -- --car={kind} --paint={game_colors(r, kind)[0]["hex"][1:]}</code>'
        play += '</p>'
    return document(title, f"""
<a href="../Color-palettes.html">← All vehicles</a><h1>{esc(title)}</h1>
<p class="meta">{esc(r["scope"])} · {esc(r["evidence"])} · <a href="{quote(json_name)}">JSON data</a></p>
<figure><a href="{photo}"><img src="{photo}" alt="{esc(title)} reference"></a>
<figcaption><p>{esc(r["photo_review"])}</p><p>{esc(r["notes"])}</p></figcaption></figure>
{play}{controls("Find a shade, code or year", options, len(cards))}
<div class="grid">{''.join(cards)}</div><h2>Sources</h2><ol>{links}</ol>""")


def reference_index(records, links):
    cards = []
    for r in records:
        title = r['vehicle']
        if title not in links:
            continue
        colors = r['colors']
        group = 'game' if r['game_kinds'] else 'reference'
        if any(c['finish'] == 'fleet livery' for c in colors):
            group += ' fleet'
        search = ' '.join(f'{c["name"]} {c["code"] or ""} {c["hex"]}' for c in colors)
        strip = ''.join(f'<span title="{esc(c["name"])}" style="background:{c["hex"]}"></span>' for c in colors)
        label = 'In game' if r['game_kinds'] else 'Reference'
        cards.append(f"""<a class="card" data-group="{group}" data-search="{esc(search)}" href="{quote(links[title])}">
<div class="strip">{strip}</div><div class="label"><strong>{esc(title)}</strong>
<span class="muted">{len(colors)} {'colour' if len(colors)==1 else 'colours'} · {label}</span></div></a>""")
    options = [('', 'All vehicles'), ('game', 'In game'), ('reference', 'Reference only'), ('fleet', 'Includes fleet liveries')]
    return document("Vehicle colours", f"""<h1>Vehicle colours</h1>
<p>Explore {len(cards)} vehicle paint records. Each sheet pairs a local photograph with documented finishes, paint codes and sources.</p>
{controls("Find a vehicle, paint name, code or hex", options, len(cards))}
<div class="grid index">{''.join(cards)}</div>""")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--sheets', action='store_true', help='The photo sheets in the research folder as well (from master only)')
    parser.add_argument('--project-only', action='store_true', help='What it does anyway, since the sheets are shared')
    args = parser.parse_args()
    records = read_catalog()
    stale = []

    def output(path, data):
        if path.exists() and path.read_text(encoding='utf-8') == data:
            return
        if args.check:
            stale.append(path.as_posix())
        else:
            path.write_text(data, encoding='utf-8', newline='\n')

    output(RUNTIME, runtime_source(records))
    output(HANDBOOK, handbook(records))
    if args.sheets:
        vehicles = research.vehicles()
        if vehicles is None:
            raise SystemExit('This machine knows no research folder: see tools/research.py')
        fallback = vehicles / '_Color palettes'
        folders = {research.usual(p.name): p for p in vehicles.iterdir() if p.is_dir() and p != fallback}
        expected = {r.get('folder', research.folder_name(r['vehicle'])) for r in records if not r['vehicle'].startswith('Fictional ')}
        if expected - folders.keys():
            raise ValueError(f'No folder in {vehicles} for: {sorted(expected - folders.keys())}')
        if folders.keys() - expected:      # all machines and branches share the folder: another one may be further
            print('Folders without an entry in this catalogue:', ', '.join(sorted(folders.keys() - expected)))
        links = {}
        for r in records:
            title = research.folder_name(r['vehicle'])
            folder_name = r.get('folder', title)
            if folder_name not in folders:
                continue
            folder = folders[folder_name]
            data = json.dumps({'cutoff': '1984-12-31', 'notice': NOTICE, **r}, ensure_ascii=False, indent=2) + '\n'
            local = folder / 'colors.json' if folder_name == title else research.entry(folder, title + '.json')
            shared = research.entry(fallback, title + '.json')
            if not research.entry(folder, r['photo']).is_file():
                print(f'No sheet for {title}: its photo is not there ({r["photo"]})')
                continue

            def write_pair(path):
                output(path, data)
                page = path.with_suffix('.html')
                output(page, reference_sheet(r, research.usual(path.name)))
                links[r['vehicle']] = research.usual(page.relative_to(vehicles).as_posix())

            if args.check and shared.exists() and not (local.exists() and local.with_suffix('.html').exists()):
                write_pair(shared)
            else:
                try:
                    write_pair(local)
                except PermissionError:
                    if args.check:
                        raise
                    fallback.mkdir(exist_ok=True)
                    write_pair(shared)
        output(vehicles / 'Color-palettes.html', reference_index(records, links))
        shared_count = sum(path.startswith(fallback.name + '/') for path in links.values())
        print(f'{len(links)} photo sheets, {shared_count} in {fallback.name}')
    if stale:
        raise SystemExit('Stale or missing files:\n' + '\n'.join(stale))
    counts = [len(game_colors(r, k)) for r in records for k in r['game_kinds']]
    print(f'{sum(len(r["colors"]) for r in records)} options in {len(records)} palettes, '
          f'{sum(counts)} in-game paints across {len(counts)} presets')


if __name__ == '__main__':
    main()
