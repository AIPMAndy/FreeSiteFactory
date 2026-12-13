#!/usr/bin/env python3
"""Review-only exact split-page browser gate; never a publication receipt."""
import argparse
import hashlib
import shutil
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

UPSTREAM = {'index.html':'e1d2dc675cceb070d93169ed7a42a3f87550386a',
            'editor.js':'7089c2e64151b322db3afbfd5863a0ee7a84ae5e',
            'editor.css':'76fe4660ca23891f2892e465cb53452ef7c20c89',
            'icon.svg':'0aa1d7f6aba3dc039e6813775e691ea7b340590d',
            'preview.png':'8ac6f647c439919bd9a7e26d11cf4f632bf44952'}
CANDIDATE = 'a56213a549a32e3e145923d0fd7cd1d9935496c1'


def blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def check(path, expected):
    if blob(path.read_bytes()) != expected:
        raise ValueError(f'Unreviewed bytes: {path.name}')


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def exercise(browser, origin, variant, width, scheme, screenshots):
    mobile = width < 600
    ctx = browser.new_context(viewport={'width':width,'height':844},
                              color_scheme=scheme, reduced_motion='reduce',
                              has_touch=mobile, locale='en-US', accept_downloads=True)
    ctx.set_default_timeout(5000)
    ctx.grant_permissions(['clipboard-read','clipboard-write'], origin=origin)
    blocked, errors = [], []
    def route(req):
        if req.request.url.startswith(origin+'/') or req.request.url.startswith('blob:'+origin+'/'):
            req.continue_()
        else:
            blocked.append(req.request.url)
            req.abort()
    ctx.route('**/*', route)
    page = ctx.new_page()
    page.on('pageerror', lambda err: errors.append(str(err)))
    try:
        page.goto(f'{origin}/{variant}/?lang=en', wait_until='load')
        expect(page.locator('html')).to_have_attribute('lang','en')
        expect(page.locator('link[rel=canonical]')).to_have_attribute('href','https://aipmandy.github.io/jsonl-validator/')
        assert page.evaluate('window.isSecureContext')
        assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
        assert page.evaluate(f"matchMedia('(prefers-color-scheme: {scheme})').matches")
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        for href in ['https://metaver.vip/','https://www.a6no1.cn/']:
            expect(page.locator(f'footer a[href="{href}"]')).to_be_visible()
        expect(page.locator('#factory-wechat-id')).to_have_value('AIPMAndy')
        assert page.locator('#factory-wechat-id').is_visible()
        # Known release blocker: do not let the three core brand checks imply full P0 compliance.
        services = page.locator('a[href="https://metaver.vip/services"]').count()
        page.keyboard.press('Tab')
        assert page.evaluate("document.activeElement.matches(':focus-visible')")
        sample = page.locator('#sample')
        sample.tap() if mobile else sample.click()
        output = page.locator('#output')
        assert '9007199254740993' in output.input_value()
        expected = output.input_value()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        page.screenshot(path=str(screenshots/f'{variant}-{width}-{scheme}.png'), full_page=True, animations='disabled')
        bg = page.locator('body').evaluate('(e)=>getComputedStyle(e).backgroundColor')
        page.locator('#copy').click()
        expect(page.locator('#status')).to_have_text('JSON copied.')
        assert page.evaluate('navigator.clipboard.readText()') == expected
        page.locator('#factory-wechat-copy').click()
        expect(page.locator('#factory-wechat-status')).to_have_text('WeChat ID copied.')
        assert page.evaluate('navigator.clipboard.readText()') == 'AIPMAndy'
        with page.expect_download() as download:
            page.locator('#download').click()
        assert download.value.suggested_filename == 'converted.json'
        assert Path(download.value.path()).read_bytes() == expected.encode()
        page.locator('#language').click()
        expect(page.locator('html')).to_have_attribute('lang','zh-CN')
        assert output.input_value() == expected
        page.locator('#language').click()
        page.locator('#broken').click()
        page.locator('#errors button').first.click()
        expect(page.locator('#input')).to_be_focused()
        expect(page.locator('#input')).to_have_attribute('aria-invalid','true')
        expect(page.locator('#download')).to_be_disabled()
        page.locator('#file').set_input_files({'name':'sample.jsonl','mimeType':'text/plain','buffer':b'{"id":9007199254740993}\n'})
        expect(output).to_have_value('[\n{"id":9007199254740993}\n]\n')
        page.locator('#sample').click()
        # Controlled slow file read; same real production markup and handlers in both versions.
        page.evaluate("()=>{window.pending=load({size:12,arrayBuffer:()=>new Promise(resolve=>window.finish=resolve)});}")
        page.locator('#validate').click()
        held = page.locator('#download').is_disabled() and page.locator('#open').get_attribute('aria-busy') == 'true'
        page.evaluate("async()=>{finish(new TextEncoder().encode('{\"new\":1}\\n').buffer);await pending;}")
        race = held and '"new":1' in output.input_value()
        assert race == (variant == 'candidate'), f'Unexpected race result: {race}'
        page.locator('#sample').click()
        # Permission-denial simulation is intentionally separate from the real clipboard readback.
        page.evaluate("()=>Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>Promise.reject(new Error('denied'))}})")
        page.locator('#factory-wechat-copy').click()
        expect(page.locator('#factory-wechat-status')).to_contain_text('manually')
        expect(page.locator('#factory-wechat-id')).to_be_focused()
        assert page.locator('#factory-wechat-id').evaluate('(e)=>e.selectionStart===0&&e.selectionEnd===e.value.length')
        assert not blocked, f'Unexpected external requests: {blocked}'
        assert not errors, errors
        print(f'PASS {variant} {width}px {scheme} bg={bg} controlled_race={race} services_link_count={services}', flush=True)
        return True
    except Exception as exc:
        print(f'FAIL {variant} {width}px {scheme}: {exc}', flush=True)
        try:
            page.screenshot(path=str(screenshots/f'{variant}-{width}-{scheme}-failure.png'), full_page=True, animations='disabled', timeout=5000)
        except Exception as screenshot_error:
            print(f'Screenshot unavailable: {screenshot_error}', flush=True)
        return False
    finally:
        ctx.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('screenshots', type=Path)
    args = parser.parse_args()
    for name, expected in UPSTREAM.items():
        check(args.source/name, expected)
    check(args.candidate, CANDIDATE)
    args.screenshots.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for variant in ['baseline','candidate']:
            folder = root/variant
            folder.mkdir()
            for name in UPSTREAM:
                shutil.copyfile(args.source/name, folder/name)
            if variant == 'candidate':
                shutil.copyfile(args.candidate, folder/'editor.js')
        server = ThreadingHTTPServer(('127.0.0.1',0), partial(Quiet,directory=tmp))
        thread = threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch()
                try:
                    results = []
                    for width in [320,360,390,1280]:
                        for scheme in ['light','dark']:
                            for variant in ['baseline','candidate']:
                                results.append(exercise(browser,f'http://127.0.0.1:{server.server_port}',variant,width,scheme,args.screenshots))
                finally:
                    browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
    print(f'Full-page cases: {sum(results)}/{len(results)}', flush=True)
    if not all(results):
        raise SystemExit(1)
    print('REVIEW_ONLY: local full page and controlled regression; no live, device or visual-review claim.')


if __name__ == '__main__':
    main()
