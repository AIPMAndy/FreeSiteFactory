"""Exact P8 candidate, offline Chromium with controlled async I/O; not a release receipt."""
import hashlib
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

EXPECTED = '94af87746e4dbb9df9d7e2f9560d027730808e9f'
if not __debug__ or len(sys.argv) != 3:
    raise SystemExit('Usage (assertions enabled): final_races.py <reviewed.html> <new-evidence-dir>')
raw = Path(sys.argv[1]).read_bytes()
assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest() == EXPECTED, 'Source identity mismatch'
root = Path(sys.argv[2]); root.mkdir()
results = []
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', headless=True)
    for theme in ('light', 'dark'):
        for width in (320, 360, 390, 1280):
            ctx = browser.new_context(viewport={'width':width,'height':900}, color_scheme=theme,
                                      reduced_motion='reduce', has_touch=width<500, is_mobile=width<500,
                                      service_workers='block')
            page = ctx.new_page(); page.set_default_timeout(5000)
            errors, requests = [], []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.on('request', lambda r: requests.append(r.url))
            page.route('**/*', lambda r: r.abort())
            page.set_content(raw.decode('utf-8'), wait_until='domcontentloaded')
            page.screenshot(path=str(root/f'{theme}-{width}.png'), full_page=True, animations='disabled')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            assert page.evaluate('matchMedia("(prefers-reduced-motion: reduce)").matches')
            assert page.locator('button.primary').count() == 1
            for href in ('https://metaver.vip/', 'https://www.a6no1.cn/', 'https://metaver.vip/services'):
                expect(page.locator(f'footer a[href="{href}"]')).to_be_visible()
            expect(page.locator('#factory-wechat-id')).to_have_value('AIPMAndy')
            # Test doubles only: do not grant origin/OS clipboard permission or change browser policy.
            page.evaluate('''() => {
              const copies=[], reads=[];
              Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText(value){
                return new Promise((resolve,reject)=>copies.push({value,resolve,reject}));
              }}});
              window.testIO={copies,reads,settleCopy(i,ok){const q=copies[i];if(!q)throw Error('missing copy');ok?q.resolve():q.reject(Error('simulated denial'));},
                startRead(){const f={size:2,arrayBuffer:()=>new Promise((resolve,reject)=>reads.push({resolve,reject}))};
                  return document.getElementById('file').onchange({target:{files:[f]}});},
                settleRead(i,text){reads[i].resolve(new TextEncoder().encode(text).buffer);},
                rejectRead(i){reads[i].reject(Error('simulated read error'));}};
            }''')
            def click(id):
                loc=page.locator('#'+id)
                loc.tap() if width<500 else loc.click()
            def state():
                return page.evaluate('''() => {const e=id=>document.getElementById(id);return [e('input').value,e('output').value,e('status').textContent,e('errors').textContent,e('copy').disabled,e('download').disabled]}''')
            def settle(i,ok):
                page.evaluate('([i,ok])=>testIO.settleCopy(i,ok)',[i,ok])
            def count(queue): return page.evaluate('q=>testIO[q].length',queue)
            cases=0
            # Brand: latest attempt controls status, focus, selection; both settlement orders.
            brand=page.locator('#factory-wechat-status'); wechat=page.locator('#factory-wechat-id')
            click('factory-wechat-copy'); click('factory-wechat-copy')
            assert page.evaluate('testIO.copies.slice(0,2).every(q=>q.value==="AIPMAndy")')
            settle(1,True); expect(brand).to_have_text('WeChat ID copied.'); settle(0,False)
            expect(brand).to_have_text('WeChat ID copied.'); assert wechat.evaluate('e=>document.activeElement!==e'); cases+=1
            click('factory-wechat-copy'); click('factory-wechat-copy'); settle(3,False)
            expect(brand).to_have_text('Select and copy the WeChat ID manually.')
            assert wechat.evaluate('e=>document.activeElement===e&&e.selectionStart===0&&e.selectionEnd===e.value.length')
            settle(2,True); expect(brand).to_have_text('Select and copy the WeChat ID manually.'); cases+=1
            click('factory-wechat-copy'); click('factory-wechat-copy'); settle(4,False)
            assert wechat.evaluate('e=>document.activeElement!==e'); settle(5,True)
            expect(brand).to_have_text('WeChat ID copied.'); cases+=1
            # Output copy: real DOM, controlled completion, invalidation on all actions.
            for action in ('clear','edit','validate','file'):
                click('sample'); old=count('copies'); click('copy')
                assert page.evaluate('i=>testIO.copies[i].value.includes("9007199254740993")',old)
                if action=='edit': page.locator('#input').fill('{"typed":true}')
                elif action=='file': page.evaluate('()=>{testIO.startRead();}')
                else: click(action)
                snapshot=state(); settle(old,action in ('clear','file')); assert state()==snapshot
                if action=='file':
                    assert snapshot[4:]==[True,True]
                    page.evaluate('()=>testIO.settleRead(testIO.reads.length-1,"{}")')
                    expect(page.locator('#output')).to_have_value('[\n{}\n]\n')
                cases+=1
            click('sample'); i=count('copies'); click('copy'); click('copy'); settle(i+1,True); settle(i,False)
            expect(page.locator('#status')).to_have_text('JSON copied.'); cases+=1
            i=count('copies'); click('copy'); click('copy'); settle(i+1,False); settle(i,True)
            expect(page.locator('#status')).to_have_text('Select and copy the output manually.')
            assert page.locator('#output').evaluate('e=>e.selectionStart===0&&e.selectionEnd===e.value.length'); cases+=1
            # File read: old pending reads must never override clear, typing, sample or a newer read.
            for action in ('clear','edit','sample','newer','newer-error'):
                click('sample'); i=count('reads'); page.evaluate('()=>{testIO.startRead();}')
                assert state()[1]=='' and state()[4:]==[True,True]
                click('validate'); assert state()[4:]==[True,True]
                if action=='edit': page.locator('#input').fill('{"typed":true}')
                elif action.startswith('newer'):
                    page.evaluate('()=>{testIO.startRead();}'); page.evaluate('i=>testIO.settleRead(i,"null")',i+1)
                    expect(page.locator('#output')).to_have_value('[\nnull\n]\n')
                else: click(action)
                snapshot=state()
                if action=='newer-error': page.evaluate('i=>testIO.rejectRead(i)',i)
                else: page.evaluate('i=>testIO.settleRead(i,"{}")',i)
                assert state()==snapshot, action; cases+=1
            if width==1280:
                wechat.focus(); page.keyboard.press('Tab')
                assert page.locator('#factory-wechat-copy').evaluate('e=>document.activeElement===e&&e.matches(":focus-visible")')
            assert not errors and not requests,(errors,requests)
            results.append({'width':width,'theme':theme,'cases':cases,'blob':EXPECTED,'errors':errors,'requests':requests})
            print(theme,width,cases,'controlled async cases passed',flush=True)
            ctx.close()
    browser.close()
(root/'results.json').write_text(json.dumps({'scope':'offline real Chromium; simulated async IO, not secure clipboard or public acceptance','results':results},indent=2)+'\n')
