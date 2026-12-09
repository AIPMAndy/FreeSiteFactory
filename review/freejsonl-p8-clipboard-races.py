from pathlib import Path
import hashlib,sys,json
from playwright.sync_api import sync_playwright
assert __debug__
raw=Path(sys.argv[1]).read_bytes(); sha=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest(); assert sha==sys.argv[2],sha
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True)
 page=b.new_page(); errs=[]; requests=[]
 page.on('pageerror',lambda e:errs.append(str(e)))
 page.on('request',lambda r:requests.append(r.url))
 page.route('**/*',lambda r:r.abort())
 page.set_content(raw.decode(),wait_until='domcontentloaded')
 result=page.evaluate('''async () => {
 const el=id=>document.getElementById(id),file=el('file'),encode=s=>new TextEncoder().encode(s).buffer;
 const state=()=>[el('input').value,el('output').value,el('status').textContent,el('errors').textContent,el('download').disabled,el('copy').disabled];
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);const passes=[];const failures=[];
 const check=(label,v)=>{(v?passes:failures).push(label)};
 const pending=new Map(),original=File.prototype.arrayBuffer;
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
 // Synthetic clipboard scheduling, not proof of real system clipboard.
 const copies=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:txt=>new Promise((resolve,reject)=>copies.push({txt,resolve,reject}))}});
 el('sample').click();el('copy').click();el('clear').click();snapshot=state();copies.shift().resolve();await wait();check('late clipboard success cannot overwrite Clear status',same(snapshot,state()));
 el('sample').click();el('copy').click();el('input').value='{"next":true}';el('input').dispatchEvent(new Event('input',{bubbles:true}));el('validate').click();snapshot=state();el('input').focus();copies.shift().reject(new Error('synthetic denied'));await wait();check('late clipboard rejection cannot overwrite newer output status or focus',same(snapshot,state())&&document.activeElement===el('input'));
 el('sample').click();el('copy').click();copies.shift().resolve();await wait();check('current clipboard success reports success',el('status').textContent==='JSON copied.');
 el('copy').click();copies.shift().reject(new Error('synthetic denied'));await wait();check('current clipboard failure selects current output',el('status').textContent==='Select and copy the output manually.'&&el('output').selectionStart===0&&el('output').selectionEnd===el('output').value.length);
 el('sample').click();el('copy').click();el('copy').click();let first=copies.shift(),second=copies.shift();second.resolve();await wait();snapshot=state();first.reject(new Error('older copy rejected'));await wait();check('older copy completion cannot overwrite latest copy status',same(snapshot,state()));
 el('sample').click();el('copy').click();el('validate').click();snapshot=state();copies.shift().resolve();await wait();check('revalidation invalidates previous clipboard completion',same(snapshot,state()));
 return {passes,failures};
 } finally {File.prototype.arrayBuffer=original;}
 }''')
 assert not errs,errs;assert not requests,requests
 print(json.dumps({'blob':sha,'chromium':b.version,**result,'page_errors':errs,'requests':requests},ensure_ascii=False));b.close()
 if result['failures']:sys.exit(1)
