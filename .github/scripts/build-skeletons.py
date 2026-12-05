#!/usr/bin/env python3
"""Build the TemplateFlow skeletons from the superdataset (standard library only).

A skeleton is a zip of every template file: git files with their content, annexed files
as empty stubs. Clients extract it into TEMPLATEFLOW_HOME and download stubs from S3.

* **Legacy skeleton** (``templateflow-skel.zip``, ``.md5``): the format and URL that
  released clients (25.x and older) read. Their ``update()`` only adds files, so a
  renamed file must keep the name they know: for every row of ``renames.tsv``, the
  legacy skeleton keeps listing the old path when the previous legacy skeleton did
  (the template action keeps exporting that S3 key). Several old names may point at one
  file (a copy merged into it): each keeps it, and the new name is listed only if the
  previous legacy skeleton listed it. Purged paths are dropped. Files
  only TemplateFlow 2.0 clients know (atlases and cohorts tables, atlas descriptions,
  ``docs/``) are left out. Without renames it lists exactly what the previous recipe
  (``datalad install -r``, ``find``, ``zip -r``) did, and its ``.md5`` is computed the
  same way.
* **v2 skeleton** (``templateflow-skel-v2.zip``, ``.md5``): current names only, plus
  ``renames.tsv``, ``templates.tsv`` and ``.templateflow/{skeleton.json,manifest.tsv}``
  (path, size and md5 of every file). The zip is deterministic; its ``.md5`` is the md5
  of the zip bytes.

Gate: every file of the previous legacy skeleton is still listed, unless ``renames.tsv``
purges it. The build fails otherwise.

Usage::

    build-skeletons.py ROOT OUT --previous LEGACY_ZIP [--previous-v2 V2_ZIP]

ROOT is the superdataset with its templates checked out as git repositories (annexed
content is not needed). The outputs are written to OUT. The last line printed is JSON:
``{"legacy_changed": bool, "v2_changed": bool, ...}``, comparing names and contents with
the previous zips.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import subprocess
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

LEGACY = 'templateflow-skel'
V2 = 'templateflow-skel-v2'
ZIP_DATE = (1980, 1, 1, 0, 0, 0)
#: Annex keys carry the size and md5 of the content (all templates use MD5E)
ANNEX_KEY = re.compile(r'^MD5E?-s(?P<size>[0-9]+)(?:-[mSC][0-9]+)*--(?P<md5>[0-9a-f]{32})')
RENAME_KEYWORDS = ('n/a', 'purge')
#: Files only TemplateFlow 2.0 clients know; left out of the legacy skeleton
V2_ONLY = (
    re.compile(r'^tpl-[^/]+/(.+/)?docs/'),
    re.compile(r'^tpl-[^/]+/tpl-[^/]+_(atlases|cohorts)\.tsv$'),
    re.compile(r'^tpl-[^/]+/atlas-[^/]+_description\.json$'),
)
#: Root files of the v2 skeleton (when present in the superdataset)
V2_ROOT_FILES = ('renames.tsv', 'templates.tsv')


class GateError(RuntimeError):
    """The legacy skeleton would drop files that released clients know."""


@dataclass(frozen=True)
class Entry:
    """A file of a skeleton."""

    content: bytes | None
    """Content of a git file; ``None`` for an annexed file (an empty stub)."""
    size: int | None
    """Size of the file (from the annex key for stubs); ``None`` if unknown."""
    md5: str | None

    @property
    def data(self) -> bytes:
        return b'' if self.content is None else self.content


@dataclass
class Tree:
    """Files (``tpl-X/path``) and directories (``tpl-X/dir/``) of a skeleton."""

    files: dict[str, Entry]
    dirs: set[str]

    def names(self) -> set[str]:
        return set(self.files) | self.dirs


def git(repo: Path, *args: str, stdin: bytes | None = None) -> bytes:
    return subprocess.run(
        ['git', '-C', str(repo), *args], input=stdin, capture_output=True, check=True
    ).stdout


def hidden(path: str) -> bool:
    return any(part.startswith('.') for part in PurePosixPath(path).parts)


def cat_blobs(repo: Path, shas: list[str]) -> dict[str, bytes]:
    """Contents of blobs, read with one ``git cat-file --batch``."""
    if not shas:
        return {}
    out = git(repo, 'cat-file', '--batch', stdin=''.join(f'{s}\n' for s in shas).encode())
    blobs, pos = {}, 0
    for sha in shas:
        end = out.index(b'\n', pos)
        _, _, size = out[pos:end].split(b' ')
        start = end + 1
        blobs[sha] = out[start : start + int(size)]
        pos = start + int(size) + 1
    return blobs


def stub(target: bytes) -> Entry:
    """An annexed file, from its symlink target (``.git/annex/objects/../KEY``)."""
    match = ANNEX_KEY.match(target.decode(errors='replace').rsplit('/', 1)[-1])
    if match is None:
        return Entry(None, None, None)
    return Entry(None, int(match['size']), match['md5'])


def entries(repo: Path, commit: str, paths: list[str] | None = None) -> dict[str, Entry]:
    """Visible files of ``commit`` (or only ``paths``), relative to the repository."""
    args = ['ls-tree', '-r', '-z', commit]
    if paths:
        args += ['--', *paths]
    rows = []
    for item in git(repo, *args).split(b'\0'):
        if not item:
            continue
        meta, path = item.split(b'\t', 1)
        mode, kind, sha = meta.decode().split(' ')
        if kind == 'blob' and not hidden(path.decode()):
            rows.append((mode, sha, path.decode()))
    blobs = cat_blobs(repo, sorted({sha for _, sha, _ in rows}))
    files = {}
    for mode, sha, path in rows:
        data = blobs[sha]
        if mode == '120000':
            files[path] = stub(data)
        else:
            files[path] = Entry(data, len(data), hashlib.md5(data).hexdigest())
    return files


def directories(repo: Path, commit: str) -> set[str]:
    out = git(repo, 'ls-tree', '-r', '-d', '-z', '--name-only', commit)
    return {f'{p}/' for p in out.decode().split('\0') if p and not hidden(p)}


def templates(root: Path) -> dict[str, str]:
    """Templates registered in the superdataset: ``tpl-X`` -> recorded commit."""
    found = {}
    for item in git(root, 'ls-tree', '-z', 'HEAD').decode().split('\0'):
        if not item:
            continue
        meta, path = item.split('\t', 1)
        mode, _, sha = meta.split(' ')
        if mode == '160000' and path.startswith('tpl-'):
            found[path] = sha
    return found


def archive(root: Path) -> Tree:
    """Every visible file and directory of the registered templates."""
    files, dirs = {}, set()
    for name, commit in sorted(templates(root).items()):
        repo = root / name
        try:
            git(repo, 'cat-file', '-e', f'{commit}^{{commit}}')
        except (subprocess.CalledProcessError, FileNotFoundError):
            raise SystemExit(f'{name}: commit {commit} is not checked out') from None
        dirs.add(f'{name}/')
        dirs |= {f'{name}/{d}' for d in directories(repo, commit)}
        files |= {f'{name}/{p}': e for p, e in entries(repo, commit).items()}
    return Tree(files, dirs)


def root_files(root: Path) -> dict[str, bytes]:
    """Visible files at the root of the superdataset."""
    found = entries(root, 'HEAD')
    return {p: e.data for p, e in found.items() if '/' not in p}


def read_renames(data: bytes | None) -> list[tuple[str, str]]:
    if not data:
        return []
    lines = data.decode().splitlines()
    if lines[0].split('\t') != ['old_path', 'new_path']:
        raise SystemExit('renames.tsv: the header must be old_path<TAB>new_path')
    return [tuple(line.split('\t')) for line in lines[1:] if line]


def last_version(root: Path, path: str) -> Entry | None:
    """The newest version of a removed file, from its template's history."""
    template, rel = path.split('/', 1)
    repo = root / template
    commit = templates(root).get(template)
    if commit is None:
        return None
    history = git(repo, 'rev-list', '--full-history', commit, '--', rel).decode().split()
    for sha in history:
        found = entries(repo, sha, [rel]).get(rel)
        if found is not None:
            return found
    return None


