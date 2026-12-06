from pathlib import Path
import hashlib, sys, json
# Keep the race gate fail-closed just like browser-acceptance.py.
if not __debug__:
 raise SystemExit("Refusing optimized Python: race acceptance requires assertions")
if len(sys.argv) != 3:
 raise SystemExit("Usage: browser-races.py <html> <expected-git-blob-sha>")
raw=Path(sys.argv[1]).read_bytes(); sha=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest(); assert sha==sys.argv[2],sha
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 page=b.new_page(); errs=[]; requests=[]
 page.on('pageerror',lambda e:errs.append(str(e)))
 page.on('request',lambda r:requests.append(r.url))
 page.route('**/*',lambda r:r.abort())
 page.set_content(raw.decode(),wait_until='domcontentloaded')
 print('Chromium',b.version, 'Git blob',sha,flush=True)
 result=page.evaluate('''async () => {
 const el=id=>document.getElementById(id), file=el('file'), encode=s=>new TextEncoder().encode(s).buffer;
 const state=()=>[el('input').value,el('output').value,el('status').textContent,el('errors').textContent,el('download').disabled,el('copy').disabled];
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const passes=[]; const check=(label,v)=>{if(!v)throw Error(label+': '+JSON.stringify(state()));passes.push(label)};
 // Use actual browser File, DataTransfer, input and change event; replace only the read method to deterministically control latency.
 const pending=new Map(); const original=File.prototype.arrayBuffer;
 File.prototype.arrayBuffer=function(){if(!this.name.startsWith('delayed-'))return original.call(this);return new Promise((resolve,reject)=>pending.set(this.name,{resolve,reject}));};
 const select=(name,contents='{}')=>{const dt=new DataTransfer();dt.items.add(new File([contents],name,{type:'application/json'}));file.files=dt.files;file.dispatchEvent(new Event('change',{bubbles:true}));};
 const wait=async()=>{await Promise.resolve();await Promise.resolve();};
 const finish=async(name,contents,fail=false)=>{const read=pending.get(name);if(!read)throw Error('No pending '+name);pending.delete(name);fail?read.reject(new Error('synthetic read failure')):read.resolve(encode(contents));await wait();};
 try {
 el('sample').click();select('delayed-first');check('new selection immediately disables old export',el('input').value===''&&el('output').value===''&&el('download').disabled&&el('copy').disabled);el('validate').click();check('Validate during pending read cannot export stale output',el('download').disabled&&el('output').value==='');await finish('delayed-first','{"new":true}');check('completed pending upload converts correctly',el('output').value==='[\\n{"new":true}\\n]\\n');
 select('delayed-clear');el('clear').click();let snapshot=state();await finish('delayed-clear','{}');check('Clear invalidates pending successful read',same(snapshot,state()));
 select('delayed-sample');el('sample').click();snapshot=state();await finish('delayed-sample','{}');check('Sample invalidates pending successful read',same(snapshot,state()));
 select('delayed-typing');el('input').value='{"typed":true}';el('input').dispatchEvent(new Event('input',{bubbles:true}));snapshot=state();await finish('delayed-typing','{}');check('Manual typing invalidates pending successful read',same(snapshot,state()));
 select('delayed-old');select('delayed-new');await finish('delayed-new','{"newer":true}');snapshot=state();await finish('delayed-old','{}');check('Second file wins over stale success',same(snapshot,state())&&el('output').value.includes('newer'));
 select('delayed-error');select('delayed-latest');await finish('delayed-latest','{"latest":true}');snapshot=state();await finish('delayed-error','',true);check('Stale rejection cannot erase newer result',same(snapshot,state()));
 el('sample').click();select('delayed-fail');await finish('delayed-fail','',true);check('Latest failed selection leaves no stale input or export',el('input').value===''&&el('output').value===''&&el('download').disabled&&el('status').textContent==='Invalid UTF-8 file.');
 return passes;
 } finally {File.prototype.arrayBuffer=original;}
 }''')
 assert not errs, errs; assert not requests, requests
 print(json.dumps({'assertions':result,'passed':len(result),'page_errors':errs,'requests':requests},ensure_ascii=False));b.close()
