#!/usr/bin/env python3
"""Real Chromium DOM regression for exact pinned editor JS; synthetic markup and I/O.
No navigation, public-origin, secure clipboard, full-page visual or release claims.
Run with existing Playwright + Chromium only. No external requests or dependency install.
"""
import argparse
import hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = '7089c2e64151b322db3afbfd5863a0ee7a84ae5e'
CANDIDATE = 'a56213a549a32e3e145923d0fd7cd1d9935496c1'


def blob(data):
    return hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()


FIXTURE = '''<textarea id="input"></textarea><textarea id="output"></textarea>
<div id="status" role="status"></div><div id="source"></div>
<div id="in-lines"></div><div id="out-lines"></div><div id="size"></div>
<div id="diagnostics"><div id="errors"></div></div><div id="records"></div>
<button id="open"><span>Open</span></button><input id="file" type="file">
<button id="validate">Validate<kbd>Ctrl</kbd></button><button id="first-issue">Issues</button>
<button id="download">Download</button><button id="copy">Copy</button>
<button id="sample">Sample</button><button id="broken">Broken</button><button id="clear">Clear</button>
<input id="factory-wechat-id" value="AIPMAndy" readonly><button id="factory-wechat-copy">WeChat</button>
<span id="factory-wechat-status"></span><button id="share">Share</button>'''

BOOT = '''const t=(zh,en)=>en; const copyLink=()=>{};
window.writes=[];
Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText(value){
  return new Promise((resolve,reject)=>writes.push({value,resolve,reject}));
}}});'''


def run_suite(browser, source):
    def one(name, exercise):
        page = browser.new_page(viewport={'width': 390, 'height': 844})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        # Deliberately use a synthetic DOM, not an origin or navigation workaround.
        page.route('**/*', lambda route: route.abort())
        try:
            page.set_content(FIXTURE)
            page.add_script_tag(content=BOOT + '\n' + source)
            passed = bool(exercise(page)) and not errors
            print(f'{"PASS" if passed else "FAIL"} {name}')
            return passed
        finally:
            page.close()

    def sample(p):
        p.locator('#sample').click()
        return '9007199254740993' in p.locator('#output').input_value() and p.locator('#download').is_enabled()

    def invalid(p):
        p.locator('#broken').click()
        p.locator('#errors button').click()
        return p.locator('#download').is_disabled() and p.locator('#input').get_attribute('aria-invalid') == 'true' and p.evaluate('document.activeElement.id') == 'input'

    def pending(p, shortcut=False):
        p.locator('#sample').click()
        p.evaluate('()=>{window.filePromise=load({size:12,arrayBuffer:()=>new Promise(resolve=>window.finish=resolve)});return true}')
        if shortcut:
            p.locator('#input').press('Control+Enter')
        else:
            p.locator('#validate').click()
        blocked = p.locator('#download').is_disabled() and p.locator('#open').get_attribute('aria-busy') == 'true'
        p.evaluate('async()=>{finish(new TextEncoder().encode("{\\"new\\":1}\\n").buffer);await filePromise;}')
        return blocked and '"new":1' in p.locator('#output').input_value()

    def over_limit(p):
        p.locator('#sample').click()
        p.evaluate('()=>load({size: 5*1024*1024+1})')
        p.locator('#validate').click()
        return p.locator('#download').is_disabled() and p.locator('#input').input_value() == ''

    def bad_utf8(p):
        p.locator('#sample').click()
        p.evaluate('()=>load({size:1,arrayBuffer:async()=>new Uint8Array([255]).buffer})')
        p.locator('#validate').click()
        return p.locator('#download').is_disabled() and p.locator('#input').input_value() == ''

    def stale_copy(p, denied=False):
        p.locator('#sample').click()
        p.locator('#copy').click()
        p.locator('#clear').click()
        expected = p.locator('#status').inner_text()
        p.evaluate('async denied=>{if(denied)writes[0].reject(Error("denied"));else writes[0].resolve();await Promise.resolve()}', denied)
        return p.locator('#status').inner_text() == expected and p.evaluate('document.activeElement.id') == 'input'

    def current_denial(p):
        p.locator('#sample').click()
        p.locator('#copy').click()
        p.evaluate('async()=>{writes[0].reject(Error("denied"));await Promise.resolve()}')
        return p.evaluate('document.activeElement.id') == 'output' and 'manually' in p.locator('#status').inner_text()

    def reverse_copy(p):
        p.locator('#sample').click()
        p.locator('#copy').click()
        p.locator('#copy').click()
        p.evaluate('async()=>{writes[1].resolve();await Promise.resolve()}')
        expected = p.locator('#status').inner_text()
        p.locator('#input').focus()
        p.evaluate('async()=>{writes[0].reject(Error("denied"));await Promise.resolve()}')
        return p.locator('#status').inner_text() == expected and p.evaluate('document.activeElement.id') == 'input'

    cases = [('large integer sample', sample), ('invalid-line focus', invalid),
             ('pending file button', pending), ('pending file keyboard', lambda p:pending(p, True)),
             ('oversize file stale export', over_limit), ('invalid UTF-8 stale export', bad_utf8),
             ('stale clipboard success', stale_copy), ('stale clipboard denial', lambda p:stale_copy(p, True)),
             ('current clipboard denial fallback', current_denial), ('reverse clipboard completion', reverse_copy)]
    return sum(one(name, fn) for name, fn in cases), len(cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('upstream', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--chromium', help='Existing Chromium binary; defaults to installed Playwright Chromium')
    args = parser.parse_args()
    upstream, candidate = args.upstream.read_bytes(), args.candidate.read_bytes()
    if blob(upstream) != BASE or blob(candidate) != CANDIDATE:
        parser.error('Unexpected source bytes; reconcile first')
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.chromium, headless=True)
        print('Chromium', browser.version)
        print('UPSTREAM'); old = run_suite(browser, upstream.decode('utf-8'))
        print('REVIEW CANDIDATE'); new = run_suite(browser, candidate.decode('utf-8'))
        browser.close()
    print(f'UPSTREAM {old[0]}/{old[1]}; CANDIDATE {new[0]}/{new[1]}')
    return 0 if old[0] < old[1] and new[0] == new[1] else 1


if __name__ == '__main__':
    raise SystemExit(main())