def legacy_tree(
    root: Path, current: Tree, renames: list[tuple[str, str]], previous: set[str]
) -> Tree:
    """The names released clients know (see the module docstring)."""
    files = {p: e for p, e in current.files.items() if not any(r.match(p) for r in V2_ONLY)}
    targets = dict(files)
    given = set()
    for old, new in renames:
        if new == 'purge' or old not in previous:
            continue
        if new == 'n/a':
            entry = last_version(root, old)
            if entry is not None:
                files[old] = entry
        elif new in targets:
            # Every old name keeps the file; a new name stays out unless already listed
            files[old] = targets[new]
            if new not in previous:
                given.add(new)
    for new in given:
        del files[new]
    dirs = {d for d in current.dirs if not any(r.match(d) for r in V2_ONLY)}
    for path in files:
        parts = path.split('/')[:-1]
        dirs |= {'/'.join(parts[: i + 1]) + '/' for i in range(len(parts))}
    return Tree(files, dirs)


def check_gate(legacy: Tree, previous: set[str], renames: list[tuple[str, str]]) -> None:
    purged = {old for old, new in renames if new == 'purge'}
    missing = sorted(
        p for p in previous if not p.endswith('/') and p not in legacy.files and p not in purged
    )
    if missing:
        listed = '\n  '.join(missing[:50])
        raise GateError(
            f'{len(missing)} file(s) of the previous legacy skeleton would disappear '
            f"(record them in the template's .renames.tsv):\n  {listed}"
        )


