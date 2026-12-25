"""Compile the catalogue to the project handbook, Godot constants and local photo sheets.

Edit docs/vehicle_colors.txt and run python tools/vehicle_colors.py. Use --check
to compare without writing. The local Vehicles photo collection is optional.
"""
import argparse
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'docs/vehicle_colors.txt'
HANDBOOK = ROOT / 'docs/VEHICLE_PALETTES.md'
RUNTIME = ROOT / 'scripts/vehicles/vehicle_palettes.gd'
VEHICLES = ROOT / 'Vehicles'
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
            model, kind, scope, evidence = fields
            record = dict(vehicle=model, game_kind=kind or None, scope=scope,
                          evidence=evidence, sources=[], source_titles=[], colors=[])
            records.append(record)
        elif tag == 'notes':
            record['notes'], = fields
        elif tag == 'photo':
            record['photo'], record['photo_review'] = fields
        elif tag == 'source':
            title, url = fields
            if not title or not url.startswith(('https://', 'http://')):
                raise ValueError(f'Invalid source at line {number}')
            record['sources'].append(url)
            record['source_titles'].append(title)
        elif tag == 'paint':
            name, code, value, finish, period, ref, restriction, accents = fields
            years = [int(n) for n in re.findall(r'(?<!\d)\d{4}(?!\d)', period)]
            if not name or not years or min(years) < 1900 or max(years) > 1984:
                raise ValueError(f'Missing paint name or invalid evidence year at line {number}')
            if not 1 <= int(ref) <= len(record['sources']):
                raise ValueError(f'Unknown source at line {number}')
            kind = record['game_kind']
            # A single body paint cannot represent a livery or a required two-tone pairing.
            eligible = bool(kind) and not restriction and not accents and (finish != 'L' or kind == 'taxi')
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

    for key in ('vehicle', 'game_kind'):
        keys = [r[key] for r in records if r[key]]
        if len(set(keys)) != len(keys):
            raise ValueError(f'Duplicate {key}')
    for r in records:
        if not r.get('notes') or not r['colors'] or ('photo' not in r and not r['vehicle'].startswith('Fictional ')):
            raise ValueError(f'Incomplete catalogue entry: {r["vehicle"]}')
    return records


def game_colors(record):
    return [c for c in record['colors'] if c['in_game']]


