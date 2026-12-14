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



# Isolated review variant, not a release. Retain editor geometry and
# bilingual markup; add one footer link and a neutral semantic palette.
SERVICE_ANCHOR = '<a href="https://www.a6no1.cn/" target="_blank" rel="noopener" data-en="Company ↗">公司官网 ↗</a>'
SERVICE_LINK = '<a href="https://metaver.vip/services" target="_blank" rel="noopener" data-en="Services ↗">服务 ↗</a>'
REVIEW_CSS = """
:root {
  --lime:#9acbff; --dim:#b5bdc7; --line:#383c42;
  --page:#151517; --panel:#202023; --field:#19191c;
  --control:#2d2d31; --hover:#38383d; --edge:#515158;
  --text:#f5f5f7; --subtle:#b5bdc7; --muted:#a5adb8;
  --accent:#a8ceff; --cta:#a8ceff; --cta-text:#111c2c;
  --cta-hover:#c4deff; --error:#ffb9aa; --error-bg:#332628;
  --error-border:#9a5e54; --selection:#35496a;
}
body {background:var(--page);color:var(--text)}
header,.console,.numbers,#target {border-color:var(--line)}
.console {background:var(--panel);box-shadow:none}
.signal {display:none}
.format {color:inherit}
nav,#broken,.bare {color:var(--subtle)}
button,#open {background:var(--control);border-color:var(--edge)}
button:enabled:hover,#open:enabled:hover {background:var(--hover)}
#language,.bare,#broken,.contacts button {background:transparent}
#language:enabled:hover,.bare:enabled:hover,#broken:enabled:hover,.contacts button:enabled:hover {background:var(--hover)}
.skip,.statusline {background:var(--panel)}
.editor {background:var(--field)}
textarea,.contacts input {color:var(--text)}
textarea::placeholder,.numbers {color:var(--muted)}
textarea::selection {background:var(--selection)}
#output,#records,#status[data-tone="good"] {color:var(--accent)}
#diagnostics,#errors button,#first-issue {background:var(--error-bg);color:var(--error);border-color:var(--error-border)}
#diagnostics strong,#errors em,#records.invalid,.numbers b,#status[data-tone="error"] {color:var(--error)}
#first-issue:enabled:hover,#errors button:enabled:hover {background:var(--error-bg);border-color:var(--error)}
.run {background:var(--cta);color:var(--cta-text);border-color:var(--cta)}
.run:enabled:hover {background:var(--cta-hover)}
:focus-visible,.skip:focus {outline-color:var(--accent)}
@media (prefers-color-scheme: light) {
  :root {
    color-scheme:light;
    --lime:#0055ad; --dim:#525760; --line:#d5d6da;
    --page:#f5f5f7; --panel:#ffffff; --field:#fafafb;
    --control:#ffffff; --hover:#e9e9ed; --edge:#a4a6ad;
    --text:#1d1d1f; --subtle:#444851; --muted:#626773;
    --accent:#0055ad; --cta:#0055ad; --cta-text:#ffffff;
    --cta-hover:#00448b; --error:#a32c21; --error-bg:#fff2ef;
    --error-border:#b75347; --selection:#d4e5fc;
  }
}
@media (prefers-reduced-motion: reduce) {
  *,*::before,*::after {animation:none!important;transition:none!important;scroll-behavior:auto!important}
}
"""


# Parser messages can quote visitor input, e.g. "column 99". Trust only
# structured parser suffixes and never guess a column from raw input.
DIAGNOSTIC_HELPER = r"""
function diagnosticColumn(message,line) {
  const v8=/ at position (\d+) \(line 1 column ([1-9]\d*)\)$/.exec(message);
  if(v8 && Number(v8[1])+1===Number(v8[2]) && Number(v8[2])<=line.length+1)return v8[2];
  const gecko=/ at line 1 column ([1-9]\d*) of the JSON data$/.exec(message);
  if(gecko && Number(gecko[1])<=line.length+1)return gecko[1];
}
"""


