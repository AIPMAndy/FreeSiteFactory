"""Offline rendered comparison of exact P8 HTML and review-only adaptation. No network or deployment."""
from pathlib import Path
import argparse,hashlib,json
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("before",type=Path)
parser.add_argument("after",type=Path)
parser.add_argument("out",type=Path)
args=parser.parse_args()
assert __debug__
args.out.mkdir(parents=True,exist_ok=True)
from playwright.sync_api import sync_playwright,expect
ROOT=args.out
EXPECTED={'before':'3a1c1c666f5c40df687e1f25fcdd77ac0f57e780','after':'39972e60c617281a9dfb61618c2f41b321029d04'}
report=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 for version,expected in EXPECTED.items():
  raw=getattr(args,version).read_bytes(); assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==expected
  for width in (320,360,390,1280):
   for scheme in ('light','dark'):
    errors=[]; network=[]
    c=b.new_context(viewport={'width':width,'height':900},color_scheme=scheme,reduced_motion='reduce',has_touch=width<1280,service_workers='block')
    c.route('**/*',lambda route:(network.append(route.request.url),route.abort()))
    page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(raw.decode(),wait_until='domcontentloaded')
    page.screenshot(path=str(ROOT/f'{version}-{width}-{scheme}.png'),full_page=True,animations='disabled')
    background=page.locator('body').evaluate('e=>getComputedStyle(e).backgroundColor')
    nooverflow=page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    wechat=page.locator('#factory-wechat-id'); expect(wechat).to_have_value('AIPMAndy');expect(wechat).to_be_visible();assert wechat.evaluate('e=>e.readOnly')
    links={u:page.locator(f'a[href="{u}"]').count()==1 and page.locator(f'a[href="{u}"]').is_visible() for u in ('https://metaver.vip/','https://www.a6no1.cn/','https://metaver.vip/services')}
    for u in ('https://metaver.vip/','https://www.a6no1.cn/'):
     assert links[u]
    if version=='after':
     assert all(links.values()) and nooverflow
     assert page.locator('button.primary').count()==1
     assert page.locator('#validate').evaluate('e=>getComputedStyle(e).transitionDuration')=='0s'
     for u in links: page.locator(f'a[href="{u}"]').click(trial=True)
    page.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:async v=>{window.__copied=v},readText:async()=>window.__copied}})")
    btn=page.locator('#factory-wechat-copy'); btn.tap() if width<1280 else btn.click(); expect(page.locator('#factory-wechat-status')).to_have_text('WeChat ID copied.');assert page.evaluate('navigator.clipboard.readText()')=='AIPMAndy'
    page.evaluate("() => { navigator.clipboard.writeText=()=>Promise.reject(new Error('synthetic denied')); }")
    btn.tap() if width<1280 else btn.click();expect(page.locator('#factory-wechat-status')).to_have_text('Select and copy the WeChat ID manually.');assert wechat.evaluate('e=>document.activeElement===e&&e.selectionStart===0&&e.selectionEnd===e.value.length')
    # Real browser DOM + actual input, tap/click; clipboard stub only.
    inp=page.locator('#input');inp.fill('{"id":9007199254740993}\nnull\n42\n');v=page.locator('#validate');v.tap() if width<1280 else v.click();expect(page.locator('#output')).to_have_value('[\n{"id":9007199254740993},\nnull,\n42\n]\n');assert page.locator('#download').is_enabled()
    with page.expect_download(timeout=3000) as dl: page.locator('#download').click()
    assert Path(dl.value.path()).read_bytes()==b'[\n{"id":9007199254740993},\nnull,\n42\n]\n'
    for bad in ('{}\n\n{}','\uFEFF{}'):
     inp.fill(bad);v.click();assert page.locator('#download').is_disabled()
    page.locator('#file').set_input_files({'name':'bad.jsonl','mimeType':'text/plain','buffer':b'\xc3\x28'});expect(page.locator('#status')).to_contain_text('Invalid UTF-8');assert page.locator('#download').is_disabled()
    inp.fill('{}\n{');v.tap() if width<1280 else v.click();expect(page.locator('#errors')).to_contain_text('Line 2:');assert page.locator('#download').is_disabled()
    page.locator('#file').set_input_files({'name':'fixture.jsonl','mimeType':'text/plain','buffer':b'{"id":9007199254740993}\n'});expect(page.locator('#output')).to_have_value('[\n{"id":9007199254740993}\n]\n')
    page.locator('#clear').click();expect(inp).to_have_value('');expect(page.locator('#output')).to_have_value('');assert page.locator('#download').is_disabled()
    page.evaluate('document.activeElement.blur()');page.keyboard.press('Tab');focus=page.evaluate('({id:document.activeElement.id,tag:document.activeElement.tagName,outline:getComputedStyle(document.activeElement).outlineStyle,visible:document.activeElement.matches(":focus-visible")})');assert focus['visible']
    assert not errors and not network,(errors,network)
    report.append(dict(version=version,width=width,scheme=scheme,background=background,overflow=not nooverflow,links=links,focus=focus,synthetic_clipboard=True,core_pass=True,network=network,errors=errors,chromium=b.version))
    c.close()
 b.close()
(ROOT/'results.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,ensure_ascii=False))
