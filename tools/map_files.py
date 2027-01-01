"""Fetches the baked map (assets/paris) and publishes a new one. Its files are not in Git: they take 2 GB, and a bake changes most of them.

  python tools/map_files.py get           fetches what is missing or out of date (play.cmd, demo.cmd and the tests do that by themselves)
  python tools/map_files.py status        says what was changed here and what is out of date
  python tools/map_files.py put           publishes what was changed here, and notes it in assets/paris.packs: commit that file

  get --theirs                            throws away what was changed here and takes what assets/paris.packs names
  put --mine                              publishes what lies here, even where another version came with a merge meanwhile
  put --fewer                             allows a map with fewer sheets than before

The files travel in some 280 packs: one for each sheet (its ground, its chunks and how it looks from afar), one for every 50 landmarks, one for the suburbs, and one for
each of the tables. assets/paris.packs is in Git and names the version of each pack that belongs to the code, a line each: so two branches that changed different sheets
can be merged, and an old commit still finds its map. The packs are files of releases on GitHub (map-1, map-2, ...), and are never changed or deleted there.

A pack that another working copy on this machine has is copied from there. get never overwrites what was changed here and is not published: a bake takes an hour.
What was fetched is noted in assets/paris/.installed.json, with the size and the time of each file. So it takes no time to see that nothing has changed.
.version holds the checksum of the assets/paris.packs that the map was last brought in line with: the game compares the two when it starts (ParisMap).
"""
import concurrent.futures
import contextlib
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEWEST = 100            # so many sheets the map has at least: with fewer, a bake was broken off
ROOM = 1000             # so many files a release can hold
AT_ONCE = 8
EVERY = 5.0             # Seconds between two lines about how far it is, and between two notes of what is finished.


class Problem(Exception):
    """Something the person at the keyboard must know. It is shown without a traceback."""


def patiently(do, *args, **options):
    """On Windows, the virus scanner holds a file for a moment after it was written, and nobody else can change it meanwhile."""
    until = time.time() + 8
    while True:
        try:
            return do(*args, **options)
        except PermissionError as e:
            if time.time() > until:
                raise Problem('%s is in use. Close the game of this working copy and try again.' % e.filename)
            time.sleep(.05)


# --- Packs ---------------------------------------------------------------------------------------

