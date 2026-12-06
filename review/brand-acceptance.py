"""Offline FreeJSONL brand regression on exact reviewed HTML bytes.
Requires existing Playwright and Chromium; no external navigation or installs.
Uses about:blank and a synthetic clipboard for deterministic handler tests.
This is not anonymous public delivery proof or release authorization.
"""
import argparse
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright, expect


def main():
    if not __debug__:
        raise SystemExit('Refusing optimized Python: acceptance requires assertions')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('html', type=Path)
    ap.add_argument('sha', help='Expected Git blob SHA')
    ap.add_argument('--chromium', default='/usr/bin/chromium')
    args = ap.parse_args()
    raw = args.html.read_bytes()
    sha = hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()
    if sha != args.sha:
        ap.error(f'Artifact mismatch: {sha}')
    passed, errors, unexpected = [], [], []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.chromium, headless=True)
        try:
            ctx = browser.new_context(viewport={'width': 1280, 'height': 800}, service_workers='block')
            page = ctx.new_page()
            page.on('pageerror', lambda e: errors.append(str(e)))
            def guard(route):
                unexpected.append(route.request.url)
                route.abort()
            ctx.route('**/*', guard)
            page.set_content(raw.decode('utf-8'), wait_until='domcontentloaded')
            passed.append('exact artifact loaded offline')
            page.evaluate("Object.defineProperty(navigator, 'clipboard', {value: {writeText: async v => {window.__testClipboard = v}, readText: async () => window.__testClipboard}})")
            wechat = page.locator('#factory-wechat-id')
            expect(wechat).to_have_value('AIPMAndy')
            assert wechat.evaluate('e => e.readOnly')
            passed.append('readonly WeChat identifier')
            links = [('https://metaver.vip/', '.factory-brand'), ('https://www.a6no1.cn/', '.factory-brand'), ('https://github.com/AIPMAndy/FreeAPI/blob/main/categories/test-data.md', '.factory-primary-cta')]
            for href, scope in links:
                loc = page.locator(scope).locator(f'a[href="{href}"]') if scope != '.factory-primary-cta' else page.locator(f'{scope}[href="{href}"]')
                expect(loc).to_have_count(1)
                expect(loc).to_be_visible()
                expect(loc).to_have_attribute('target', '_blank')
                assert 'noopener' in (loc.get_attribute('rel') or '').split()
            expect(page.locator('.factory-primary-cta')).to_have_count(1)
            passed.append('two official links and unique open-source CTA attributes (no navigation)')
            page.locator('#factory-wechat-copy').click()
            expect(page.locator('#factory-wechat-status')).to_have_text('WeChat ID copied.')
            assert page.evaluate('navigator.clipboard.readText()') == 'AIPMAndy'
            passed.append('synthetic clipboard handler readback')
            page.locator('#input').fill('{"id":9007199254740993}\nnull\n')
            page.locator('#validate').click()
            wanted = '[\n{"id":9007199254740993},\nnull\n]\n'
            expect(page.locator('#output')).to_have_value(wanted)
            page.locator('#copy').click()
            expect(page.locator('#status')).to_have_text('JSON copied.')
            assert page.evaluate('navigator.clipboard.readText()') == wanted
            passed.append('JSON clipboard handler remains independent and lossless')
            page.evaluate("Object.defineProperty(navigator.clipboard, 'writeText', {value: () => Promise.reject(new Error('synthetic denied'))})")
            page.locator('#factory-wechat-copy').click()
            expect(page.locator('#factory-wechat-status')).to_have_text('Select and copy the WeChat ID manually.')
            assert wechat.evaluate('e => e === document.activeElement && e.selectionStart === 0 && e.selectionEnd === e.value.length')
            expect(page.locator('#output')).to_have_value(wanted)
            passed.append('denied clipboard fallback selects only WeChat')
            for width in (1280, 375, 320):
                page.set_viewport_size({'width': width, 'height': 800})
                page.evaluate('window.scrollTo(0,0)')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Overflow at {width}'
                for loc in (wechat, page.locator('#factory-wechat-copy'), page.locator('.factory-brand a').nth(0), page.locator('.factory-brand a').nth(1)):
                    box = loc.bounding_box()
                    assert box and box['x'] >= 0 and box['x'] + box['width'] <= width + 1 and box['y'] >= 0 and box['y'] + box['height'] <= 800, f'Brand entry outside initial viewport at {width}'
                passed.append(f'brand first viewport and no overflow at {width}px')
            assert not errors, errors
            assert not unexpected, unexpected
            passed.append('no page errors or attempted external requests')
            print(json.dumps({'mode': 'offline', 'blob': sha, 'chromium': browser.version, 'passed': len(passed), 'checks': passed, 'page_errors': errors, 'unexpected_requests': unexpected}))
        finally:
            browser.close()


if __name__ == '__main__':
    main()
