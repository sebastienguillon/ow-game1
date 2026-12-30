"""Tests tools/map_files.py with a tiny map and a folder in place of GitHub: python tests/map_files_test.py (a few seconds, no network)."""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import map_files as M  # noqa: E402

M.FEWEST = 2


class MapFiles(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix='map-test-'))
        self.addCleanup(shutil.rmtree, self.folder, True)
        (self.folder / 'store').mkdir()
        os.environ['OW_GAME1_MAP_STORE'] = str(self.folder / 'store')
        self.a = self.copy('a')
        self.bake(self.a, {'chunk_-47_-28.bin': 'c0', 'ground_0_0.bin': 'g0', 'sheet_0_0.bin': 's0', 'far_0_0.bin': 'f0', 'ground_1_0.bin': 'g1', 'landmark_0.bin': 'l0',
                           'landmark_50.bin': 'l50', 'around_3_4.bin': 'ar', 'roads.bin': 'r', 'names.png': 'n', 'names.png.import': 'settings'})
        self.run_('put', self.a)

    def copy(self, name):
        root = self.folder / name
        (root / 'assets/paris').mkdir(parents=True)
        return root

    def bake(self, root, files):
        for name, text in files.items():
            (root / 'assets/paris' / name).write_text(text)

    def text(self, root, name):
        p = root / 'assets/paris' / name
        return p.read_text() if p.exists() else None

    def take_index(self, of, to):
        shutil.copyfile(of / 'assets/paris.packs', to / 'assets/paris.packs')

    def run_(self, what, root, **options):
        """What it printed. A problem is raised."""
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = getattr(M, what)(M.Copy(root), **options)
        return result if what == 'status' else out.getvalue()

    def other(self):
        b = self.copy('b')
        self.take_index(self.a, b)
        self.run_('get', b)
        return b

    def test_there_and_back(self):
        b = self.other()
        for name in ('chunk_-47_-28.bin', 'ground_1_0.bin', 'landmark_50.bin', 'names.png'):
            self.assertEqual(self.text(b, name), self.text(self.a, name))
        self.assertIsNone(self.text(b, 'names.png.import'), 'the settings of the import are in Git, not in a pack')
        self.assertEqual(self.run_('status', b), 0)
        self.assertEqual(self.run_('get', b), '', 'nothing to do the second time')
        self.assertFalse((b / 'assets/paris/.incoming').exists())

    def test_a_sheet_is_one_pack(self):
        self.assertEqual({M.pack_of(n) for n in ('chunk_-47_-28.bin', 'chunk_-43_-25.bin', 'ground_0_0.bin', 'far_0_0.bin', 'sheet_0_0.bin')}, {'sheet_0_0'})
        self.assertEqual(M.pack_of('chunk_-42_-25.bin'), 'sheet_1_0')
        self.assertIsNone(M.pack_of('names.png.import'))
        self.assertIsNone(M.pack_of('.installed.json'))

    def test_only_what_changed_travels(self):
        b = self.other()
        before = {p.name for p in (self.folder / 'store/map-1').iterdir()}
        self.bake(self.a, {'roads.bin': 'r2', 'sheet_0_0.bin': 's0'})           # the second one is the same as before, with a new date
        self.run_('put', self.a)
        self.assertEqual([p.name.split('-')[0] for p in (self.folder / 'store/map-1').iterdir() if p.name not in before], ['roads.bin'])
        self.take_index(self.a, b)
        self.assertEqual(self.run_('status', b), 4)
        self.assertIn('fetching 1 of', self.run_('get', b))
        self.assertEqual(self.text(b, 'roads.bin'), 'r2')

    def test_what_is_gone_goes(self):
        b = self.other()
        (self.a / 'assets/paris/landmark_50.bin').unlink()
        (self.a / 'assets/paris/chunk_-47_-28.bin').unlink()
        self.run_('put', self.a)
        self.take_index(self.a, b)
        self.run_('get', b)
        self.assertIsNone(self.text(b, 'landmark_50.bin'))
        self.assertIsNone(self.text(b, 'chunk_-47_-28.bin'))
        self.assertEqual(self.text(b, 'ground_0_0.bin'), 'g0')
        self.assertEqual(self.run_('status', b), 0)

    def test_a_bake_is_never_overwritten(self):
        b = self.other()
        self.bake(b, {'roads.bin': 'mine', 'chunk_-47_-28.bin': 'mine'})
        self.assertIn('not published', self.run_('get', b))                     # the game starts with it all the same
        self.assertEqual(self.text(b, 'roads.bin'), 'mine')
        self.assertEqual(self.run_('status', b), 3)
        self.bake(self.a, {'roads.bin': 'theirs', 'landmark_0.bin': 'theirs'})
        self.run_('put', self.a)
        self.take_index(self.a, b)
        with self.assertRaisesRegex(M.Problem, 'roads.bin'):
            self.run_('get', b)
        self.assertEqual(self.text(b, 'roads.bin'), 'mine')
        self.assertEqual(self.text(b, 'chunk_-47_-28.bin'), 'mine')
        self.assertEqual(self.text(b, 'landmark_0.bin'), 'theirs', 'what nobody touched here is brought up to date')
        with self.assertRaisesRegex(M.Problem, '--mine'):
            self.run_('put', b)
        c = self.folder / 'c'
        shutil.copytree(b, c)
        self.run_('put', b, mine=True)
        self.assertEqual(self.run_('status', b), 0)
        self.take_index(b, self.a)
        self.run_('get', self.a)
        self.assertEqual([self.text(self.a, n) for n in ('roads.bin', 'chunk_-47_-28.bin', 'landmark_0.bin')], ['mine', 'mine', 'theirs'])
        self.run_('get', c, theirs=True)
        self.assertEqual([self.text(c, n) for n in ('roads.bin', 'chunk_-47_-28.bin')], ['theirs', 'c0'])

    def test_a_new_date_is_no_change(self):
        b = self.other()
        self.bake(self.a, {'roads.bin': 'r2'})
        self.run_('put', self.a)
        self.take_index(self.a, b)
        self.bake(b, {'roads.bin': 'r'})                                        # written again, as it was
        self.run_('get', b)
        self.assertEqual(self.text(b, 'roads.bin'), 'r2')

    def test_a_map_of_unknown_origin_is_not_overwritten(self):
        c = self.copy('c')
        self.take_index(self.a, c)
        self.bake(c, {'roads.bin': 'whose?', 'landmark_0.bin': 'l0'})
        with self.assertRaisesRegex(M.Problem, 'roads.bin'):
            self.run_('get', c)
        self.assertEqual(self.text(c, 'roads.bin'), 'whose?')
        self.assertEqual(self.text(c, 'ground_1_0.bin'), 'g1')

    def test_no_put_before_get(self):
        b = self.other()
        self.bake(self.a, {'ground_1_0.bin': 'new'})
        self.run_('put', self.a)
        self.take_index(self.a, b)
        self.bake(b, {'roads.bin': 'mine'})
        with self.assertRaisesRegex(M.Problem, 'Run get first'):
            self.run_('put', b)
        self.run_('get', b)
        self.run_('put', b)
        self.take_index(b, self.a)
        self.run_('get', self.a)
        self.assertEqual([self.text(self.a, n) for n in ('ground_1_0.bin', 'roads.bin')], ['new', 'mine'])

    def test_a_broken_fetch_goes_on(self):
        b = self.copy('b')
        self.take_index(self.a, b)
        pack = next((self.folder / 'store/map-1').glob('roads.bin-*'))
        good = pack.read_bytes()
        pack.write_bytes(M.archive({'roads.bin': b'damaged'}))
        with self.assertRaisesRegex(M.Problem, 'damaged'):
            self.run_('get', b)
        self.assertNotEqual(self.text(b, 'roads.bin'), 'damaged')
        self.bake(b, {'landmark_0.bin': 'torn'})                                # as if the power had gone in the middle of it
        c = M.Copy(b).read()
        c.half.add('landmarks_0')
        c.remember()
        pack.write_bytes(good)
        self.run_('get', b)
        self.assertEqual([self.text(b, n) for n in ('roads.bin', 'landmark_0.bin')], ['r', 'l0'])

    def test_a_hard_stop_costs_little(self):
        b = self.copy('b')
        self.take_index(self.a, b)
        fetch, noted = M.Folder.fetch, []

        def look_first(store, *what):
            noted.append(len(M.Copy(b).read().half))                            # what a get would have to bring if the power went now
            return fetch(store, *what)
        with mock.patch.object(M, 'AT_ONCE', 1), mock.patch.object(M, 'EVERY', 0.0), mock.patch.object(M.Folder, 'fetch', look_first):
            self.run_('get', b)
        self.assertGreater(len(noted), 3)
        self.assertEqual(noted, list(range(len(noted), 0, -1)))

    def test_ctrl_c_is_no_fault(self):
        said = io.StringIO()
        with mock.patch.dict(os.environ, OW_GAME1_MAP_ROOT=str(self.a)), mock.patch.object(M, 'get', side_effect=KeyboardInterrupt), contextlib.redirect_stderr(said):
            self.assertEqual(M.main(['get']), 130)
        self.assertIn('Run get again', said.getvalue())

    def test_git_took_the_files_away(self):
        b = self.other()
        for p in (b / 'assets/paris').iterdir():
            if M.pack_of(p.name):
                p.unlink()
        self.run_('get', b)
        self.assertEqual(self.text(b, 'roads.bin'), 'r')

    def test_a_merge_must_be_settled(self):
        index = self.a / 'assets/paris.packs'
        text = index.read_text()
        for bad, word in ((text + '<<<<<<< HEAD\n', 'marks of a merge'), (text + text.splitlines()[-1] + '\n', 'twice')):
            index.write_text(bad)
            with self.assertRaisesRegex(M.Problem, word):
                self.run_('get', self.a)

    def test_half_a_bake_is_not_published(self):
        for name in ('ground_0_0.bin', 'chunk_-47_-28.bin', 'sheet_0_0.bin', 'far_0_0.bin'):
            (self.a / 'assets/paris' / name).unlink()
        with self.assertRaisesRegex(M.Problem, '--fewer'):
            self.run_('put', self.a)

    def test_a_full_release_makes_room_in_another(self):
        self.addCleanup(setattr, M, 'ROOM', M.ROOM)
        M.ROOM = 7                                                              # just full: two sheets, two packs of landmarks, the suburbs, two tables
        self.bake(self.a, {'roads.bin': '2', 'landmark_0.bin': '2'})
        self.run_('put', self.a)
        self.assertEqual(sorted(p.name for p in (self.folder / 'store').iterdir()), ['map-1', 'map-2'])
        b = self.other()
        self.assertEqual([self.text(b, n) for n in ('roads.bin', 'landmark_0.bin', 'landmark_50.bin')], ['2', '2', 'l50'])

    def test_a_neighbour_passes_it_on(self):
        g, h = self.copy('g'), self.folder / 'h'

        def git(*words):
            subprocess.run(['git', '-C', str(g), '-c', 'user.name=t', '-c', 'user.email=t@t', *words], check=True, capture_output=True)
        self.take_index(self.a, g)
        git('init', '-q')
        git('add', 'assets/paris.packs')
        git('commit', '-qm', 'one')
        self.run_('get', g)
        git('worktree', 'add', '-q', str(h))
        shutil.rmtree(self.folder / 'store')
        (self.folder / 'store').mkdir()
        self.run_('get', h)
        self.assertEqual(self.text(h, 'roads.bin'), 'r')
        shutil.rmtree(h / 'assets/paris')
        (g / 'assets/paris/.installed.json').unlink()                           # one that still has its map from Git knows no versions
        self.run_('get', h)
        self.assertEqual(self.text(h, 'roads.bin'), 'r')


if __name__ == '__main__':
    unittest.main()