def legacy_md5(tree: Tree, root_data: dict[str, bytes]) -> str:
    """The md5 of the previous recipe: ``find -type f | md5sum | sort -k 2 | md5sum``."""
    contents = {p: e.data for p, e in tree.files.items()} | root_data
    lines = ''.join(
        f'{hashlib.md5(contents[p]).hexdigest()}  ./{p}\n'
        for p in sorted(contents, key=lambda p: p.encode())
    )
    return f'{hashlib.md5(lines.encode()).hexdigest()}  -\n'


def v2_tree(current: Tree, root_data: dict[str, bytes]) -> Tree:
    files = dict(current.files)
    for name in V2_ROOT_FILES:
        if name in root_data:
            data = root_data[name]
            files[name] = Entry(data, len(data), hashlib.md5(data).hexdigest())
    manifest = 'path\tsize\tmd5\n' + ''.join(
        f'{p}\t{"n/a" if e.size is None else e.size}\t{e.md5 or "n/a"}\n'
        for p, e in sorted(current.files.items(), key=lambda kv: kv[0].encode())
    )
    meta = {
        'SkeletonVersion': 2,
        'Manifest': '.templateflow/manifest.tsv',
        'Renames': 'renames.tsv',
    }
    for name, data in (
        ('.templateflow/manifest.tsv', manifest.encode()),
        ('.templateflow/skeleton.json', (json.dumps(meta, indent=2) + '\n').encode()),
    ):
        files[name] = Entry(data, len(data), hashlib.md5(data).hexdigest())
    return Tree(files, current.dirs | {'.templateflow/'})


def zip_bytes(tree: Tree) -> bytes:
    """A deterministic zip: sorted names, fixed dates and permissions."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as zf:
        for name in sorted(tree.names(), key=str.encode):
            info = zipfile.ZipInfo(name, date_time=ZIP_DATE)
            info.create_system = 3
            if name.endswith('/'):
                info.external_attr = (0o40755 << 16) | 0x10
                zf.writestr(info, b'')
                continue
            data = tree.files[name].data
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED if data else zipfile.ZIP_STORED
            zf.writestr(info, data, compresslevel=9)
    return buffer.getvalue()


def zip_contents(path: Path | None) -> dict[str, bytes] | None:
    if path is None or not path.exists():
        return None
    with zipfile.ZipFile(path) as zf:
        return {i.filename: zf.read(i) for i in zf.infolist()}


def build(root: Path, out: Path, previous: Path, previous_v2: Path | None = None) -> dict:
    root_data = root_files(root)
    renames = read_renames(root_data.get('renames.tsv'))
    current = archive(root)
    before = zip_contents(previous)
    if before is None:
        raise SystemExit(f'{previous}: the previous legacy skeleton is required')

    legacy = legacy_tree(root, current, renames, set(before))
    check_gate(legacy, set(before), renames)
    v2 = v2_tree(current, root_data)

    out.mkdir(parents=True, exist_ok=True)
    legacy_zip, v2_zip = zip_bytes(legacy), zip_bytes(v2)
    (out / f'{LEGACY}.zip').write_bytes(legacy_zip)
    (out / f'{LEGACY}.md5').write_text(legacy_md5(legacy, root_data))
    (out / f'{V2}.zip').write_bytes(v2_zip)
    (out / f'{V2}.md5').write_text(f'{hashlib.md5(v2_zip).hexdigest()}\n')

    shown = {old: new for old, new in renames if old in legacy.files}
    return {
        'legacy_changed': zip_contents(out / f'{LEGACY}.zip') != before,
        'v2_changed': zip_contents(out / f'{V2}.zip') != zip_contents(previous_v2),
        'legacy_files': len(legacy.files),
        'legacy_old_names': len(shown),
        'v2_files': len(v2.files),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('root', type=Path, help='the superdataset')
    parser.add_argument('out', type=Path, help='output directory')
    parser.add_argument('--previous', type=Path, required=True, help='current legacy zip')
    parser.add_argument('--previous-v2', type=Path, help='current v2 zip, if any')
    args = parser.parse_args(argv)
    try:
        summary = build(args.root, args.out, args.previous, args.previous_v2)
    except GateError as exc:
        print(exc, file=sys.stderr)
        return 1
    print(json.dumps(summary))
    return 0


if __name__ == '__main__':
    sys.exit(main())