def pack_of(name):
    """Which pack a file belongs to, or None if it is no part of the map."""
    m = re.fullmatch(r'(chunk|sheet|ground|far)_(-?\d+)_(-?\d+)\.bin', name)
    if m:
        i, j = int(m[2]), int(m[3])
        # The chunks are numbered from Notre-Dame, 5 x 4 of them on a sheet. If the map ever grows in the west these numbers no longer fit
        # the sheets. That does no harm: a changed sheet then changes a few packs instead of one.
        return 'sheet_%d_%d' % (((i + 47) // 5, (j + 28) // 4) if m[1] == 'chunk' else (i, j))
    m = re.fullmatch(r'landmark_(\d+)\.bin', name)
    if m:
        return 'landmarks_%d' % (int(m[1]) // 50)
    if re.fullmatch(r'around_\d+_\d+\.bin', name):
        return 'around'
    return name if name.endswith('.bin') or name in ('names.png', 'names_2.png') else None


def in_order(names):
    return sorted(names, key=lambda n: [int(p) if p.isdigit() else p for p in re.split(r'(\d+)', n)])


def content_id(files):
    """The name of a version: the same for the same files, whatever archive they came in. files: name -> bytes."""
    h = hashlib.sha256()
    for name in sorted(files):
        h.update(b'%s\0%d\0%s\n' % (name.encode(), len(files[name]), hashlib.sha256(files[name]).hexdigest().encode()))
    return h.hexdigest()


def archive(files):
    """They hardly compress, so they are not compressed again."""
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode='w', format=tarfile.USTAR_FORMAT) as t:
        for name in sorted(files):
            info = tarfile.TarInfo(name)
            info.size = len(files[name])
            t.addfile(info, io.BytesIO(files[name]))
    return out.getvalue()


def unpacked(data):
    out = {}
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        for info in t:
            if not info.isfile() or '/' in info.name or '\\' in info.name or pack_of(info.name) is None:
                raise Problem('A pack holds something that is no part of the map: %r' % info.name)
            out[info.name] = t.extractfile(info).read()
    return out


# --- Where the packs are published ---------------------------------------------------------------

class GitHub:
    """The releases of a repository. Anybody can fetch from a public one. To publish, the program gh must be logged in."""

    def __init__(self, repository):
        self.repository = repository

    def fetch(self, release, name, to):
        for attempt in range(4):
            time.sleep(3 * attempt)
            # curl comes with Windows and macOS.
            r = subprocess.run(['curl', '-sSfL', '--connect-timeout', '20', '--speed-limit', '1000', '--speed-time', '30', '-A', 'map-files/1.0', '-o', str(to),
                                'https://github.com/%s/releases/download/%s/%s' % (self.repository, release, name)], capture_output=True, text=True)
            if r.returncode == 0:
                return
            if ' 404' in r.stderr:
                break
        raise Problem('%s could not be fetched from the release %s of %s: %s' % (name, release, self.repository, r.stderr.strip()))

    def gh(self, *args):
        try:
            r = subprocess.run(['gh', *args], capture_output=True, text=True, encoding='utf-8')
        except FileNotFoundError:
            raise Problem('To publish a map, install gh (https://cli.github.com) and log in: gh auth login')
        if r.returncode:
            raise Problem('gh %s: %s' % (' '.join(args[:2]), r.stderr.strip()))
        return r.stdout

    def published(self):
        """release -> the files in it"""
        out = {}
        for line in self.gh('api', '--paginate', 'repos/%s/releases?per_page=100' % self.repository, '--jq', '.[] | [.tag_name, .id] | @tsv').split('\n'):
            tag, _, number = line.partition('\t')
            if re.fullmatch(r'map-\d+', tag):
                files = self.gh('api', '--paginate', 'repos/%s/releases/%s/assets?per_page=100' % (self.repository, number), '--jq', '.[] | select(.state == "uploaded") | .name')
                out[tag] = set(files.split())
        return out

    def begin(self, release):
        self.gh('release', 'create', release, '-R', self.repository, '--prerelease', '--title', 'Files of the map, part %s' % release[4:],
                '--notes', 'The baked map of the game, in packs. `python tools/map_files.py get` fetches those that belong to a version of the code (`assets/paris.packs`).')

    def publish(self, release, paths):
        for attempt in range(4):
            try:
                return self.gh('release', 'upload', release, *map(str, paths), '--clobber', '-R', self.repository)
            except Problem:
                if attempt == 3:
                    raise
                time.sleep(20 * (attempt + 1))


class Folder:
    """The same in a folder, for the tests."""

    def __init__(self, path):
        self.path = Path(path)

    def fetch(self, release, name, to):
        if not (self.path / release / name).is_file():
            raise Problem('%s is not in %s' % (name, self.path / release))
        shutil.copyfile(self.path / release / name, to)

    def published(self):
        return {d.name: {f.name for f in d.iterdir()} for d in self.path.iterdir() if d.is_dir()}

    def begin(self, release):
        (self.path / release).mkdir()

    def publish(self, release, paths):
        for p in paths:
            shutil.copyfile(p, self.path / release / p.name)


# --- A working copy ------------------------------------------------------------------------------

class Copy:
    """The map in one working copy of the game."""

    def __init__(self, root):
        self.root = Path(root)
        self.folder = self.root / 'assets' / 'paris'
        self.index = self.root / 'assets' / 'paris.packs'
        self.note = self.folder / '.installed.json'
        self.repository, self.wanted = None, {}             # pack -> (version, bytes, release)
        self.have, self.half = {}, set()                    # pack -> {"id", "files": {name: [size, time]}}; those that somebody was writing when it stopped
        self.files = {}                                     # pack -> {name: [size, time]}, as they lie there

    def read(self):
        if self.index.is_file():
            text = self.index.read_text(encoding='utf-8')
            if re.search(r'^(<<<<<<<|=======|>>>>>>>)', text, re.M):
                raise Problem('assets/paris.packs still has the marks of a merge. Keep one line for each pack, then run get. Where both sides changed\n'
                              'the same pack, the map must be made again from the merged scripts: CLAUDE.md says which script makes which table.')
            for line in text.splitlines():
                words = line.split()
                if words[:1] == ['repository']:
                    self.repository = words[1]
                elif words and not line.startswith('#'):
                    if words[0] in self.wanted:
                        raise Problem('assets/paris.packs names the pack %s twice. Keep one of the two lines, then run get.' % words[0])
                    self.wanted[words[0]] = (words[1], int(words[2]), words[3])
        self.look()
        return self

    def look(self):
        """What lies there, and what is known about it."""
        with contextlib.suppress(FileNotFoundError, ValueError):
            note = json.loads(self.note.read_text(encoding='utf-8'))
            self.have, self.half = note['packs'], set(note['half'])
        self.files = {}
        with contextlib.suppress(FileNotFoundError):
            for f in os.scandir(self.folder):
                pack = pack_of(f.name)
                if pack:
                    s = f.stat()
                    self.files.setdefault(pack, {})[f.name] = [s.st_size, s.st_mtime_ns]

    def remember(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        part = self.note.with_suffix('.part')
        patiently(part.write_text, json.dumps({'packs': dict(self.have), 'half': sorted(self.half)}), encoding='utf-8')
        patiently(os.replace, part, self.note)

    def in_line(self):
        self.remember()
        patiently((self.folder / '.version').write_text, hashlib.sha256(self.index.read_bytes()).hexdigest(), encoding='utf-8')

    def untouched(self, pack):
        return pack not in self.half and pack in self.have and self.have[pack]['files'] == self.files.get(pack)

    def content(self, pack):
        return {name: (self.folder / name).read_bytes() for name in self.files.get(pack, ())}

    def install(self, pack, version, files):
        """Puts the files of a pack in place, and takes away those that no longer belong to it."""
        for name, data in files.items():                    # straight into place: `half` says which packs are torn if this stops
            patiently((self.folder / name).write_bytes, data)
        for name in set(self.files.get(pack, ())) - set(files):
            patiently((self.folder / name).unlink)
        if files:
            stats = {name: (self.folder / name).stat() for name in files}
            self.files[pack] = {name: [s.st_size, s.st_mtime_ns] for name, s in stats.items()}
            self.have[pack] = {'id': version, 'files': self.files[pack]}
        else:
            self.files.pop(pack, None)
            self.have.pop(pack, None)

    def compare(self, pool):
        """Sorts the packs: those to fetch, those made here and not published, and those of which there is another version on each side."""
        fetch, mine, both = [], [], []
        if not self.files:                                  # a new copy, or Git took the files away
            self.have, self.half = {}, set()
        unsure = []
        for pack in in_order(set(self.wanted) | set(self.files) | set(self.have)):
            want = self.wanted.get(pack, (None,))[0]
            if self.untouched(pack):
                if self.have[pack]['id'] != want:
                    fetch.append(pack)
            elif pack in self.half or (pack not in self.files and pack not in self.have):
                fetch.append(pack)
            else:
                unsure.append((pack, want))
        for (pack, want), version in zip(unsure, pool.map(lambda u: content_id(self.content(u[0])) if u[0] in self.files else None, unsure)):
            known = self.have.get(pack, {}).get('id')
            if version == want:
                if version:                                 # written again, but the same
                    self.have[pack] = {'id': version, 'files': self.files[pack]}
                else:
                    self.have.pop(pack, None)
            elif version is not None and version == known:      # only the date is new: it is what was fetched here once, and nobody's work
                self.have[pack]['files'] = self.files[pack]
                fetch.append(pack)
            else:
                (mine if known is not None and known == want or want is None and known is None else both).append(pack)
        return fetch, mine, both

    def store(self):
        place = os.environ.get('OW_GAME1_MAP_STORE')
        if place:
            return Folder(place)
        if not self.repository:
            raise Problem('assets/paris.packs is missing or does not say where the map is published.')
        return GitHub(self.repository)

    def neighbours(self):
        """The other working copies of the game on this machine."""
        try:
            out = subprocess.run(['git', '-C', str(self.root), 'worktree', 'list', '--porcelain'], capture_output=True, text=True, encoding='utf-8').stdout
        except FileNotFoundError:
            return []
        found = []
        for line in out.splitlines():
            if line.startswith('worktree ') and Path(line[9:]) != self.root:
                c = Copy(line[9:])
                c.look()
                if c.files:
                    found.append(c)
        return found


@contextlib.contextmanager
def alone(folder):
    """One at a time in a working copy: the game and the tests can start together. The system lets go of the lock when a program dies."""
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / '.lock', 'a+b') as f:
        told = False
        while True:
            try:
                if os.name == 'nt':
                    import msvcrt
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if not told:
                    print('Waiting for another program that is busy with the map of this working copy ...', flush=True)
                    told = True
                time.sleep(.3)
        yield


def some(packs):
    return ', '.join(packs[:6]) + (' and %d more' % (len(packs) - 6) if len(packs) > 6 else '')


# --- What it does --------------------------------------------------------------------------------

def get(copy, theirs=False):
    with concurrent.futures.ThreadPoolExecutor(AT_ONCE) as pool:
        copy.read()
        if not copy.wanted:
            raise Problem('assets/paris.packs is missing or empty: this working copy does not know which map it needs.')
        fetch, mine, both = copy.compare(pool)
        if theirs:
            fetch, mine, both = fetch + mine + both, [], []
        if fetch:
            # Noted first: if this stops halfway, nobody takes the torn packs for a bake.
            copy.half |= set(fetch)
            copy.remember()
            fetch_all(copy, fetch, pool)
        copy.remember()
        if mine:
            print('The map was changed here and is not published yet (%s). To do so: python tools/map_files.py put' % some(mine))
        if both:
            raise Problem('Parts of the map were changed here, but this version of the code needs others: %s.\n'
                          '  python tools/map_files.py put --mine      publishes yours\n'
                          '  python tools/map_files.py get --theirs    throws yours away' % some(both))
        copy.in_line()


def fetch_all(copy, packs, pool):
    store = copy.store()
    near = copy.neighbours()
    total = sum(copy.wanted[p][1] for p in packs if p in copy.wanted)
    done, copied, last, begun = 0, 0, 0.0, time.time()
    incoming = copy.folder / '.incoming'
    shutil.rmtree(incoming, ignore_errors=True)
    patiently(incoming.mkdir, exist_ok=True)

    def bring(pack):
        """The files of a pack, and whether they came from this machine."""
        if pack not in copy.wanted:
            return {}, True
        version, _, release = copy.wanted[pack]
        for c in near:
            # One that has no note got its map from Git, before it was published this way. Its files say themselves what they are.
            if pack in c.files and (c.have[pack]['id'] == version if c.untouched(pack) else pack not in c.half):
                with contextlib.suppress(OSError):
                    files = c.content(pack)
                    if content_id(files) == version:
                        return files, True
        name = '%s-%s.tar' % (pack, version[:16])
        store.fetch(release, name, incoming / name)
        files = unpacked(patiently((incoming / name).read_bytes))
        if content_id(files) != version:
            raise Problem('%s arrived damaged. Run get again.' % name)
        return files, False

    def renew(pack):
        """Brings a pack and writes its files. All of that on a worker: one after the other, writing 8,500 files takes two minutes."""
        files, local = bring(pack)
        copy.install(pack, copy.wanted.get(pack, (None,))[0], files)
        return local

    print('The map: fetching %d of %d parts, %.1f MB ...' % (len(packs), len(copy.wanted), total / 1e6), flush=True)
    jobs = {}
    waiting = list(packs)
    try:
        while waiting or jobs:
            while waiting and len(jobs) < AT_ONCE:          # not all at once: after a problem the others need not start
                p = waiting.pop(0)
                jobs[pool.submit(renew, p)] = p
            ready, _ = concurrent.futures.wait(jobs, return_when=concurrent.futures.FIRST_COMPLETED)
            for job in ready:
                pack = jobs.pop(job)
                local = job.result()
                copy.half.discard(pack)
                size = copy.wanted.get(pack, (None, 0))[1]
                done += size
                copied += size if local else 0
            if time.time() - last >= EVERY and done < total:
                last = time.time()
                copy.remember()                             # even if the power goes now, the next get goes on from here
                print('  %4.0f of %.0f MB' % (done / 1e6, total / 1e6), flush=True)
    finally:
        for job in jobs:
            job.cancel()
        concurrent.futures.wait(jobs)
        shutil.rmtree(incoming, ignore_errors=True)
        copy.remember()
    print('The map is up to date: %.0f MB fetched, %.0f MB copied from another working copy, in %.0f s' % ((done - copied) / 1e6, copied / 1e6, time.time() - begun))


def status(copy):
    """Returns 0 if all is as it should be, 3 if something was changed here, 4 if get has something to do."""
    with concurrent.futures.ThreadPoolExecutor(AT_ONCE) as pool:
        fetch, mine, both = copy.read().compare(pool)
    if mine:
        print('Changed here and not published yet: %s' % some(mine))
    if both:
        print('Changed here, while this version of the code needs others: %s' % some(both))
    if fetch:
        print('Missing or out of date: %s' % some(fetch))
    if not (fetch or mine or both):
        print('The map is up to date and published.')
    return 3 if mine or both else 4 if fetch else 0


def put(copy, mine=False, fewer=False):
    with concurrent.futures.ThreadPoolExecutor(AT_ONCE) as pool:
        fetch, changed, both = copy.read().compare(pool)
        if fetch:
            raise Problem('Parts of the map here are missing or out of date (%s). Run get first, or they would be published as they are.' % some(fetch))
        if both and not mine:
            raise Problem('This version of the code already names other versions of what was changed here: %s.\n'
                          'If yours are the right ones: python tools/map_files.py put --mine' % some(both))
        changed = in_order(changed + both)
        if not changed:
            copy.in_line()
            print('Nothing to publish: assets/paris.packs names the map that lies here.')
            return
        sheets = [sum(p.startswith('sheet_') for p in packs) for packs in (copy.wanted, copy.files)]
        if sheets[1] < max(sheets[0], FEWEST) and not fewer:
            raise Problem('The map here has %d sheets, before it had %d. If that is right: python tools/map_files.py put --fewer' % (sheets[1], sheets[0]))
        store = copy.store()
        published = store.published()
        where = {name: release for release, names in published.items() for name in names}
        number = max([int(r[4:]) for r in published], default=0)
        lines = {p: w for p, w in copy.wanted.items() if p in copy.files}
        upload = {}                                         # release -> paths
        ids = {}
        with tempfile.TemporaryDirectory(prefix='map-') as folder:
            def prepare(pack):
                files = copy.content(pack)
                version, data = content_id(files), archive(files)
                name = '%s-%s.tar' % (pack, version[:16])
                if name not in where:
                    (Path(folder) / name).write_bytes(data)
                return pack, version, len(data), name

            for pack, version, size, name in pool.map(prepare, [p for p in changed if p in copy.files]):
                if name not in where:
                    if not number or len(published['map-%d' % number]) >= ROOM:
                        number += 1
                        published['map-%d' % number] = set()
                        upload['map-%d' % number] = []
                    where[name] = 'map-%d' % number
                    published[where[name]].add(name)
                    upload.setdefault(where[name], []).append(Path(folder) / name)
                lines[pack] = (version, size, where[name])
                ids[pack] = version
            count = sum(map(len, upload.values()))
            total = sum(p.stat().st_size for paths in upload.values() for p in paths)
            print('%d parts of the map changed. Publishing %d of them, %.1f MB ...' % (len(changed), count, total / 1e6), flush=True)
            there, sent = set(store.published()), 0
            for release, paths in upload.items():
                if release not in there:
                    store.begin(release)
                for k in range(0, len(paths), 20):
                    store.publish(release, paths[k:k + 20])
                    sent += sum(p.stat().st_size for p in paths[k:k + 20])
                    print('  %4.0f of %.0f MB' % (sent / 1e6, total / 1e6), flush=True)
            if upload:
                there = store.published()
                lost = [p.name for release, paths in upload.items() for p in paths if p.name not in there.get(release, ())]
                if lost:
                    raise Problem('These did not arrive: %s. Run put again.' % some(lost))
    # Only now that everything is there: nobody may get an index that names a pack nobody can fetch.
    head = '# Which version of the baked map (assets/paris) belongs to this version of the code: pack, version, bytes, release.\n' \
           '# Written by tools/map_files.py put, which also says how it works. Never edit it, except to settle a merge.\n'
    text = head + 'repository %s\n\n' % (copy.repository or '-') + ''.join('%s %s %d %s\n' % (p, *lines[p]) for p in in_order(lines))
    copy.index.write_bytes(text.encode())
    for pack in changed:
        if pack in ids:
            copy.have[pack] = {'id': ids[pack], 'files': copy.files[pack]}
        else:
            copy.have.pop(pack, None)
    copy.half -= set(changed)
    copy.in_line()
    print('Published. Now commit assets/paris.packs.')


def main(args):
    words = [a for a in args if not a.startswith('--')]
    flags = {a for a in args if a.startswith('--')}
    allowed = {'get': {'--theirs'}, 'put': {'--mine', '--fewer'}, 'status': set()}
    if len(words) != 1 or words[0] not in allowed or flags - allowed[words[0]]:
        print(__doc__)
        return 2
    copy = Copy(os.environ.get('OW_GAME1_MAP_ROOT') or ROOT)
    try:
        with alone(copy.folder):
            if words[0] == 'status':
                return status(copy)
            if words[0] == 'get':
                get(copy, '--theirs' in flags)
            else:
                put(copy, '--mine' in flags, '--fewer' in flags)
    except Problem as p:
        print('\n%s' % p, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print('\nStopped. Run %s again to go on.' % words[0], file=sys.stderr)
        return 130
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
