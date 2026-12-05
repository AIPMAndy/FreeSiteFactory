#!/usr/bin/env python3
"""Offline Direct Upload package for a reviewed, self-contained HTML tool."""
import argparse
import hashlib
import io
import re
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

MAX = 25 * 1024 * 1024
# Known defective FreeJSONL snapshots: retain for review, never package for a new deployment.
BLOCKED_BLOBS = {'59ec1add782061cce7631fe94f15aa3bd2f5a2e5', 'e5046e5114826a111079720a1fdc4e5c1434be02'}
CANONICAL = re.compile(rb'<link rel="canonical" href="([^"<>]+)">')
TARGET = re.compile(r'https://[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.pages\.dev/')


def blob_sha(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def package(source, expected, target):
    if expected in BLOCKED_BLOBS:
        raise ValueError('Known defective source; prepare and review the FreeJSONL fix first')
    if not re.fullmatch(r'[0-9a-f]{40}', expected) or blob_sha(source) != expected:
        raise ValueError('Source does not match the reviewed Git blob')
    if not TARGET.fullmatch(target):
        raise ValueError('Use the assigned production pages.dev root URL, not a preview or custom domain')
    if not source or len(source) > MAX:
        raise ValueError('Invalid source size')
    source.decode('utf-8')
    matches = list(CANONICAL.finditer(source))
    if len(matches) != 1:
        raise ValueError('Expected one exact factory-style canonical link')
    m = matches[0]
    html = source[:m.start(1)] + target.encode('ascii') + source[m.end(1):]
    if len(html) > MAX:
        raise ValueError('Output exceeds asset size limit')
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
               '<url><loc>' + target + '</loc></url></urlset>\n').encode()
    out = io.BytesIO()
    with ZipFile(out, 'w') as archive:
        for name, data in [('index.html', html), ('sitemap.xml', sitemap)]:
            archive.writestr(ZipInfo(name, (1980, 1, 1, 0, 0, 0)), data, ZIP_DEFLATED)
    return out.getvalue(), blob_sha(html)


def self_test():
    source = b'<link rel="canonical" href="https://old.invalid/tool/"><h1>Tool</h1>'
    target = 'https://fixture-only.pages.dev/'
    expected = blob_sha(source)
    payload, deployed_sha = package(source, expected, target)
    with ZipFile(io.BytesIO(payload)) as z:
        assert z.namelist() == ['index.html', 'sitemap.xml']
        assert z.testzip() is None
        html = z.read('index.html')
        assert html == source.replace(b'https://old.invalid/tool/', target.encode())
        assert blob_sha(html) == deployed_sha
        assert target.encode() in z.read('sitemap.xml')
    assert package(source, expected, target)[0] == payload
    for bad, sha, url in [(source+b'x', expected, target), (source, expected, target+'tool/'),
                          (source, expected, 'https://preview.fixture-only.pages.dev/'),
                          (source, expected, 'https://example.com/'),
                          (source*2, blob_sha(source*2), target),
                          (b'<h1>Missing</h1>', blob_sha(b'<h1>Missing</h1>'), target)]:
        try:
            package(bad, sha, url)
        except ValueError:
            continue
        raise AssertionError('Invalid input accepted')
    for blocked in BLOCKED_BLOBS:
        try:
            package(source, blocked, target)
        except ValueError as exc:
            assert 'Known defective source' in str(exc)
        else:
            raise AssertionError('Known defective blob accepted')
    print('PASS: deterministic two-file ZIP, canonical-only rewrite, sitemap, output hash, six rejection cases, known-defect gate')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', nargs='?', type=Path)
    p.add_argument('expected_blob', nargs='?')
    p.add_argument('target', nargs='?')
    p.add_argument('output', nargs='?', type=Path)
    p.add_argument('--self-test', action='store_true')
    a = p.parse_args()
    if a.self_test:
        self_test()
        return
    if not all((a.source, a.expected_blob, a.target, a.output)):
        p.error('source, expected_blob, target, output required')
    if a.source.is_symlink() or not a.source.is_file() or a.source.stat().st_size > MAX:
        raise ValueError('Expected a regular reviewed HTML file within the size limit')
    payload, sha = package(a.source.read_bytes(), a.expected_blob, a.target)
    with a.output.open('xb') as f:
        f.write(payload)
    print('BUILT, NOT DEPLOYED; expected index Git blob: ' + sha)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError) as exc:
        print('BLOCKED: ' + str(exc), file=sys.stderr)
        sys.exit(1)
