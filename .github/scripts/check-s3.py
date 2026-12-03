#!/usr/bin/env python3
"""Check that S3 serves the Archive, and every file released clients list.

Compares the public bucket listing (anonymous ListObjectsV2, one request per 1000 keys)
with:

1. every visible file of each registered template, at the commit the superdataset
   records: listed, with the md5 of its annex key or git content as ETag (size only for
   multipart uploads);
2. the old paths of ``renames.tsv``: listed (renamed and removed files stay served),
   except purged paths, which must be gone;
3. with ``--clients REPO`` (a python-client clone with its tags): every file of the
   skeleton bundled in each release, except the accepted losses in
   ``s3-accepted-missing.txt``.

Usage: check-s3.py ROOT [--clients REPO] [--bucket URL]

ROOT is the superdataset with its templates checked out as git repositories. Exits with
1 if a check fails. In GitHub Actions, problems become error annotations and the
``errors`` output (a Markdown list) for the issue the workflow opens. Standard library
only.
"""

from __future__ import annotations

import argparse
import importlib.util
import io
import os
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path
from urllib.error import URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

HERE = Path(__file__).parent
BUCKET = 'https://templateflow.s3.amazonaws.com'
ACCEPTED = HERE / 's3-accepted-missing.txt'
S3_NS = {'s3': 'http://s3.amazonaws.com/doc/2006-03-01/'}
RELEASE = re.compile(r'^[0-9]+\.[0-9]+\.[0-9]+((rc|a|b)[0-9]+)?$')


