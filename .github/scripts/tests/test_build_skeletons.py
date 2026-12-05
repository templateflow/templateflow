"""Tests of build-skeletons.py (standard library only: python3 -m unittest)."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / 'build-skeletons.py'
spec = importlib.util.spec_from_file_location('build_skeletons', SCRIPT)
bs = importlib.util.module_from_spec(spec)
sys.modules['build_skeletons'] = bs
spec.loader.exec_module(bs)

ENV = {
    **os.environ,
    'GIT_AUTHOR_NAME': 'Test',
    'GIT_AUTHOR_EMAIL': 'test@example.com',
    'GIT_COMMITTER_NAME': 'Test',
    'GIT_COMMITTER_EMAIL': 'test@example.com',
    'GIT_CONFIG_GLOBAL': os.devnull,
    'GIT_CONFIG_SYSTEM': os.devnull,
}


def run(cwd: Path, *args: str) -> str:
    return subprocess.run(
        args, cwd=cwd, env=ENV, capture_output=True, text=True, check=True
    ).stdout.strip()


def annex_target(content: bytes, ext: str) -> str:
    """The symlink git-annex would commit for ``content``."""
    key = f'MD5E-s{len(content)}--{hashlib.md5(content).hexdigest()}{ext}'
    return f'.git/annex/objects/Xx/Yy/{key}/{key}'


class Archive:
    """A superdataset with templates as git repositories (annexed files as symlinks)."""

    def __init__(self, path: Path):
        self.root = path
        run(path, 'git', 'init', '-q', '-b', 'master')

    def commit_template(self, name: str, files: dict[str, bytes | None], annexed=()):
        """Make ``files`` the content of ``tpl-<name>`` (None removes a path)."""
        repo = self.root / f'tpl-{name}'
        if not repo.exists():
            repo.mkdir()
            run(repo, 'git', 'init', '-q', '-b', 'master')
        for rel, data in files.items():
            path = repo / rel
            if path.is_symlink() or path.exists():
                path.unlink()
            if data is None:
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            if rel in annexed:
                path.symlink_to(annex_target(data, ''.join(Path(rel).suffixes)))
            else:
                path.write_bytes(data)
        run(repo, 'git', 'add', '-A')
        run(repo, 'git', 'commit', '-q', '--allow-empty', '-m', 'update')
        sha = run(repo, 'git', 'rev-parse', 'HEAD')
        run(self.root, 'git', 'update-index', '--add', '--cacheinfo', f'160000,{sha},tpl-{name}')
        run(self.root, 'git', 'commit', '-q', '-m', f'update tpl-{name}')

    def commit_root(self, name: str, data: bytes):
        (self.root / name).write_bytes(data)
        run(self.root, 'git', 'add', name)
        run(self.root, 'git', 'commit', '-q', '-m', f'update {name}')


def names(path: Path) -> set[str]:
    with zipfile.ZipFile(path) as zf:
        return set(zf.namelist())


def read(path: Path, name: str) -> bytes:
    with zipfile.ZipFile(path) as zf:
        return zf.read(name)


T1W = b'T1w image data'
MASK = b'mask data'


class SkeletonTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        (self.tmp / 'root').mkdir()
        self.archive = Archive(self.tmp / 'root')
        self.archive.commit_template(
            'A',
            {
                'template_description.json': b'{"Name": "A"}\n',
                'tpl-A_res-01_T1w.nii.gz': T1W,
                'tpl-A_res-01_desc-brain_mask.nii.gz': MASK,
                'tpl-A_dseg.tsv': b'index\tname\n1\tx\n',
                'cohort-1/tpl-A_cohort-1_res-1_T1w.nii.gz': T1W,
                '.datalad/config': b'[datalad]\n',
            },
            annexed=(
                'tpl-A_res-01_T1w.nii.gz',
                'tpl-A_res-01_desc-brain_mask.nii.gz',
                'cohort-1/tpl-A_cohort-1_res-1_T1w.nii.gz',
            ),
        )
        self.archive.commit_root('README.md', b'# TemplateFlow\n')
        self.n = 0
        self.previous = self.build_previous()

    def tearDown(self):
        self._tmp.cleanup()

    def build(self, previous: Path, previous_v2: Path | None = None) -> tuple[dict, Path]:
        self.n += 1
        out = self.tmp / f'out{self.n}'
        summary = bs.build(self.archive.root, out, previous, previous_v2)
        return summary, out

    def build_previous(self) -> Path:
        """The skeleton the previous recipe would publish (find, cp, touch, zip -r)."""
        current = bs.archive(self.archive.root)
        path = self.tmp / 'previous.zip'
        path.write_bytes(bs.zip_bytes(current))
        return path

    def rename(self, rows: str):
        self.archive.commit_root('renames.tsv', b'old_path\tnew_path\n' + rows.encode())

    def test_without_renames_matches_the_previous_recipe(self):
        summary, out = self.build(self.previous)
        self.assertFalse(summary['legacy_changed'])
        self.assertEqual(names(out / 'templateflow-skel.zip'), names(self.previous))
        self.assertNotIn('tpl-A/.datalad/config', names(out / 'templateflow-skel.zip'))
        self.assertEqual(read(out / 'templateflow-skel.zip', 'tpl-A/tpl-A_res-01_T1w.nii.gz'), b'')
        self.assertEqual((out / 'templateflow-skel.md5').read_text(), self.shell_md5())

    def shell_md5(self) -> str:
        """The .md5 of the previous workflow, run on a checkout of the archive."""
        skel = self.tmp / 'skel'
        script = (
            'set -e; cd "$1"; '
            'find . -type d -not -path "*/\\.*" -exec mkdir -p "$2/{}" \\; ; '
            'for i in $( find . -type f -not -path "*/\\.*" ); do cp $i "$2/${i:2}"; done; '
            'find . -type l -not -path "*/\\.*" -exec touch "$2/{}" \\; ; '
            'cd "$2"; find . -type f -exec md5sum {} \\; | sort -k 2 | md5sum'
        )
        env = {**ENV, 'LC_ALL': 'C.UTF-8'}
        return subprocess.run(
            ['bash', '-c', script, '_', str(self.archive.root), str(skel)],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    def test_new_rename_keeps_the_old_name(self):
        self.archive.commit_template(
            'A',
            {'tpl-A_res-01_T1w.nii.gz': None, 'tpl-A_res-1_T1w.nii.gz': T1W},
            annexed=('tpl-A_res-1_T1w.nii.gz',),
        )
        self.rename('tpl-A/tpl-A_res-01_T1w.nii.gz\ttpl-A/tpl-A_res-1_T1w.nii.gz\n')
        summary, out = self.build(self.previous)
        legacy, v2 = names(out / 'templateflow-skel.zip'), names(out / 'templateflow-skel-v2.zip')
        self.assertFalse(summary['legacy_changed'])
        self.assertIn('tpl-A/tpl-A_res-01_T1w.nii.gz', legacy)
        self.assertNotIn('tpl-A/tpl-A_res-1_T1w.nii.gz', legacy)
        self.assertIn('tpl-A/tpl-A_res-1_T1w.nii.gz', v2)
        self.assertNotIn('tpl-A/tpl-A_res-01_T1w.nii.gz', v2)
        manifest = read(out / 'templateflow-skel-v2.zip', '.templateflow/manifest.tsv').decode()
        self.assertIn(
            f'tpl-A/tpl-A_res-1_T1w.nii.gz\t{len(T1W)}\t{hashlib.md5(T1W).hexdigest()}', manifest
        )
        self.assertIn('renames.tsv', v2)

    def test_shipped_rename_keeps_the_new_name(self):
        self.archive.commit_template(
            'A',
            {'tpl-A_dseg.tsv': None, 'tpl-A_seg-aparc_dseg.tsv': b'index\tname\n1\tx\n'},
        )
        shipped = self.build_previous()  # the new name was already published
        self.rename('tpl-A/tpl-A_dseg.tsv\ttpl-A/tpl-A_seg-aparc_dseg.tsv\n')
        summary, out = self.build(shipped)
        legacy = names(out / 'templateflow-skel.zip')
        self.assertFalse(summary['legacy_changed'])
        self.assertIn('tpl-A/tpl-A_seg-aparc_dseg.tsv', legacy)
        self.assertNotIn('tpl-A/tpl-A_dseg.tsv', legacy)

    def test_merged_renames_keep_every_old_name(self):
        """Two old names of one file (a copy merged into it) both stay listed."""
        self.archive.commit_template(
            'A',
            {'tpl-A_res-01_desc-copy_T1w.nii.gz': T1W},
            annexed=('tpl-A_res-01_desc-copy_T1w.nii.gz',),
        )
        previous = self.build_previous()
        self.archive.commit_template(
            'A',
            {
                'tpl-A_res-01_T1w.nii.gz': None,
                'tpl-A_res-01_desc-copy_T1w.nii.gz': None,
                'tpl-A_res-1_T1w.nii.gz': T1W,
            },
            annexed=('tpl-A_res-1_T1w.nii.gz',),
        )
        self.rename(
            'tpl-A/tpl-A_res-01_T1w.nii.gz\ttpl-A/tpl-A_res-1_T1w.nii.gz\n'
            'tpl-A/tpl-A_res-01_desc-copy_T1w.nii.gz\ttpl-A/tpl-A_res-1_T1w.nii.gz\n'
        )
        summary, out = self.build(previous)
        legacy = names(out / 'templateflow-skel.zip')
        self.assertFalse(summary['legacy_changed'])
        self.assertIn('tpl-A/tpl-A_res-01_T1w.nii.gz', legacy)
        self.assertIn('tpl-A/tpl-A_res-01_desc-copy_T1w.nii.gz', legacy)
        self.assertNotIn('tpl-A/tpl-A_res-1_T1w.nii.gz', legacy)

    def test_merged_into_a_listed_file(self):
        """A copy merged into a file that keeps its name stays listed, and so does the file."""
        self.archive.commit_template('A', {'tpl-A_desc-copy_dseg.tsv': b'index\tname\n1\tx\n'})
        previous = self.build_previous()
        self.archive.commit_template('A', {'tpl-A_desc-copy_dseg.tsv': None})
        self.rename('tpl-A/tpl-A_desc-copy_dseg.tsv\ttpl-A/tpl-A_dseg.tsv\n')
        summary, out = self.build(previous)
        legacy = names(out / 'templateflow-skel.zip')
        self.assertFalse(summary['legacy_changed'])
        self.assertIn('tpl-A/tpl-A_dseg.tsv', legacy)
        self.assertEqual(
            read(out / 'templateflow-skel.zip', 'tpl-A/tpl-A_desc-copy_dseg.tsv'),
            b'index\tname\n1\tx\n',
        )

    def test_removed_file_is_still_listed(self):
        self.archive.commit_template('A', {'tpl-A_dseg.tsv': None})
        self.rename('tpl-A/tpl-A_dseg.tsv\tn/a\n')
        summary, out = self.build(self.previous)
        self.assertFalse(summary['legacy_changed'])
        self.assertEqual(
            read(out / 'templateflow-skel.zip', 'tpl-A/tpl-A_dseg.tsv'), b'index\tname\n1\tx\n'
        )
        self.assertNotIn('tpl-A/tpl-A_dseg.tsv', names(out / 'templateflow-skel-v2.zip'))

    def test_purged_file_is_dropped(self):
        self.archive.commit_template('A', {'tpl-A_res-01_desc-brain_mask.nii.gz': None})
        self.rename('tpl-A/tpl-A_res-01_desc-brain_mask.nii.gz\tpurge\n')
        summary, out = self.build(self.previous)
        self.assertTrue(summary['legacy_changed'])
        self.assertNotIn(
            'tpl-A/tpl-A_res-01_desc-brain_mask.nii.gz', names(out / 'templateflow-skel.zip')
        )

    def test_unrecorded_removal_fails(self):
        self.archive.commit_template('A', {'tpl-A_res-01_desc-brain_mask.nii.gz': None})
        with self.assertRaises(bs.GateError) as ctx:
            self.build(self.previous)
        self.assertIn('tpl-A/tpl-A_res-01_desc-brain_mask.nii.gz', str(ctx.exception))

    def test_v2_only_files_stay_out_of_legacy(self):
        self.archive.commit_template(
            'A',
            {
                'tpl-A_atlases.tsv': b'atlas\tname\n',
                'tpl-A_cohorts.tsv': b'cohort_id\n',
                'atlas-Smith2020_description.json': b'{}',
                'docs/atlases/Smith2020.md': b'# Smith2020\n',
                'README.md': b'# A\n',
            },
        )
        summary, out = self.build(self.previous)
        legacy, v2 = names(out / 'templateflow-skel.zip'), names(out / 'templateflow-skel-v2.zip')
        self.assertEqual(legacy - names(self.previous), {'tpl-A/README.md'})
        self.assertTrue(
            {'tpl-A/tpl-A_atlases.tsv', 'tpl-A/docs/atlases/Smith2020.md', 'tpl-A/docs/'} <= v2
        )
        self.assertTrue(summary['legacy_changed'])

    def test_v2_is_deterministic(self):
        _, first = self.build(self.previous)
        summary, second = self.build(self.previous, first / 'templateflow-skel-v2.zip')
        self.assertEqual(
            (first / 'templateflow-skel-v2.zip').read_bytes(),
            (second / 'templateflow-skel-v2.zip').read_bytes(),
        )
        self.assertFalse(summary['v2_changed'])
        digest = hashlib.md5((second / 'templateflow-skel-v2.zip').read_bytes()).hexdigest()
        self.assertEqual((second / 'templateflow-skel-v2.md5').read_text(), f'{digest}\n')
        meta = json.loads(read(second / 'templateflow-skel-v2.zip', '.templateflow/skeleton.json'))
        self.assertEqual(meta['SkeletonVersion'], 2)

    def test_annex_key(self):
        self.assertEqual(
            bs.stub(b'../.git/annex/objects/a/b/MD5E-s5--' + b'0' * 32 + b'.nii.gz').size, 5
        )
        self.assertIsNone(bs.stub(b'../other/file.nii.gz').md5)

    def test_cli_reports_gate_failures(self):
        self.archive.commit_template('A', {'tpl-A_dseg.tsv': None})
        stderr = io.StringIO()
        from contextlib import redirect_stderr

        with redirect_stderr(stderr):
            code = bs.main(
                [str(self.archive.root), str(self.tmp / 'cli'), '--previous', str(self.previous)]
            )
        self.assertEqual(code, 1)
        self.assertIn('tpl-A/tpl-A_dseg.tsv', stderr.getvalue())


if __name__ == '__main__':
    unittest.main()
