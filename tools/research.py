"""Knows where the research for the game lies: photos, notes and measurements. They are not in Git, but in one folder for all machines.

  python tools/research.py                    says where this machine finds the folder
  python tools/research.py set "<folder>"     remembers it, for all working copies on this machine (a line in ~/.ow-game1-research)

It is asked for in this order: the variable OW_GAME1_RESEARCH, that line, a folder "ow-game1 - Research" beside the project.
Its README.md says what goes where. Each vehicle has a folder in Vehicles/, with the name it has in docs/vehicle_colors.txt.
"""
import os
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'docs/vehicle_colors.txt'
NOTE = Path.home() / '.ow-game1-research'
LOCAL = ROOT / 'tools/vehicle_photos/raw'       # not in Git either: for a machine without the folder


def named():
    """The folder this machine was told to use, whether it can be reached or not."""
    if os.environ.get('OW_GAME1_RESEARCH'):
        return Path(os.environ['OW_GAME1_RESEARCH'])
    if NOTE.is_file() and NOTE.read_text(encoding='utf-8').strip():
        return Path(NOTE.read_text(encoding='utf-8').strip())
    beside = ROOT.parent / 'ow-game1 - Research'
    return beside if beside.is_dir() else None


def folder():
    """The research folder, or None if this machine has none. If it has one that can't be reached, this stops, or a second version would grow elsewhere."""
    path = named()
    if path is not None and not path.is_dir():
        raise SystemExit(f'The research folder {path} can\'t be reached. Is the machine that holds it on, and in this network?')
    return path


def vehicles():
    """Where the folders of the vehicles are, or None."""
    path = folder()
    return path / 'Vehicles' if path and (path / 'Vehicles').is_dir() else None


def entry(where, name):
    """A file or folder by its name, spelled as this machine finds it. macOS takes the accents on a network drive apart (an ë is an e and two dots), and then says that "Citroën 2CV" isn't there.
    Whoever opens or looks for something whose name can have an accent must ask here, or it gets written a second time."""
    for form in ('NFC', 'NFD'):
        path = where / unicodedata.normalize(form, name)
        if path.exists():
            return path
    return where / name


def usual(name):
    """The other way round: a name read from a folder, in the spelling that the catalogue has."""
    return unicodedata.normalize('NFC', name)


def folder_name(vehicle):
    """The name of a vehicle's folder. "Opel Manta A GT/E" can't be one as it is."""
    return vehicle.replace('/', '-')


def measuring(kind):
    """The working folder of a vehicle, by its kind in the game or by the name of its folder in Vehicles/."""
    all_of_them = vehicles()
    if all_of_them is None:
        return LOCAL / kind
    own = entry(all_of_them, kind)
    if own.is_dir():
        return own / 'Measuring'
    title, found = '', {}
    for line in CATALOG.read_text(encoding='utf-8').splitlines():
        row = line.split('|')
        if row[0] == 'vehicle':
            title = folder_name(row[1])
            found.update({k.strip(): (title, title) for k in row[2].split(',') if k.strip()})
        elif row[0] == 'folder':
            found.update({k: (title, row[1]) for k, v in found.items() if v[0] == title})
    if kind not in found:
        raise SystemExit(f'No vehicle in docs/vehicle_colors.txt is called {kind}. Give the name of its folder in {all_of_them} instead.')
    title, name = found[kind]
    return entry(all_of_them, name) / ('Measuring' if name == title else 'Measuring ' + kind)     # two versions can share a folder (Renault 12)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == 'set':
        path = Path(sys.argv[2])
        if not path.is_dir():
            raise SystemExit(f'{path} is no folder')
        NOTE.write_text(f'{path}\n', encoding='utf-8')
    elif len(sys.argv) != 1:
        raise SystemExit(__doc__)
    print(folder() or 'This machine knows no research folder: python tools/research.py set "<folder>"')


if __name__ == '__main__':
    main()