def build_integrated(folder):
    # main() checks each upstream blob before copying. Reject ambiguous or
    # previously applied anchors. Only write a new temporary review folder.
    entry = folder/'index.html'
    html = entry.read_bytes().decode('utf-8')
    if html.count(SERVICE_ANCHOR) != 1 or 'href="https://metaver.vip/services"' in html:
        raise ValueError('Unexpected service-link source; reconcile before rebuilding')
    entry.write_bytes(html.replace(SERVICE_ANCHOR, SERVICE_ANCHOR+SERVICE_LINK, 1).encode('utf-8'))
    css = folder/'editor.css'
    css.write_bytes(css.read_bytes()+REVIEW_CSS.encode('utf-8'))
    editor = folder/'editor.js'
    check(editor, CANDIDATE)
    js = editor.read_bytes().decode('utf-8')
    changes = [
        ('function diagnose(row){', DIAGNOSTIC_HELPER+'function diagnose(row){'),
        (r'column=error.message.match(/column (\d+)/)?.[1];',
         'column=diagnosticColumn(error.message,line);'),
    ]
    for before, after in changes:
        if js.count(before) != 1:
            raise ValueError('Unexpected diagnostic anchor; reconcile before rebuilding')
        js = js.replace(before, after, 1)
    editor.write_bytes(js.encode('utf-8'))
    for name in UPSTREAM:
        print(f'REVIEW integrated {name} blob={blob((folder/name).read_bytes())}', flush=True)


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
        assert services == (1 if variant == 'integrated' else 0)
        if variant == 'integrated':
            link = page.locator('footer a[href="https://metaver.vip/services"]')
            expect(link).to_be_visible()
            expect(link).to_have_text('Services ↗')
            expect(page.locator('button.run')).to_have_count(1)
        page.keyboard.press('Tab')
        assert page.evaluate("document.activeElement.matches(':focus-visible')")
        if variant == 'integrated':
            link.focus()
            expect(link).to_be_focused()
        sample = page.locator('#sample')
        sample.tap() if mobile else sample.click()
        output = page.locator('#output')
        assert '9007199254740993' in output.input_value()
        expected = output.input_value()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        page.screenshot(path=str(screenshots/f'{variant}-{width}-{scheme}.png'), full_page=True, animations='disabled')
        bg = page.locator('body').evaluate('(e)=>getComputedStyle(e).backgroundColor')
        if variant == 'integrated':
            expected_bg = 'rgb(245, 245, 247)' if scheme == 'light' else 'rgb(21, 21, 23)'
            assert bg == expected_bg, f'Wrong rendered theme: {bg}'
            field_bg = page.locator('#source .editor').evaluate('(e)=>getComputedStyle(e).backgroundColor')
            assert field_bg == ('rgb(250, 250, 251)' if scheme == 'light' else 'rgb(25, 25, 28)')
            assert page.locator('html').evaluate('(e)=>getComputedStyle(e).colorScheme') == scheme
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
        if variant == 'integrated':
            expect(link).to_have_text('服务 ↗')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
            page.screenshot(path=str(screenshots/f'{variant}-{width}-{scheme}-zh.png'), full_page=True, animations='disabled')
        page.locator('#language').click()
        if variant == 'integrated':
            # Actual engine error on record 2; parser-local line 1 must not
            # replace the physical JSONL record number.
            field = page.locator('#input')
            field.fill('null\n{"x":1 x}')
            page.locator('#validate').click()
            issue = page.locator('#errors button')
            expect(issue).to_have_count(1)
            expect(issue).to_contain_text('Line 2')
            expect(issue).to_contain_text('near column 8')
            expect(issue).not_to_contain_text('Line 1')
            expect(page.locator('#download')).to_be_disabled()
            issue.click()
            assert field.evaluate('(e)=>e.value.slice(e.selectionStart,e.selectionEnd)') == '{"x":1 x}'
            page.locator('#language').click()
            expect(issue).to_contain_text('第 2 行')
            expect(issue).to_contain_text('第 8 列附近')
            page.locator('#language').click()
            # Negative control: the text "column 99" is visitor input,
            # not a parser location. No fabricated column or raw excerpt.
            field.fill('null\ncolumn 99')
            page.locator('#validate').click()
            expect(issue).to_contain_text('Line 2')
            expect(issue).not_to_contain_text('column 99')
            expect(page.locator('#download')).to_be_disabled()
            page.locator('#language').click()
            expect(issue).not_to_contain_text('99')
            page.locator('#language').click()
            field.fill('{"id":9007199254740993}\nnull')
            page.locator('#validate').click()
            expect(page.locator('#diagnostics')).to_be_hidden()
            expect(issue).to_have_count(0)
            expect(output).to_have_value('[\n{"id":9007199254740993},\nnull\n]\n')
            expect(page.locator('#download')).to_be_enabled()
            print(f'PASS diagnostic record/column, quoted-input negative control, bilingual recovery {width}px {scheme}', flush=True)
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
        assert race == (variant != 'baseline'), f'Unexpected race result: {race}'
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
        for variant in ['baseline','candidate','integrated']:
            folder = root/variant
            folder.mkdir()
            for name in UPSTREAM:
                shutil.copyfile(args.source/name, folder/name)
            if variant != 'baseline':
                shutil.copyfile(args.candidate, folder/'editor.js')
            if variant == 'integrated':
                build_integrated(folder)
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
                            for variant in ['baseline','candidate','integrated']:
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
