# The size of the repository, and how its history was cut

**Done on 2026-12-30.** This repository began that day with a single commit. The old one, with all commits before it and the pull requests #1 to #138, is [ow-game1-archive](https://github.com/sebastienguillon/ow-game1-archive): private, read-only, 11.5 GB.
The aim was less space on the disks of three PCs, and a faster first clone. A clone is 244 MB now and takes 15 s on SGI73770. The folder `.git` went from 12 GB to 261 MB there, from 11.6 GB to 249 MB on the NUC and from 18 GB to 244 MB on the MacBook.

## What keeps it small

- The baked map stays out of git ("The map outside of git" below). It was 95% of the old history.
- Look at `git count-objects -vH` now and then. Whatever is large and changes often belongs into a release like the map, and not into a commit: deleting it later frees nothing.
- The archive must never come back in: no remote for it here, and no branch of it pushed or fetched. To look something up, clone it elsewhere: `git clone --filter=blob:none git@github.com:sebastienguillon/ow-game1-archive.git`.
  What existed on one PC only is there as `keep/<PC>/...`: old branches, stashes, and the interim states of SGI73770.

## The owner's decisions

- 2026-12-29: not yet. The history gets cut once the map is no longer baked so often.
- 2026-12-30: the map leaves git first (`tools/map_files.py`), so that a new history stays small however often it is baked. Then the history is cut. The new repository is public, like the old one.
- 2026-12-30: the old repository becomes private and read-only. T3 Code's restore points from before the cut are given up.
  Commits no longer carry the owner's own e-mail address, but the one GitHub gives for this purpose (`...@users.noreply.github.com`).

## Where the space went

Measured on 2026-12-29:

| | Size |
|---|---|
| All of the history (794 commits on all branches, since 2026-12-23) | 9.15 GB |
| of it the baked map, `assets/paris` (29,078 versions of files) | 8.73 GB, 95% |
| of it everything else: cars, sounds, textures, people, code | 0.4 GB |
| of it commits and folders without the content of any file | 2 MB |
| The current files: 7,524, none over 27 MB | 1.97 GB, of it the map 1.62 GB |
| The current files packed for a push, without history | 1.74 GB |

**On 2026-12-30, with the famous buildings on the map**: their full bake adds 1.6 GB, which takes the history from 8.8 to 10.5 GB (`git rev-list --disk-usage --objects --remotes=origin HEAD`). The current files are 2.4 GB in 10,423 files, 2.0 of them the map, and
2.1 GB packed for a push.

**With #131 merged** (2026-12-30): 11.5 GB, 3.3 GB of it from the last 30 hours. Current files: 2.4 GB, of them the map 2.04 GB. Without the map 0.37 GB are left.

The map's files hardly compress, and every bake rewrites a large part of them: from 25 to 28 December the history grew by 1.4 to 2.6 GB a day. At that pace a repository started from scratch is back at 9 GB after four days.
A full bake adds up to 1.2 GB. So what matters is how many bakes are still to come, not how large the history is on the day of the cut.

## What GitHub allows

- 2 GB per push [1].
- 100 MB per file [2].
- At most 10 GB for a repository is recommended [1], and another page recommends less than 5 GB [2]. The old one was beyond both.
- Files of a release: under 2 GB each, 1,000 per release, no limit on their total size or on downloads [3].
- Git LFS: 10 GB of storage and 10 GB of downloads a month are free [4]. The map's versions would have used that up within a week, so it is not for us.
- A forced push into the same repository doesn't make it smaller: GitHub keeps the old commits for the pull requests [5]. It takes a new repository.

## How it was cut

1. All sessions paused together. No branch was open, everything was merged, and all tests had passed on that state.
2. The old repository was renamed and made private. What existed on one PC only went there as `keep/<PC>/...`. The old address leads to the renamed repository only as long as no new one has that name: every PC has to be done before the new one is created.
3. The new repository got the old name, and one commit with the files of `master` (`git commit-tree <tree>` without a parent, with the new address). Then the old one was archived: a repository has to be private before it becomes read-only.
4. Every PC kept its folders and threads: `git fetch --prune`, then each worktree moved to the new `master`. Git changes only the files that differ. A worktree with unfinished work would have taken `git reset --soft` onto a commit with the files of its branch
   (`git commit-tree <branch>^{tree} -p <first commit>`): that touches no file on the disk.
5. Only when the game's tests had passed: old branches, stashes and T3 Code's restore points (`refs/t3`) deleted, `git reflog expire --expire=now --all`, `git gc --prune=now`. The restore points have the old commits as parents, so nothing gets smaller as long as one is left. The last command takes 3 to 16 s.
   Before that, compare with the branches that the archive really has (`git ls-remote`): `--not --remotes=origin` also counts remembered branches that GitHub deleted long ago.

## The map outside of git

`tools/map_files.py` publishes the map as files of the releases of [ow-game1-map](https://github.com/sebastienguillon/ow-game1-map), and git keeps only which version of it belongs to the code (`assets/paris.packs`, 25 KB). `tools/ensure_imports.ps1`, which `play.cmd` and the tests run first, fetches what is missing.
The map is split into 271 packs, one per sheet, named by their content, so a bake uploads only what it changed.

On `master` since #135 (2026-12-30), and tried on all three computers: everywhere the 8,523 files that arrive are those that git had. All 2 GB into an empty working copy:

| | From GitHub | From a working copy beside it |
|---|---|---|
| SGI73770 (Python 3.10; the virus scanner reads along) | 98 to 127 s | 10 to 95 s |
| NUC (Python 3.13) | 59 s | 7 s |
| MacBook (Python 3.9) | 24 s | 2.3 s |

A start that finds nothing to do takes up to 0.4 s, publishing the whole map some 10 minutes, the 11 packs of #134 half a minute.
Not tried yet: `put` from the Mac or the NUC.

Old packs stay in the releases, or an old commit would lose its map. GitHub has no limit for that [3]. Every 1,000 packs begin a new release by themselves.

## Leftovers

An interrupted download stays behind as `.git/objects/pack/tmp_pack_*` (0.9 GB on the NUC, deleted on 2026-12-29). `git count-objects -vH` shows such files as `garbage`. Delete them only when no git command is running.

## Sources

1. [Repository limits](https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits)
2. [Large files](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
3. [Releases](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
4. [Billing of Git LFS](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-storage-and-bandwidth-usage)
5. [Removing data from the history](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