def _builder():
    spec = importlib.util.spec_from_file_location('build_skeletons', HERE / 'build-skeletons.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules['build_skeletons'] = module
    spec.loader.exec_module(module)
    return module


bs = _builder()


def fetch(url: str, attempts: int = 4) -> bytes:
    for attempt in range(attempts):
        try:
            with urlopen(
                Request(url, headers={'User-Agent': 'templateflow-check-s3'}), timeout=60
            ) as r:
                return r.read()
        except (URLError, TimeoutError):
            if attempt == attempts - 1:
                raise
            time.sleep(2**attempt)
    raise AssertionError('unreachable')


def listing(bucket: str, prefix: str) -> dict[str, tuple[str, int]]:
    """Keys under ``prefix``: key -> (ETag, size)."""
    keys, token = {}, None
    while True:
        query = {'list-type': '2', 'prefix': prefix}
        if token:
            query['continuation-token'] = token
        root = ET.fromstring(fetch(f'{bucket}/?{urlencode(query)}'))
        for item in root.findall('s3:Contents', S3_NS):
            etag = item.findtext('s3:ETag', '', S3_NS).strip('"')
            keys[item.findtext('s3:Key', '', S3_NS)] = (
                etag,
                int(item.findtext('s3:Size', '0', S3_NS)),
            )
        if root.findtext('s3:IsTruncated', 'false', S3_NS) != 'true':
            return keys
        token = root.findtext('s3:NextContinuationToken', None, S3_NS)


def content_problem(entry, listed: tuple[str, int]) -> str | None:
    """Why the S3 object does not hold ``entry``, if it does not."""
    etag, size = listed
    if entry.size is not None and size != entry.size:
        return f'size {size} on S3, {entry.size} in the Archive'
    if entry.md5 and '-' not in etag and etag != entry.md5:
        return f'ETag {etag} on S3, md5 {entry.md5} in the Archive'
    return None


def released_skeletons(repo: Path) -> dict[str, set[str]]:
    """Files of the skeleton bundled in each python-client release: path -> releases."""
    tags = subprocess.run(
        ['git', '-C', str(repo), 'tag'], capture_output=True, text=True, check=True
    ).stdout.split()
    listed: dict[str, set[str]] = defaultdict(set)
    for tag in tags:
        if not RELEASE.match(tag):
            continue
        blob = subprocess.run(
            ['git', '-C', str(repo), 'show', f'{tag}:templateflow/conf/templateflow-skel.zip'],
            capture_output=True,
        )
        if blob.returncode != 0:
            continue
        with zipfile.ZipFile(io.BytesIO(blob.stdout)) as zf:
            for name in zf.namelist():
                if not name.endswith('/'):
                    listed[name].add(tag)
    return listed


def accepted_missing(path: Path) -> set[str]:
    lines = (line.split('#', 1)[0].strip() for line in path.read_text().splitlines())
    return {line for line in lines if line}


def check(
    root: Path, bucket: str = BUCKET, clients: Path | None = None, accepted: Path = ACCEPTED
) -> list[str]:
    """Problems found, as ``path: message``."""
    current = bs.archive(root)
    root_data = bs.root_files(root)
    renames = bs.read_renames(root_data.get('renames.tsv'))
    released = released_skeletons(clients) if clients else {}

    prefixes = {p.split('/', 1)[0] for p in [*current.files, *released] if '/' in p}
    objects: dict[str, tuple[str, int]] = {}
    for prefix in sorted(prefixes):
        objects |= listing(bucket, f'{prefix}/')

    problems = []
    counts: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for path, entry in sorted(current.files.items()):
        template = path.split('/', 1)[0]
        counts[template][1] += 1
        if path not in objects:
            problems.append(f'{path}: not on S3')
        elif why := content_problem(entry, objects[path]):
            problems.append(f'{path}: {why}')
        else:
            counts[template][0] += 1

    for old, new in renames:
        if new == 'purge':
            if old in objects:
                problems.append(f'{old}: purged in renames.tsv, but still on S3')
            continue
        if old not in objects:
            problems.append(f'{old}: old path in renames.tsv ({new}), not on S3')
        elif new != 'n/a' and new in current.files:
            if why := content_problem(current.files[new], objects[old]):
                problems.append(f'{old}: old path of {new}: {why}')

    if released:
        lost = accepted_missing(accepted)
        purged = {old for old, new in renames if new == 'purge'}
        for path, tags in sorted(released.items()):
            if path not in objects and path not in lost and path not in purged:
                versions = sorted(tags, key=_version)
                span = versions[0] if len(versions) == 1 else f'{versions[0]} to {versions[-1]}'
                problems.append(f'{path}: listed by released clients ({span}), not on S3')
        for path in sorted(lost & set(objects)):
            print(f'note: {path} is listed as lost, but S3 serves it again')

    for template, (ok, total) in sorted(counts.items()):
        print(f'{template}: {ok}/{total} {"OK" if ok == total else "ERROR"}')
    print(f'Old paths in renames.tsv: {len(renames)}')
    if released:
        print(f'Paths listed by released clients: {len(released)}')
    return problems


def _version(tag: str) -> tuple:
    return tuple(int(x) if x.isdigit() else x for x in re.split(r'(\d+)', tag) if x)


def report(problems: list[str]) -> None:
    if not problems:
        print('\nDone. No problems found.')
        return
    in_actions = os.environ.get('GITHUB_ACTIONS') == 'true'
    print()
    for problem in problems:
        path, message = problem.split(': ', 1)
        print(f'::error file={path}::{message}' if in_actions else f'  [ERROR] {problem}')
    if output := os.environ.get('GITHUB_OUTPUT'):
        lines = []
        for problem in problems[:200]:
            path, message = problem.split(': ', 1)
            lines.append(f'- [`{path}`]({BUCKET}/{quote(path)}): {message}')
        if len(problems) > 200:
            lines.append(f'- ... and {len(problems) - 200} more')
        with open(output, 'a') as fh:
            fh.write('errors<<EOF\n' + '\n'.join(lines) + '\nEOF\n')
    print(f'\nDone. {len(problems)} problem(s) found.')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('root', type=Path, nargs='?', default=Path('.'), help='the superdataset')
    parser.add_argument('--clients', type=Path, help='python-client clone with its tags')
    parser.add_argument('--bucket', default=BUCKET)
    args = parser.parse_args(argv)
    problems = check(args.root, args.bucket, args.clients)
    report(problems)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