def handbook(records):
    """Render all researched options, even for vehicles without a Godot preset."""
    real = [r for r in records if 'photo' in r]
    fictional = [r for r in records if 'photo' not in r]
    lines = [
        '# Vehicle paint index · Paris 1984', '',
        'Generated from [vehicle_colors.txt](vehicle_colors.txt) by [vehicle_colors.py](../tools/vehicle_colors.py).',
        'Follow the [vehicle colour rules](VEHICLE_COLORS.md) before adding or changing a model.', '',
        f'## Reference vehicles ({len(real)})', '',
        'Each entry matches a folder in the private `Vehicles/` collection. The tables below work without that collection.',
        'The counts include all documented options, even those excluded from the current game preset.', '',
    ]
    for group in (real, fictional):
        if group is fictional:
            lines += ['## Original game designs', '']
        lines += ['| Vehicle | Scope | Game preset | Options | In game |', '|---|---|---|---:|---:|']
        for r in group:
            name, kind = r['vehicle'], r['game_kind']
            anchor = re.sub(r'[^\w -]', '', name.lower()).replace(' ', '-')
            preset = f'`{kind}`' if kind else 'Future'
            lines.append(f'| [{name}](#{anchor}) | {r["scope"]} | {preset} | '
                         f'{len(r["colors"])} | {len(game_colors(r))} |')
        lines.append('')

    lines += [
        '## Reading the tables', '',
        'The first eligible paint is the **default**. Other **in game** rows can also spawn. '
        '**Candidate** means the paint still needs a match to the future vehicle’s trim, date and market. '
        '**Fleet only** and **paired finish** rows require their full scheme. A dash means the code is unknown.', '',
        'The evidence column gives a documented year or period and the source number for this vehicle. '
        'A date can be one known example. The hex values are visual estimates in sRGB.', '',
    ]
    for r in real + fictional:
        name, kind = r['vehicle'], r['game_kind']
        status = f'Preset `{kind}`' if kind else 'Future vehicle'
        lines += [f'## {name}', '', f'**{status}** · {r["scope"]} · {r["evidence"]}', '',
                  r['notes'], '', '| Paint | Code | sRGB | Finish | Evidence | Use |', '|---|---|---|---|---|---|']
        active = game_colors(r)
        for c in r['colors']:
            if c['in_game']:
                use = '**Default**' if c is active[0] else 'In game'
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
    for record in records:
        kind = record['game_kind']
        if not kind:
            continue
        paints = game_colors(record)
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
    for record in records:
        if record['game_kind']:
            names = [json.dumps(c['name'], ensure_ascii=False) for c in game_colors(record)]
            lines.append(f'\t"{record["game_kind"]}": [')
            for i in range(0, len(names), 5):
                lines.append('\t\t' + ', '.join(names[i:i+5]) + ',')
            lines.append('\t],')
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
    kind = r['game_kind']
    active = game_colors(r)
    for c in r['colors']:
        code = f' · Code {esc(c["code"])}' if c['code'] else ''
        accents = ''.join(f'<span class="accent"><span class="dot" style="background:{a["hex"]}"></span>'
                          f'{esc(a["name"])} {a["hex"]}</span>' for a in c.get('accents', []))
        ref = c['source']
        eligible = c['in_game']
        group = c['finish'] + (' game' if eligible else '')
        label = '<small>In game</small>' if eligible else ''
        if c.get('restriction'):
            label = f'<span class="muted">{esc(c["restriction"])}</span>'
        cards.append(f"""<article class="card" data-search="" data-group="{group}">
<div class="swatch" style="background:{c["hex"]}"></div><div class="label">
<strong>{esc(c["name"])}</strong><span class="muted"><code>{c["hex"]}</code>{code}</span>
<span class="muted">{c["finish"]} · <a href="#s{ref}" title="{esc(r["source_titles"][ref-1])}">{esc(c["period"])} [{ref}]</a></span>
{accents}{label}</div></article>""")

    links = ''.join(f'<li id="s{i}"><a href="{esc(url)}">{esc(r["source_titles"][i-1])}</a></li>'
                    for i, url in enumerate(r['sources'], 1))
    photo = '../' + quote(title + '/' + r['photo'])
    options = [('', 'All finishes'), ('solid', 'Solid'), ('metallic', 'Metallic'), ('fleet', 'Fleet')]
    play = ''
    if kind:
        options.insert(1, ('game', 'In game'))
        play = (f'<p>{len(active)} in-game colours. Preview any marked shade with its six-digit hex value.<br>'
                f'<code>.\\play.cmd -- --car={kind} --paint={active[0]["hex"][1:]}</code></p>')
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
        group = 'game' if r['game_kind'] else 'reference'
        if any(c['finish'] == 'fleet livery' for c in colors):
            group += ' fleet'
        search = ' '.join(f'{c["name"]} {c["code"] or ""} {c["hex"]}' for c in colors)
        strip = ''.join(f'<span title="{esc(c["name"])}" style="background:{c["hex"]}"></span>' for c in colors)
        label = 'In game' if r['game_kind'] else 'Reference'
        cards.append(f"""<a class="card" data-group="{group}" data-search="{esc(search)}" href="{quote(links[title])}">
<div class="strip">{strip}</div><div class="label"><strong>{esc(title)}</strong>
<span class="muted">{len(colors)} {'colour' if len(colors)==1 else 'colours'} · {label}</span></div></a>""")
    options = [('', 'All vehicles'), ('game', 'In game'), ('reference', 'Reference only'), ('fleet', 'Includes fleet liveries')]
    return document("Vehicle colours", f"""<h1>Vehicle colours</h1>
<p>Explore {len(cards)} vehicle folders. Each sheet pairs a local photograph with documented finishes, paint codes and sources.</p>
{controls("Find a vehicle, paint name, code or hex", options, len(cards))}
<div class="grid index">{''.join(cards)}</div>""")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--project-only', action='store_true', help='Skip the optional local photo collection')
    args = parser.parse_args()
    records = read_catalog()
    stale = []

    def output(path, data):
        if path.exists() and path.read_text(encoding='utf-8') == data:
            return
        if args.check:
            stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.write_text(data, encoding='utf-8', newline='\n')

    output(RUNTIME, runtime_source(records))
    output(HANDBOOK, handbook(records))
    if not args.project_only and VEHICLES.is_dir():
        fallback = VEHICLES / '_Color palettes'
        folders = {p.name for p in VEHICLES.iterdir() if p.is_dir() and p != fallback}
        expected = {r['vehicle'] for r in records if not r['vehicle'].startswith('Fictional ')}
        if folders != expected:
            raise ValueError(f'Catalogue/folder mismatch: {folders ^ expected}')
        links = {}
        for r in records:
            title = r['vehicle']
            if title not in folders:
                continue
            folder = VEHICLES / title
            data = json.dumps({'cutoff': '1984-12-31', 'notice': NOTICE, **r}, ensure_ascii=False, indent=2) + '\n'
            local = folder / 'colors.json'
            shared = fallback / (title + '.json')
            if not (folder / r['photo']).is_file():
                raise ValueError(f'Missing reference photo for {title}: {r["photo"]}')

            def write_pair(path):
                output(path, data)
                page = path.with_suffix('.html')
                output(page, reference_sheet(r, path.name))
                links[title] = page.relative_to(VEHICLES).as_posix()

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
        output(VEHICLES / 'Color-palettes.html', reference_index(records, links))
        shared_count = sum(path.startswith(fallback.name + '/') for path in links.values())
        print(f'{len(links)} photo sheets, {shared_count} in {fallback.name}')
    if stale:
        raise SystemExit('Stale or missing files:\n' + '\n'.join(stale))
    playable = [r for r in records if r['game_kind']]
    print(f'{sum(len(r["colors"]) for r in records)} options in {len(records)} palettes, '
          f'{sum(len(game_colors(r)) for r in playable)} in-game paints across {len(playable)} presets')


if __name__ == '__main__':
    main()
