"""Offline browser checks for stale WeChat copy completions; no OS clipboard claim."""
import argparse, hashlib, json
from pathlib import Path
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser(description=__doc__);p.add_argument('html',type=Path);p.add_argument('blob');a=p.parse_args()
raw=a.html.read_bytes();assert hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()==a.blob
results=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 for width in (360,390,1280):
  for scheme in ('light','dark'):
   for first_ok,second_ok in ((False,True),(True,False)):
    c=b.new_context(viewport={'width':width,'height':900},color_scheme=scheme,reduced_motion='reduce',has_touch=width<1280,service_workers='block')
    net=[];err=[];c.route('**/*',lambda r:(net.append(r.request.url),r.abort()));page=c.new_page();page.on('pageerror',lambda e:err.append(str(e)))
    page.set_content(raw.decode());page.evaluate('''() => {window.pending=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:v=>new Promise((resolve,reject)=>pending.push({v,resolve,reject}))}})}''')
    btn=page.locator('#factory-wechat-copy');btn.click();btn.click();assert page.evaluate('pending.map(x=>x.v)')==['AIPMAndy','AIPMAndy']
    settle=lambda i,ok:page.evaluate('([i,ok])=>{if(ok)pending[i].resolve();else pending[i].reject(new Error("synthetic denied"));}',[i,ok])
    settle(1,second_ok);page.locator('#input').focus();settle(0,first_ok)
    status=page.locator('#factory-wechat-status').inner_text();focus=page.evaluate('document.activeElement.id')
    expected='WeChat ID copied.' if second_ok else 'Select and copy the WeChat ID manually.'
    passed=status==expected and focus=='input' and not net and not err
    results.append(dict(width=width,scheme=scheme,first_ok=first_ok,second_ok=second_ok,status=status,focus=focus,passed=passed))
    c.close()
 b.close()
print(json.dumps(results,ensure_ascii=False,indent=2));print(f'{sum(r["passed"] for r in results)}/{len(results)} passed');raise SystemExit(0 if all(r['passed'] for r in results) else 1)
