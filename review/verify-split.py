#!/usr/bin/env python3
"""Check a reviewed FreeJSONL split release, never infer LIVE from HTTP alone."""
import argparse
import hashlib
import json
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

FILES = {
    'index.html': {'text/html'},
    'editor.js': {'text/javascript', 'application/javascript', 'application/x-javascript'},
    'editor.css': {'text/css'},
    'icon.svg': {'image/svg+xml'},
    'preview.png': {'image/png'},
}
MAX_BYTES = 2 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


def verify(base, manifest, opener=None):
    p = urlsplit(base)
    if (p.scheme != 'https' or not p.hostname or p.username or p.password
            or p.query or p.fragment or not p.path.endswith('/')
            or not re.fullmatch(r'/(?:[A-Za-z0-9_-]+/)*', p.path)
            or p.geturl() != base):
        raise ValueError('Use the exact HTTPS directory URL')
    if (not isinstance(manifest, dict) or set(manifest) != set(FILES)
            or not all(isinstance(v, str) and re.fullmatch(r'[0-9a-f]{40}', v)
                       for v in manifest.values())):
        raise ValueError('Manifest must contain all five named files and their Git blob SHAs')
    opener = opener or build_opener(NoRedirect())
    report = {'url': base, 'status': 'UNVERIFIED', 'checks': [],
              'browser_test': 'REQUIRED', 'traffic': 'unknown'}
    # Re-read entry HTML after assets to catch a deployment changing during inspection.
    # This is a sampled byte check, not an atomic deployment guarantee.
    for name in [*FILES, 'index.html']:
        url = base if name == 'index.html' else base + name
        row = {'file': name, 'url': url, 'expected_blob': manifest[name]}
        report['checks'].append(row)
        try:
            req = Request(url, headers={'User-Agent': 'AndySiteFactory/1.0',
                                        'Accept-Encoding': 'identity', 'Cache-Control': 'no-cache'})
            with opener.open(req, timeout=15) as res:
                row['http_status'] = res.status
                if (res.status != 200 or res.geturl() != url
                        or res.headers.get_content_type() not in FILES[name]):
                    row['reason'] = 'Unexpected status, redirect or MIME type'
                else:
                    data = res.read(MAX_BYTES + 1)
                    if len(data) > MAX_BYTES:
                        row['reason'] = 'Response exceeds verification limit'
                    else:
                        row['observed_blob'] = blob(data)
                        if row['observed_blob'] != manifest[name]:
                            row['reason'] = 'Delivered bytes differ from reviewed blob'
        except HTTPError as exc:
            row.update(http_status=exc.code, reason='HTTP error or redirect')
        except (URLError, TimeoutError, OSError) as exc:
            row['reason'] = 'Network verification unavailable: ' + str(exc)
        if 'reason' in row:
            return report
    report['status'] = 'HTTP_VERIFIED'
    return report


def self_test():
    from email.message import Message
    from io import BytesIO
    from unittest.mock import Mock
    base = 'https://example.com/tool/'
    bodies = {name: name.encode() for name in FILES}
    manifest = {name: blob(data) for name, data in bodies.items()}
    assert blob(b'hello\n') == 'ce013625030ba8dba906f756967f9e9ca394464a'

    def fixture(bad=None, mode=None):
        seen = []
        def open_(request, timeout):
            url = request.full_url
            name = 'index.html' if url == base else url.removeprefix(base)
            seen.append(name)
            hit = len(seen) == bad
            if hit and mode == 'dns':
                raise URLError('offline')
            if hit and mode == 'http':
                raise HTTPError(url, 302, 'redirect', {}, None)
            data = bodies[name]
            if hit and mode == 'stale':
                data = b'stale'
            if hit and mode == 'size':
                data = b'x' * (MAX_BYTES + 1)
            response = BytesIO(data)
            response.status = 404 if hit and mode == 'status' else 200
            response.geturl = lambda: base + 'login' if hit and mode == 'redirect' else url
            response.headers = Message()
            response.headers['Content-Type'] = ('text/plain' if hit and mode == 'mime'
                                                 else sorted(FILES[name])[0])
            return response
        return Mock(open=Mock(side_effect=open_)), seen

    opener, seen = fixture()
    assert verify(base, manifest, opener)['status'] == 'HTTP_VERIFIED'
    assert seen == [*FILES, 'index.html']
    for bad, mode in [(2, 'stale'), (3, 'stale'), (4, 'stale'), (5, 'stale'),
                      (6, 'stale'), (2, 'mime'), (3, 'redirect'), (1, 'dns'),
                      (2, 'http'), (3, 'status'), (5, 'size')]:
        opener, seen = fixture(bad, mode)
        result = verify(base, manifest, opener)
        assert result['status'] == 'UNVERIFIED' and len(seen) == bad
        assert result['checks'][-1]['reason']
    for url, m in [(base + '?x=1', manifest), (base.replace('https:', 'http:'), manifest),
                   (base.replace('example.com', 'user@example.com'), manifest),
                   (base, {}), (base, {**manifest, 'editor.js': 'bad'}),
                   (base, {**manifest, '../other.js': '0' * 40})]:
        opener, seen = fixture()
        try:
            verify(url, m, opener)
        except ValueError:
            assert not seen
        else:
            raise AssertionError('Invalid manifest or URL accepted')
    print('PASS: 18 cases — exact five assets and repeat HTML, skew, MIME, redirects, HTTP, DNS, size and input guards')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', nargs='?')
    parser.add_argument('manifest', nargs='?')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.url or not args.manifest:
        parser.error('url and manifest JSON file are required')
    try:
        with open(args.manifest, encoding='utf-8') as f:
            report = verify(args.url, json.load(f))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    return 0 if report['status'] == 'HTTP_VERIFIED' else 1


if __name__ == '__main__':
    sys.exit(main())
