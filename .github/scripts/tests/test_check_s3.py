"""Tests of check-s3.py against a local stand-in for the bucket listing."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import sys
import tempfile
import threading
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).parent))
from test_build_skeletons import MASK, T1W, Archive, run  # noqa: E402

SCRIPT = Path(__file__).parents[1] / 'check-s3.py'
spec = importlib.util.spec_from_file_location('check_s3', SCRIPT)
cs = importlib.util.module_from_spec(spec)
sys.modules['check_s3'] = cs
spec.loader.exec_module(cs)

DSEG = b'index\tname\n1\tx\n'
DESC = b'{"Name": "A"}\n'


class Bucket(BaseHTTPRequestHandler):
    """ListObjectsV2 over ``objects`` (key -> (etag, size)), two keys per page."""

    objects: dict[str, tuple[str, int]] = {}

    def do_GET(self):  # noqa: N802
        query = parse_qs(urlparse(self.path).query)
        prefix = query.get('prefix', [''])[0]
        start = int(query.get('continuation-token', ['0'])[0])
        keys = sorted(k for k in self.objects if k.startswith(prefix))
        page = keys[start : start + 2]
        truncated = start + 2 < len(keys)
        body = ''.join(
            f'<Contents><Key>{escape(k)}</Key><ETag>"{self.objects[k][0]}"</ETag>'
            f'<Size>{self.objects[k][1]}</Size></Contents>'
            for k in page
        )
        token = f'<NextContinuationToken>{start + 2}</NextContinuationToken>' if truncated else ''
        xml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'
            f'<IsTruncated>{str(truncated).lower()}</IsTruncated>{token}{body}'
            '</ListBucketResult>'
        ).encode()
        self.send_response(200)
        self.send_header('Content-Length', str(len(xml)))
        self.end_headers()
        self.wfile.write(xml)

    def log_message(self, *args):
        pass


def obj(data: bytes) -> tuple[str, int]:
    return hashlib.md5(data).hexdigest(), len(data)


class CheckS3Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Bucket)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.bucket = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        (self.tmp / 'root').mkdir()
        self.archive = Archive(self.tmp / 'root')
        self.archive.commit_template(
            'A',
            {
                'template_description.json': DESC,
                'tpl-A_res-1_T1w.nii.gz': T1W,
                'tpl-A_dseg.tsv': DSEG,
            },
            annexed=('tpl-A_res-1_T1w.nii.gz',),
        )
        Bucket.objects = {
            'tpl-A/template_description.json': obj(DESC),
            'tpl-A/tpl-A_res-1_T1w.nii.gz': obj(T1W),
            'tpl-A/tpl-A_dseg.tsv': obj(DSEG),
            'tpl-A/.datalad/config': obj(b'x'),
        }

    def tearDown(self):
        self._tmp.cleanup()

    def check(self, clients: Path | None = None, **kwargs) -> list[str]:
        return cs.check(self.archive.root, self.bucket, clients, **kwargs)

    def test_complete(self):
        self.assertEqual(self.check(), [])

    def test_missing_file(self):
        del Bucket.objects['tpl-A/tpl-A_dseg.tsv']
        self.assertEqual(self.check(), ['tpl-A/tpl-A_dseg.tsv: not on S3'])

    def test_wrong_content(self):
        Bucket.objects['tpl-A/tpl-A_res-1_T1w.nii.gz'] = obj(MASK[: len(T1W)].ljust(len(T1W)))
        (problem,) = self.check()
        self.assertIn('ETag', problem)

    def test_multipart_upload_compares_size(self):
        Bucket.objects['tpl-A/tpl-A_res-1_T1w.nii.gz'] = ('0' * 32 + '-2', len(T1W))
        self.assertEqual(self.check(), [])
        Bucket.objects['tpl-A/tpl-A_res-1_T1w.nii.gz'] = ('0' * 32 + '-2', len(T1W) + 1)
        self.assertIn('size', self.check()[0])

    def test_renames(self):
        self.archive.commit_root(
            'renames.tsv',
            b'old_path\tnew_path\n'
            b'tpl-A/tpl-A_res-01_T1w.nii.gz\ttpl-A/tpl-A_res-1_T1w.nii.gz\n'
            b'tpl-A/tpl-A_old.tsv\tn/a\n'
            b'tpl-A/tpl-A_bad.tsv\tpurge\n',
        )
        self.assertEqual(
            sorted(self.check()),
            [
                'tpl-A/tpl-A_old.tsv: old path in renames.tsv (n/a), not on S3',
                'tpl-A/tpl-A_res-01_T1w.nii.gz: old path in renames.tsv '
                '(tpl-A/tpl-A_res-1_T1w.nii.gz), not on S3',
            ],
        )
        Bucket.objects |= {
            'tpl-A/tpl-A_res-01_T1w.nii.gz': obj(T1W),
            'tpl-A/tpl-A_old.tsv': obj(b'old'),
            'tpl-A/tpl-A_bad.tsv': obj(b'bad'),
        }
        self.assertEqual(
            self.check(), ['tpl-A/tpl-A_bad.tsv: purged in renames.tsv, but still on S3']
        )

    def test_released_clients(self):
        clients = self.tmp / 'client'
        (clients / 'templateflow' / 'conf').mkdir(parents=True)
        run(clients, 'git', 'init', '-q', '-b', 'master')
        for tag, names in (
            ('0.4.1', ['tpl-A/', 'tpl-A/tpl-A_dseg.tsv', 'tpl-A/tpl-A_gone.tsv']),
            ('25.1.1', ['tpl-A/', 'tpl-A/tpl-A_dseg.tsv']),
        ):
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, 'w') as zf:
                for name in names:
                    zf.writestr(name, b'')
            (clients / 'templateflow/conf/templateflow-skel.zip').write_bytes(buffer.getvalue())
            run(clients, 'git', 'add', '-A')
            run(clients, 'git', 'commit', '-q', '-m', tag)
            run(clients, 'git', 'tag', tag)
        run(clients, 'git', 'tag', 'not-a-release')
        self.assertEqual(
            self.check(clients),
            ['tpl-A/tpl-A_gone.tsv: listed by released clients (0.4.1), not on S3'],
        )
        accepted = self.tmp / 'accepted.txt'
        accepted.write_text('# lost\ntpl-A/tpl-A_gone.tsv  # 0.4.1\n')
        self.assertEqual(self.check(clients, accepted=accepted), [])

    def test_hidden_files_are_not_expected(self):
        del Bucket.objects['tpl-A/.datalad/config']
        self.assertEqual(self.check(), [])


if __name__ == '__main__':
    unittest.main()
