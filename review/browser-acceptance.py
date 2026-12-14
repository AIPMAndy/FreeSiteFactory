"""FreeJSONL acceptance for an exact reviewed, self-contained HTML artifact.
Requires an existing Playwright and Chromium installation; installs nothing.
Offline mode cannot establish LIVE. Public mode requires an authorized network.
Only synthetic inputs are used. No deployment or account changes are performed.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect


def blob_sha(raw):
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()


def main():
    # Python -O / PYTHONOPTIMIZE removes release-critical assert checks.
    if not __debug__:
        raise SystemExit("Refusing optimized Python: release acceptance requires assertions")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('html', type=Path)
    ap.add_argument('sha', help='Expected Git blob SHA (not commit SHA)')
    ap.add_argument('--public-url', help='Exact authorized HTTPS canonical URL; omit for offline')
    ap.add_argument('--chromium', default='/usr/bin/chromium')
    args = ap.parse_args()
    raw = args.html.read_bytes()
    sha = blob_sha(raw)
    if sha != args.sha:
        ap.error(f'Artifact mismatch: {sha}')
    url = args.public_url
    if url:
        u = urlsplit(url)
        if u.scheme != 'https' or not u.hostname or u.username or u.password or u.query or u.fragment:
            ap.error('Use the exact public HTTPS URL without credentials, query or fragment')
    passed, errors, requests = [], [], []
    mode = 'public' if url else 'offline'
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.chromium, headless=True)
        try:
            ctx = browser.new_context(viewport={'width': 1280, 'height': 800}, service_workers='block')
            page = ctx.new_page()
            page.set_default_timeout(5000)
            page.on('pageerror', lambda e: errors.append(str(e)))
            # This pilot is a self-contained HTML document. Record and block any
            # attempted subrequest, including redirects, rather than allow data out.
            def guard(route):
                req = route.request
                if url and req.url == url and req.is_navigation_request() and req.resource_type == 'document' and req.method == 'GET' and not req.redirected_from and not requests:
                    requests.append({'method': req.method, 'url': req.url, 'allowed': True})
                    route.continue_()
                else:
                    requests.append({'method': req.method, 'url': req.url, 'allowed': False})
                    route.abort()
            page.route('**/*', guard)
            if url:
                response = page.goto(url, wait_until='domcontentloaded', timeout=15000)
                assert response and response.status == 200 and page.url == url, 'Unexpected public response'
                assert blob_sha(response.body()) == sha, 'Delivered HTML differs from reviewed artifact'
                assert page.evaluate('isSecureContext'), 'Not a secure context'
                expect(page.locator('link[rel="canonical"]')).to_have_attribute('href', url)
                passed.append('anonymous HTTPS, exact HTML and canonical')
            else:
                page.set_content(raw.decode('utf-8'), wait_until='domcontentloaded')
            inp, out = page.locator('#input'), page.locator('#output')
            download, copy = page.locator('#download'), page.locator('#copy')
            status, err = page.locator('#status'), page.locator('#errors')
            def validate(value):
                inp.fill(value)
                page.locator('#validate').click()
            def reject(value, error):
                validate(value)
                expect(err).to_contain_text(error)
                expect(download).to_be_disabled()
                expect(copy).to_be_disabled()
                expect(out).to_have_value('')
            validate('{"id":9007199254740993}\nnull\n')
            wanted = '[\n{"id":9007199254740993},\nnull\n]\n'
            expect(out).to_have_value(wanted)
            passed.append('large integer, null, final newline')
            with page.expect_download() as event:
                download.click()
            assert event.value.path().read_bytes() == wanted.encode(), 'Download bytes mismatch'
            passed.append('exact download bytes')
            copy.click()
            expect(status).to_have_text(re.compile(r'^(JSON copied\.|Select and copy the output manually\.)$'))
            if status.inner_text() == 'Select and copy the output manually.':
                assert out.evaluate('(e) => e.selectionStart === 0 && e.selectionEnd === e.value.length')
                passed.append('clipboard fallback selection')
            else:
                # The UI reported success; OS clipboard bytes were not read back.
                passed.append('clipboard UI success (not OS readback)')
            reject('{}\n{bad}', 'Line 2:'); passed.append('malformed record and export disabled')
            # The recovered line-fix artifact has a more specific contract than
            # the older pinned fixtures. Exercise its actual rendered diagnostic
            # with synthetic data, rather than treating any "Line 2" as proof.
            if sha == 'e93da05511528095a72c163eea0a38f5302cbeed':
                reject('{}\n{"a":1 "b":2}', 'Line 2:')
                diagnostic = err.inner_text()
                assert re.search(r'\bcolumn 8\b', diagnostic), diagnostic
                assert not re.search(r'\bline 1\b', diagnostic, re.IGNORECASE), diagnostic
                expect(page.locator('#excerpts')).to_be_hidden()
                passed.append('P8 record 2 diagnostic preserves column 8 without parser-local line 1')
                reject('{}\nnot-json', 'Line 2:')
                expect(page.locator('#excerpts')).to_be_visible()
                assert 'not-json' not in err.inner_text(), 'Excerpt leaked into main error'
                page.locator('#excerpts summary').click()
                expect(page.locator('#excerpt-text')).to_contain_text('Record 2')
                expect(page.locator('#excerpt-text')).to_contain_text('not-json')
                validate('{}')
                expect(page.locator('#excerpts')).to_be_hidden()
                expect(page.locator('#excerpt-text')).to_have_text('')
                expect(err).to_have_text('')
                assert not page.locator('#excerpts').evaluate('(e) => e.open')
                expect(download).to_be_enabled()
                passed.append('P8 token excerpt isolated and cleared on successful revalidation')
            reject('{}\n\n{}', 'Line 2:'); passed.append('blank line rejected')
            reject('\ufeff{}', 'UTF-8 BOM'); passed.append('BOM rejected')
            def upload(name, data):
                page.locator('#file').set_input_files({'name': name, 'mimeType': 'application/octet-stream', 'buffer': data})
            upload('bad.jsonl', b'\xff'); expect(status).to_have_text('Invalid UTF-8 file.'); expect(download).to_be_disabled(); passed.append('invalid UTF-8 rejected')
            upload('large.jsonl', b' ' * (5 * 1024 * 1024 + 1)); expect(status).to_have_text('File exceeds 5 MiB.'); expect(download).to_be_disabled(); passed.append('oversize file rejected')
            upload('good.jsonl', b'{"ok":true}\n'); expect(out).to_have_value('[\n{"ok":true}\n]\n'); passed.append('real file input')
            page.locator('#clear').click(); expect(inp).to_have_value(''); expect(out).to_have_value(''); expect(download).to_be_disabled(); passed.append('clear resets input and export')
            for width in (1280, 375, 320):
                page.set_viewport_size({'width': width, 'height': 800})
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Overflow at {width}'
                passed.append(f'no horizontal overflow at {width}px')
            assert not errors, errors
            assert all(r['allowed'] for r in requests), requests
            passed.append('no uncaught page errors or attempted subrequests')
            print(json.dumps({'mode': mode, 'url': url, 'blob': sha, 'chromium': browser.version, 'passed': len(passed), 'checks': passed, 'page_errors': errors, 'requests': requests}, ensure_ascii=False))
        finally:
            browser.close()


if __name__ == '__main__':
    main()
