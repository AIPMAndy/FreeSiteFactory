"""Offline Chromium review for the two exact P8 blobs; never a LIVE receipt."""
import hashlib
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

if not __debug__:
    raise SystemExit('Assertions required')
if len(sys.argv) != 4:
    raise SystemExit('Usage: visual_acceptance.py <production.html> <visual.html> <new-evidence-dir>')
root = Path(sys.argv[3])
root.mkdir()
files = {'before': (Path(sys.argv[1]), '3a1c1c666f5c40df687e1f25fcdd77ac0f57e780'),
         'after': (Path(sys.argv[2]), '94af87746e4dbb9df9d7e2f9560d027730808e9f')}
results = {}
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', headless=True)
    print('Chromium', browser.version)
    for key, (path, sha) in files.items():
        raw = path.read_bytes()
        assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest() == sha
        results[key] = {}
        for theme in ('light', 'dark'):
            for width in (320, 360, 390, 1280):
                ctx = browser.new_context(viewport={'width': width, 'height': 900}, color_scheme=theme,
                                          reduced_motion='reduce', has_touch=width<500, is_mobile=width<500,
                                          service_workers='block')
                page = ctx.new_page()
                page.set_default_timeout(5000)
                errors, requests = [], []
                page.on('pageerror', lambda e: errors.append(str(e)))
                page.on('request', lambda r: requests.append(r.url))
                page.route('**/*', lambda r: r.abort())
                page.set_content(raw.decode('utf-8'), wait_until='domcontentloaded')
                name = f'{key}-{theme}-{width}'
                page.screenshot(path=str(root/f'{name}.png'), full_page=True, animations='disabled')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
                assert page.evaluate('matchMedia("(prefers-reduced-motion: reduce)").matches')
                assert page.locator('button.primary').count() == 1
                bg = page.evaluate('getComputedStyle(document.body).backgroundColor')
                if key == 'after':
                    assert bg == ('rgb(23, 23, 25)' if theme == 'dark' else 'rgb(245, 245, 247)')
                    expect(page.locator('footer a[href="https://metaver.vip/services"]')).to_be_visible()
                    assert page.locator('#validate').bounding_box()['height'] >= 44
                    assert page.locator('#factory-wechat-copy').bounding_box()['height'] >= 44
                for href in ('https://metaver.vip/', 'https://www.a6no1.cn/'):
                    expect(page.locator(f'a[href="{href}"]')).to_be_visible()
                expect(page.locator('#factory-wechat-id')).to_have_value('AIPMAndy')
                inp, out = page.locator('#input'), page.locator('#output')
                action = page.locator('#validate')
                inp.fill('{"id":9007199254740993}\nnull\n')
                action.tap() if width < 500 else action.click()
                expected = '[\n{"id":9007199254740993},\nnull\n]\n'
                expect(out).to_have_value(expected)
                with page.expect_download() as ev:
                    page.locator('#download').click()
                assert ev.value.path().read_bytes() == expected.encode()
                # The offline document is not a secure public origin: check real denial/fallback only.
                page.locator('#copy').click()
                expect(page.locator('#status')).to_have_text('Select and copy the output manually.')
                assert out.evaluate('(e)=>e.selectionStart===0&&e.selectionEnd===e.value.length')
                page.locator('#factory-wechat-copy').click()
                expect(page.locator('#factory-wechat-status')).to_have_text('Select and copy the WeChat ID manually.')
                assert page.locator('#factory-wechat-id').evaluate('(e)=>e.selectionStart===0&&e.selectionEnd===e.value.length')
                for value, msg in [('{}\n{bad}', 'Line 2:'), ('{}\n\n{}', 'Line 2:'), ('\ufeff{}', 'UTF-8 BOM')]:
                    inp.fill(value)
                    action.click()
                    expect(page.locator('#errors')).to_contain_text(msg)
                    expect(page.locator('#download')).to_be_disabled()
                file = page.locator('#file')
                file.set_input_files({'name': 'bad.jsonl', 'mimeType': 'application/octet-stream', 'buffer': b'\xff'})
                expect(page.locator('#status')).to_have_text('Invalid UTF-8 file.')
                file.set_input_files({'name': 'large.jsonl', 'mimeType': 'application/octet-stream', 'buffer': b' '*(5*1024*1024+1)})
                expect(page.locator('#status')).to_have_text('File exceeds 5 MiB.')
                file.set_input_files({'name': 'good.jsonl', 'mimeType': 'application/octet-stream', 'buffer': b'{"ok":true}\n'})
                expect(out).to_have_value('[\n{"ok":true}\n]\n')
                page.locator('#clear').click()
                expect(out).to_have_value('')
                expect(page.locator('#download')).to_be_disabled()
                if width == 1280:
                    page.locator('#factory-wechat-id').focus()
                    page.keyboard.press('Tab')
                    assert page.locator('#factory-wechat-copy').evaluate('(e)=>document.activeElement===e && e.matches(":focus-visible")')
                assert not errors and not requests, (errors, requests)
                results[key][name] = {'blob': sha, 'background': bg, 'functions': 'pass', 'page_errors': errors, 'requests': requests}
                ctx.close()
        print(key, '8 viewport/theme cases passed', flush=True)
    browser.close()
(root/'result.json').write_text(json.dumps(results, indent=2)+'\n')
print('OFFLINE REVIEW ONLY; inspect screenshots, run other release gates and public acceptance separately.')
